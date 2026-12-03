import St from 'gi://St';
import Clutter from 'gi://Clutter';
import Pango from 'gi://Pango';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';

const DIM = 'color: rgba(255,255,255,0.6);';
const CLEAR = 'Borrar todas';

export class WordsMenu {
    constructor(menu, {forget}) {
        this._forget = forget;
        this._submenu = new PopupMenu.PopupSubMenuMenuItem('Palabras difíciles');
        this._list = new PopupMenu.PopupMenuSection();
        this._submenu.menu.addMenuItem(this._list);
        this._submenu.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
        const footer = new PopupMenu.PopupBaseMenuItem({activate: false, can_focus: false});
        this._clear = new St.Button({label: CLEAR, style_class: 'button', can_focus: true});
        this._clear.connect('clicked', () => this._clearAll());
        footer.add_child(this._clear);
        this._submenu.menu.addMenuItem(footer);
        menu.addMenuItem(this._submenu);
        this.update([]);
    }

    update(words) {
        this._armed = false;
        this._clear.label = CLEAR;
        this._clear.reactive = words.length > 0;
        this._submenu.label.text = words.length ? `Palabras difíciles (${words.length})` : 'Palabras difíciles';
        this._list.removeAll();
        if (!words.length) {
            const empty = new PopupMenu.PopupMenuItem('Aún no hay palabras: traduce una palabra suelta');
            empty.setSensitive(false);
            this._list.addMenuItem(empty);
            return;
        }
        words.forEach(entry => this._list.addMenuItem(this._row(entry)));
    }

    _row({word, out, count}) {
        const item = new PopupMenu.PopupBaseMenuItem({activate: false, can_focus: false});
        const box = new St.BoxLayout({x_expand: true, style: 'spacing: 8px; min-width: 320px;'});
        const term = new St.Label({text: word, style: 'font-weight: bold;', y_align: Clutter.ActorAlign.CENTER});
        const meaning = new St.Label({text: out, style: DIM, x_expand: true, y_align: Clutter.ActorAlign.CENTER});
        meaning.clutter_text.ellipsize = Pango.EllipsizeMode.END;
        const times = new St.Label({text: `×${count}`, style: 'color: #ffd479;', y_align: Clutter.ActorAlign.CENTER});
        const remove = new St.Button({label: '×', style: 'padding: 0 6px; border-radius: 99px;', can_focus: true});
        remove.connect('clicked', () => this._forget(word));
        [term, meaning, times, remove].forEach(actor => box.add_child(actor));
        item.add_child(box);
        return item;
    }

    _clearAll() {
        if (!this._armed) {
            this._armed = true;
            this._clear.label = '¿Borrar todas? Pulsa otra vez';
            return;
        }
        this._forget(null);
    }
}
