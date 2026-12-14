import St from 'gi://St';
import GLib from 'gi://GLib';
import Gio from 'gi://Gio';
import Clutter from 'gi://Clutter';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {syntaxMarkup} from './syntax-view.js';
import {sensesMarkup} from './senses-view.js';
import {buildBar} from './bar.js';
import {makeDraggable} from './drag.js';

export class Popup {
    constructor(settings, path, actions, {onSyntax, onSpent}) {
        this._settings = settings;
        this._path = path;
        this._actions = actions;
        this._onSyntax = onSyntax;
        this._onSpent = onSpent;
        this._box = null;
        this._timer = 0;
        this._feedback = 0;
        this._hover = false;
        this._held = false;
        this._dragged = false;
        this._open = false;
    }

    show(text, {spell = '', move = false, query = '', selected = '', seen = 0, senses = []} = {}) {
        if (!this._box)
            this._build();
        else if (move)
            this._place();
        this._text.text = text;
        this._spell.text = spell;
        this._spell.visible = spell !== '';
        this._seen.text = seen > 1 ? `×${seen} — ya la habías buscado` : '';
        this._senses.clutter_text.set_markup(sensesMarkup(senses));
        this._hasSeen = seen > 1;
        this._hasSenses = senses.length > 0;
        this._open = false;
        this._query = query;
        this._selected = selected;
        this._bar.parse.set('', 'Sintaxis');
        this._bar.parse.visible = query !== '';
        this._bar.copy.set('copy', 'Copiar');
        this._bar.copy.visible = selected !== '';
        const editable = selected !== '' && this._actions.editable;
        this._bar.cut.visible = editable;
        this._bar.erase.visible = editable;
        this._bar.more.visible = this._hasSenses;
        this._syntax.visible = false;
        this._held = false;
        this._layout();
        this._arm();
    }

    showSyntax(msg) {
        if (!this._box)
            return;
        this._clearTimer();
        this._held = true;
        this._bar.parse.visible = false;
        this._syntax.clutter_text.set_markup(syntaxMarkup(msg));
        this._syntax.visible = true;
    }

    hide() {
        this._clearTimer();
        if (this._feedback) {
            GLib.source_remove(this._feedback);
            this._feedback = 0;
        }
        this._box?.destroy();
        this._box = null;
        this._hover = false;
        this._held = false;
        this._dragged = false;
    }

    _layout() {
        const folded = this._hasSenses && !this._open;
        this._senses.visible = this._hasSenses && this._open;
        this._seen.visible = this._hasSeen && !folded;
        this._bar.more.set(this._open ? 'chevron-up' : 'chevron-down', this._open ? 'Menos' : 'Más');
    }

    _toggle() {
        this._open = !this._open;
        this._layout();
    }

    _copy() {
        this._actions.copy(this._selected);
        this._bar.copy.set('copy', 'Copiado');
        if (this._feedback)
            GLib.source_remove(this._feedback);
        this._feedback = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 1000, () => {
            this._feedback = 0;
            this._bar.copy.set('copy', 'Copiar');
            return GLib.SOURCE_REMOVE;
        });
    }

    _spend(action) {
        const selected = this._selected;
        this.hide();
        action(selected);
        this._onSpent();
    }

    _build() {
        const s = this._settings;
        const family = s.get_string('font-family').replace(/["';{}]/g, '');
        this._box = new St.BoxLayout({
            reactive: true,
            track_hover: true,
            style: `background-color: rgba(30,30,30,0.96); color: #fff; padding: 10px 12px; border-radius: 10px; spacing: 8px; max-width: ${s.get_int('popup-width')}px; font-family: "${family}"; font-size: ${s.get_int('font-size')}pt;`,
        });
        const column = new St.BoxLayout({vertical: true, x_expand: true, style: 'spacing: 4px;'});
        this._spell = new St.Label({style: 'color: #ffd479;', visible: false});
        this._text = new St.Label();
        this._seen = new St.Label({visible: false, style: 'color: #ffd479; font-size: 9pt;'});
        this._senses = new St.Label({visible: false, style: 'padding-top: 4px; font-size: 10pt;'});
        this._syntax = new St.Label({visible: false, style: 'padding-top: 6px;'});
        this._bar = buildBar(this._path, {
            copy: () => this._copy(),
            cut: () => this._spend(text => this._actions.cut(text)),
            erase: () => this._spend(() => this._actions.erase()),
            more: () => this._toggle(),
            parse: () => {
                this._bar.parse.set('', '…');
                this._onSyntax(this._query);
            },
        });
        for (const label of [this._spell, this._text, this._senses, this._syntax]) {
            label.clutter_text.line_wrap = true;
            column.add_child(label);
        }
        column.add_child(this._seen);
        column.add_child(this._bar.box);
        this._box.add_child(column);
        if (s.get_boolean('close-button'))
            this._box.add_child(this._closeButton());
        this._box.connect('notify::hover', () => this._onHover(this._box.hover));
        makeDraggable(this._box, () => this._pin());
        Main.uiGroup.add_child(this._box);
        this._place();
    }

    _closeButton() {
        const button = new St.Button({
            child: new St.Icon({
                gicon: Gio.icon_new_for_string(`${this._path}/icons/close.svg`),
                icon_size: 14,
            }),
            y_align: Clutter.ActorAlign.START,
            style: 'padding: 3px; border-radius: 99px;',
        });
        button.connect('clicked', () => this.hide());
        return button;
    }

    _pin() {
        this._dragged = true;
        this._clearTimer();
    }

    _onHover(hover) {
        this._hover = hover;
        if (hover)
            this._clearTimer();
        else if (!this._dragged && !this._held)
            this._arm();
    }

    _place() {
        this._dragged = false;
        const [px, py] = global.get_pointer();
        const mon = Main.layoutManager.currentMonitor;
        const width = this._settings.get_int('popup-width') + 40;
        const x = Math.min(px + 12, mon.x + mon.width - width);
        const y = Math.min(py + 24, mon.y + mon.height - 140);
        this._box.set_position(Math.max(x, mon.x), y);
    }

    _arm() {
        this._clearTimer();
        const ms = this._settings.get_int('hide-ms');
        if (ms <= 0 || this._hover || this._dragged || this._held)
            return;
        this._timer = GLib.timeout_add(GLib.PRIORITY_DEFAULT, ms, () => {
            this._timer = 0;
            this.hide();
            return GLib.SOURCE_REMOVE;
        });
    }

    _clearTimer() {
        if (this._timer) {
            GLib.source_remove(this._timer);
            this._timer = 0;
        }
    }
}
