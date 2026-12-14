import St from 'gi://St';
import Gio from 'gi://Gio';
import Clutter from 'gi://Clutter';

const IDLE = 'padding: 2px 10px; border-radius: 99px; font-size: 9pt; background-color: rgba(255,255,255,0.12);';
const HOVER = 'padding: 2px 10px; border-radius: 99px; font-size: 9pt; background-color: rgba(255,255,255,0.24);';

export function pill(path, onClick, name = '', label = '') {
    const icon = new St.Icon({icon_size: 12, y_align: Clutter.ActorAlign.CENTER});
    const text = new St.Label({y_align: Clutter.ActorAlign.CENTER});
    const row = new St.BoxLayout({style: 'spacing: 4px;'});
    row.add_child(icon);
    row.add_child(text);
    const button = new St.Button({child: row, can_focus: false, track_hover: true, style: IDLE});
    button.set = (newName, newLabel) => {
        icon.visible = newName !== '';
        if (newName)
            icon.gicon = Gio.icon_new_for_string(`${path}/icons/${newName}.svg`);
        text.text = newLabel;
    };
    button.set(name, label);
    button.connect('notify::hover', () => button.set_style(button.hover ? HOVER : IDLE));
    button.connect('clicked', onClick);
    return button;
}

export function buildBar(path, handlers) {
    const box = new St.BoxLayout({style: 'spacing: 6px; padding-top: 4px;', x_align: Clutter.ActorAlign.START});
    const copy = pill(path, handlers.copy, 'copy', 'Copiar');
    const cut = pill(path, handlers.cut, 'cut', 'Cortar');
    const erase = pill(path, handlers.erase, 'delete', 'Borrar');
    const more = pill(path, handlers.more, 'chevron-down', 'Más');
    const parse = pill(path, handlers.parse, '', 'Sintaxis');
    for (const button of [copy, cut, erase, more, parse]) {
        button.visible = false;
        box.add_child(button);
    }
    copy.visible = true;
    return {box, copy, cut, erase, more, parse};
}
