import St from 'gi://St';
import GLib from 'gi://GLib';
import Gio from 'gi://Gio';
import Clutter from 'gi://Clutter';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

export class Popup {
    constructor(settings, path) {
        this._settings = settings;
        this._path = path;
        this._box = null;
        this._timer = 0;
    }

    show(text, spell = '', move = false) {
        if (!this._box)
            this._build();
        else if (move)
            this._place();
        this._text.text = text;
        this._spell.text = spell;
        this._spell.visible = spell !== '';
        this._arm();
    }

    hide() {
        this._clearTimer();
        this._box?.destroy();
        this._box = null;
    }

    _build() {
        const s = this._settings;
        const family = s.get_string('font-family').replace(/["';{}]/g, '');
        this._box = new St.BoxLayout({
            style: `background-color: rgba(30,30,30,0.96); color: #fff; padding: 10px 12px; border-radius: 10px; spacing: 8px; max-width: ${s.get_int('popup-width')}px; font-family: "${family}"; font-size: ${s.get_int('font-size')}pt;`,
        });
        const column = new St.BoxLayout({vertical: true, x_expand: true, style: 'spacing: 4px;'});
        this._spell = new St.Label({style: 'color: #ffd479;', visible: false});
        this._text = new St.Label();
        for (const label of [this._spell, this._text]) {
            label.clutter_text.line_wrap = true;
            column.add_child(label);
        }
        this._box.add_child(column);
        if (s.get_boolean('close-button'))
            this._box.add_child(this._closeButton());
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

    _place() {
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
        if (ms <= 0)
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
