import St from 'gi://St';
import Clutter from 'gi://Clutter';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

function onButton(actor, root) {
    for (let a = actor; a && a !== root; a = a.get_parent()) {
        if (a instanceof St.Button)
            return true;
    }
    return false;
}

export function makeDraggable(box, onDragged) {
    let grab = null;
    let dx = 0;
    let dy = 0;
    const end = () => {
        grab?.dismiss();
        grab = null;
    };
    box.reactive = true;
    box.connect('button-press-event', (_a, event) => {
        if (event.get_button() !== 1 || onButton(event.get_source(), box))
            return Clutter.EVENT_PROPAGATE;
        const [px, py] = event.get_coords();
        dx = px - box.x;
        dy = py - box.y;
        grab = global.stage.grab(box);
        return Clutter.EVENT_STOP;
    });
    box.connect('motion-event', (_a, event) => {
        if (!grab)
            return Clutter.EVENT_PROPAGATE;
        const [px, py] = event.get_coords();
        const mon = Main.layoutManager.currentMonitor;
        const x = Math.min(Math.max(px - dx, mon.x), mon.x + mon.width - box.width);
        const y = Math.min(Math.max(py - dy, mon.y), mon.y + mon.height - box.height);
        box.set_position(x, y);
        onDragged();
        return Clutter.EVENT_STOP;
    });
    box.connect('button-release-event', () => {
        if (!grab)
            return Clutter.EVENT_PROPAGATE;
        end();
        return Clutter.EVENT_STOP;
    });
    box.connect('destroy', end);
}
