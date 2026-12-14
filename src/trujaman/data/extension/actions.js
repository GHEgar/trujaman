import St from 'gi://St';
import GLib from 'gi://GLib';
import Clutter from 'gi://Clutter';

let Atspi = null;
try {
    Atspi = (await import('gi://Atspi')).default;
} catch {
    Atspi = null;
}

const FOCUSED = 'object:state-changed:focused';

export class Actions {
    constructor() {
        this._editable = false;
        this._listener = null;
        this._device = null;
        this._idle = 0;
    }

    start() {
        if (!Atspi)
            return;
        try {
            Atspi.init();
            this._listener = Atspi.EventListener.new(event => this._onFocus(event));
            this._listener.register(FOCUSED);
        } catch (e) {
            console.error(`trujaman: AT-SPI no disponible: ${e.message}`);
            this._listener = null;
        }
    }

    stop() {
        if (this._idle) {
            GLib.source_remove(this._idle);
            this._idle = 0;
        }
        try {
            this._listener?.deregister(FOCUSED);
        } catch (e) {
            console.error(`trujaman: ${e.message}`);
        }
        this._listener = null;
        this._device = null;
        this._editable = false;
    }

    get editable() {
        return this._editable;
    }

    copy(text) {
        St.Clipboard.get_default().set_text(St.ClipboardType.CLIPBOARD, text);
    }

    cut(text) {
        this.copy(text);
        this._press([Clutter.KEY_Control_L, Clutter.KEY_x]);
    }

    erase() {
        this._press([Clutter.KEY_Delete]);
    }

    _onFocus(event) {
        if (event.detail1 !== 1) {
            this._editable = false;
            return;
        }
        try {
            this._editable = event.source.get_state_set().contains(Atspi.StateType.EDITABLE);
        } catch {
            this._editable = false;
        }
    }

    _press(keys) {
        if (this._idle)
            GLib.source_remove(this._idle);
        this._idle = GLib.idle_add(GLib.PRIORITY_DEFAULT_IDLE, () => {
            this._idle = 0;
            this._emit(keys);
            return GLib.SOURCE_REMOVE;
        });
    }

    _emit(keys) {
        try {
            this._device ??= global.stage.context.get_backend().get_default_seat()
                .create_virtual_device(Clutter.InputDeviceType.KEYBOARD_DEVICE);
            for (const key of keys)
                this._device.notify_keyval(GLib.get_monotonic_time(), key, Clutter.KeyState.PRESSED);
            for (const key of [...keys].reverse())
                this._device.notify_keyval(GLib.get_monotonic_time(), key, Clutter.KeyState.RELEASED);
        } catch (e) {
            console.error(`trujaman: ${e.message}`);
        }
    }
}
