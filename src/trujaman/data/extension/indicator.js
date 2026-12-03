import GObject from 'gi://GObject';
import Gio from 'gi://Gio';
import Clutter from 'gi://Clutter';
import St from 'gi://St';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';
import {buildGuide} from './guide.js';
import {syntaxMarkup} from './syntax-view.js';
import {withSenses} from './senses-view.js';
import {WordsMenu} from './words-menu.js';

const SOURCES = [
    ['auto', 'Automático'],
    ['es', 'Español → inglés'],
    ['en', 'Inglés → español'],
];
const DIM = 'color: rgba(255,255,255,0.6); font-size: 9pt;';

export const Indicator = GObject.registerClass(
class TrujamanIndicator extends PanelMenu.Button {
    _init(settings, {path, openPrefs, translate, check, parse, words, forget}) {
        super._init(0.0, 'Trujamán');
        this._settings = settings;
        this._path = path;
        this._translate = translate;
        this._check = check;
        this._parse = parse;
        this._signals = [];
        this._icon = new St.Icon({
            gicon: this._tesela('translate'),
            style_class: 'system-status-icon',
        });
        this.add_child(this._icon);
        this._buildLast();
        this._buildTranslator();
        this._buildSpeller();
        buildGuide(this.menu);
        this._words = new WordsMenu(this.menu, {forget});
        this.menu.connect('open-state-changed', (_menu, open) => {
            if (open)
                words();
        });
        this.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
        this._addSwitch('Traducir al seleccionar', 'enabled');
        this._addSwitch('Ventana junto al cursor', 'show-popup');
        this._addSwitch('Corrección ortográfica', 'spellcheck');
        this._buildSources();
        this.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
        const prefs = new PopupMenu.PopupImageMenuItem('Ajustes…', this._tesela('settings'));
        prefs.connect('activate', openPrefs);
        this.menu.addMenuItem(prefs);
        this._listen('changed::enabled', () => this._refreshIcon());
        this._refreshIcon();
    }

    setLast(last) {
        this._last = last;
        this._source.text = `${last.from} → ${last.to}   ${last.text}`;
        this._spell.text = (last.spell ?? []).join('\n');
        this._spell.visible = this._spell.text !== '';
        this._out.text = last.out ?? last.error ?? '';
        this._lastItem.setSensitive(true);
    }

    showTranslation(msg) {
        const spell = (msg.spell ?? []).join('\n');
        const text = [spell, msg.out ?? msg.error ?? ''].filter(Boolean).join('\n');
        this._translation.result.clutter_text.set_markup(withSenses(text, msg.senses));
        this._translation.result.visible = true;
    }

    showWords(list) {
        this._words.update(list ?? []);
    }

    showSyntax(msg) {
        this._translation.result.clutter_text.set_markup(syntaxMarkup(msg));
        this._translation.result.visible = true;
    }

    showSpelling(msg) {
        this._fixed = msg.fixed ?? '';
        const lines = msg.spell ?? [];
        const head = msg.error ?? (lines.length ? `${lines.length} corrección(es)` : 'Sin errores');
        const partial = msg.complete === false ? 'Revisión parcial: el texto es muy largo' : '';
        this._speller.result.text = [head, partial, ...lines].filter(Boolean).join('\n');
        this._speller.result.visible = true;
    }

    destroy() {
        this._signals.forEach(id => this._settings.disconnect(id));
        this._signals = [];
        super.destroy();
    }

    _listen(signal, callback) {
        this._signals.push(this._settings.connect(signal, callback));
    }

    _buildLast() {
        this._lastItem = new PopupMenu.PopupBaseMenuItem();
        const column = new St.BoxLayout({
            vertical: true,
            x_expand: true,
            style: 'spacing: 4px; min-width: 300px; max-width: 380px;',
        });
        this._source = new St.Label({text: 'Aún no hay consultas', style: DIM});
        this._spell = new St.Label({style: 'color: #ffd479;', visible: false});
        this._out = new St.Label();
        for (const label of [this._source, this._spell, this._out]) {
            label.clutter_text.line_wrap = true;
            column.add_child(label);
        }
        this._lastItem.add_child(column);
        this._lastItem.setSensitive(false);
        this._lastItem.connect('activate', () => {
            if (this._last?.out)
                St.Clipboard.get_default().set_text(St.ClipboardType.CLIPBOARD, this._last.out);
        });
        this.menu.addMenuItem(this._lastItem);
    }

    _tesela(name) {
        return Gio.icon_new_for_string(`${this._path}/icons/${name}.svg`);
    }

    _buildTranslator() {
        const options = {
            title: 'Traducir texto',
            hint: 'Escribe o pega texto…',
            label: 'Traducir (Ctrl+Enter)',
            minHeight: 90,
            width: 380,
            extra: [['Sintaxis', () => this._parseEntry()]],
        };
        this._translation = this._tool(options, text => {
            this._translation.result.text = '…';
            this._translation.result.visible = true;
            this._translate(text);
        });
    }

    _buildSpeller() {
        this._fixed = '';
        const options = {
            title: 'Corregir ortografía',
            hint: 'Pega aquí el texto a revisar…',
            label: 'Revisar (Ctrl+Enter)',
            minHeight: 240,
            width: 520,
            extra: [
                ['Aplicar', () => this._applyFixed()],
                ['Copiar corregido', () => this._copyFixed()],
            ],
        };
        this._speller = this._tool(options, text => {
            this._speller.result.text = '…';
            this._speller.result.visible = true;
            this._check(text);
        });
    }

    _parseEntry() {
        const text = this._translation.entry.text.trim();
        if (!text)
            return;
        this._translation.result.clutter_text.use_markup = false;
        this._translation.result.text = '…';
        this._translation.result.visible = true;
        this._parse(text);
    }

    _applyFixed() {
        if (this._fixed)
            this._speller.entry.text = this._fixed;
    }

    _copyFixed() {
        if (this._fixed)
            St.Clipboard.get_default().set_text(St.ClipboardType.CLIPBOARD, this._fixed);
    }

    _tool({title, hint, label, minHeight, width, extra = []}, run) {
        const submenu = new PopupMenu.PopupSubMenuMenuItem(title);
        const row = new PopupMenu.PopupBaseMenuItem({activate: false, hover: false, can_focus: false});
        const column = new St.BoxLayout({
            vertical: true,
            x_expand: true,
            style: `spacing: 6px; min-width: ${width}px; max-width: ${width}px;`,
        });
        const entry = new St.Entry({
            hint_text: hint,
            can_focus: true,
            x_expand: true,
        });
        const text = entry.clutter_text;
        text.min_height = minHeight;
        text.single_line_mode = false;
        text.line_wrap = true;
        text.activatable = false;
        const submit = () => {
            const value = entry.text.trim();
            if (value)
                run(value);
        };
        text.connect('key-press-event', (_actor, event) => {
            const ctrl = event.get_state() & Clutter.ModifierType.CONTROL_MASK;
            if (ctrl && event.get_key_symbol() === Clutter.KEY_Return) {
                submit();
                return Clutter.EVENT_STOP;
            }
            return Clutter.EVENT_PROPAGATE;
        });
        const buttons = new St.BoxLayout({style: 'spacing: 6px;', x_align: Clutter.ActorAlign.END});
        for (const [name, action] of [[label, submit], ...extra])
            buttons.add_child(this._button(name, action));
        const result = new St.Label({visible: false});
        result.clutter_text.line_wrap = true;
        [entry, buttons, result].forEach(actor => column.add_child(actor));
        row.add_child(column);
        submenu.menu.addMenuItem(row);
        submenu.menu.connect('open-state-changed', (_menu, open) => {
            if (open)
                entry.grab_key_focus();
        });
        this.menu.addMenuItem(submenu);
        return {entry, result};
    }

    _button(label, action) {
        const button = new St.Button({label, style_class: 'button', can_focus: true});
        button.connect('clicked', action);
        return button;
    }

    _addSwitch(title, key) {
        const item = new PopupMenu.PopupSwitchMenuItem(title, this._settings.get_boolean(key));
        item.connect('toggled', (_i, state) => this._settings.set_boolean(key, state));
        this._listen(`changed::${key}`, () => item.setToggleState(this._settings.get_boolean(key)));
        this.menu.addMenuItem(item);
    }

    _buildSources() {
        const submenu = new PopupMenu.PopupSubMenuMenuItem('Idioma de origen');
        const items = SOURCES.map(([value, label]) => {
            const item = new PopupMenu.PopupMenuItem(label);
            item.connect('activate', () => this._settings.set_string('source-lang', value));
            submenu.menu.addMenuItem(item);
            return [value, item];
        });
        const refresh = () => {
            const current = this._settings.get_string('source-lang');
            for (const [value, item] of items)
                item.setOrnament(value === current ? PopupMenu.Ornament.DOT : PopupMenu.Ornament.NONE);
            const [, label] = SOURCES.find(([value]) => value === current) ?? SOURCES[0];
            submenu.label.text = `Idioma de origen: ${label}`;
        };
        this._listen('changed::source-lang', refresh);
        refresh();
        this.menu.addMenuItem(submenu);
    }

    _refreshIcon() {
        this._icon.opacity = this._settings.get_boolean('enabled') ? 255 : 100;
    }
});
