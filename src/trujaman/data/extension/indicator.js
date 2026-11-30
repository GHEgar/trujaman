import GObject from 'gi://GObject';
import Gio from 'gi://Gio';
import Clutter from 'gi://Clutter';
import St from 'gi://St';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';

const SOURCES = [
    ['auto', 'Automático'],
    ['es', 'Español → inglés'],
    ['en', 'Inglés → español'],
];
const DIM = 'color: rgba(255,255,255,0.6); font-size: 9pt;';

export const Indicator = GObject.registerClass(
class TrujamanIndicator extends PanelMenu.Button {
    _init(settings, {path, openPrefs, translate}) {
        super._init(0.0, 'Trujamán');
        this._settings = settings;
        this._path = path;
        this._translate = translate;
        this._signals = [];
        this._icon = new St.Icon({
            gicon: this._tesela('translate'),
            style_class: 'system-status-icon',
        });
        this.add_child(this._icon);
        this._buildLast();
        this._buildTranslator();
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
        this._restoreLast();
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
        this._result.text = [spell, msg.out ?? msg.error ?? ''].filter(Boolean).join('\n');
        this._result.visible = true;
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
        const submenu = new PopupMenu.PopupSubMenuMenuItem('Traducir texto');
        const row = new PopupMenu.PopupBaseMenuItem({activate: false});
        const column = new St.BoxLayout({
            vertical: true,
            x_expand: true,
            style: 'spacing: 6px; min-width: 300px; max-width: 380px;',
        });
        this._entry = new St.Entry({hint_text: 'Escribe o pega texto…', can_focus: true, x_expand: true});
        const text = this._entry.clutter_text;
        text.single_line_mode = false;
        text.line_wrap = true;
        text.activatable = false;
        text.connect('key-press-event', (_actor, event) => {
            const ctrl = event.get_state() & Clutter.ModifierType.CONTROL_MASK;
            if (ctrl && event.get_key_symbol() === Clutter.KEY_Return) {
                this._submit();
                return Clutter.EVENT_STOP;
            }
            return Clutter.EVENT_PROPAGATE;
        });
        const button = new St.Button({
            label: 'Traducir (Ctrl+Enter)',
            style_class: 'button',
            can_focus: true,
            x_align: Clutter.ActorAlign.END,
        });
        button.connect('clicked', () => this._submit());
        this._result = new St.Label({visible: false});
        this._result.clutter_text.line_wrap = true;
        [this._entry, button, this._result].forEach(actor => column.add_child(actor));
        row.add_child(column);
        submenu.menu.addMenuItem(row);
        submenu.menu.connect('open-state-changed', (_menu, open) => {
            if (open)
                this._entry.grab_key_focus();
        });
        this.menu.addMenuItem(submenu);
    }

    _submit() {
        const text = this._entry.text.trim();
        if (!text)
            return;
        this._result.text = '…';
        this._result.visible = true;
        this._translate(text);
    }

    _restoreLast() {
        try {
            const saved = this._settings.get_string('last-query');
            if (saved)
                this.setLast(JSON.parse(saved));
        } catch (e) {
            console.error(`trujaman: ${e.message}`);
        }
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
        };
        this._listen('changed::source-lang', refresh);
        refresh();
        this.menu.addMenuItem(submenu);
    }

    _refreshIcon() {
        this._icon.opacity = this._settings.get_boolean('enabled') ? 255 : 100;
    }
});
