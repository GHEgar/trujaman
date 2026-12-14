import St from 'gi://St';
import GLib from 'gi://GLib';
import Gio from 'gi://Gio';
import Meta from 'gi://Meta';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {Popup} from './popup.js';
import {Actions} from './actions.js';
import {Indicator} from './indicator.js';

const SPELL_MAX = 5000;
const MODES = {'spell': 'spell', 'syntax': 'syntax', 'menu-syntax': 'syntax'};

export default class Trujaman extends Extension {
    enable() {
        this._id = 0;
        this._last = '';
        this._timer = 0;
        this._settings = this.getSettings();
        this._actions = new Actions();
        this._actions.start();
        this._popup = new Popup(this._settings, this.path, this._actions, {
            onSyntax: text => this._send(text, 'syntax'),
            onSpent: () => {
                this._last = '';
            },
        });
        this._cancel = new Gio.Cancellable();
        this._indicator = new Indicator(this._settings, {
            path: this.path,
            openPrefs: () => this.openPreferences(),
            translate: text => this._send(text, 'menu'),
            check: text => this._send(text, 'spell'),
            parse: text => this._send(text, 'menu-syntax'),
            words: () => this._write({id: 0, mode: 'words'}),
            forget: word => this._write({id: 0, mode: 'forget', word}),
        });
        Main.panel.addToStatusArea(this.uuid, this._indicator);
        this._startDaemon();
        this._selection = global.display.get_selection();
        this._ownerId = this._selection.connect('owner-changed', (_s, type) => {
            if (type === Meta.SelectionType.SELECTION_PRIMARY && !this._indicator.menu.isOpen)
                this._schedule();
        });
    }

    disable() {
        this._selection.disconnect(this._ownerId);
        this._clearTimer();
        this._popup.hide();
        this._actions.stop();
        this._actions = null;
        this._indicator.destroy();
        this._indicator = null;
        this._cancel.cancel();
        this._proc?.force_exit();
        this._proc = null;
        this._stdin = null;
        this._selection = null;
        this._popup = null;
        this._settings = null;
    }

    _clearTimer() {
        if (this._timer) {
            GLib.source_remove(this._timer);
            this._timer = 0;
        }
    }

    _python() {
        try {
            const [, bytes] = GLib.file_get_contents(`${this.path}/daemon.json`);
            return JSON.parse(new TextDecoder().decode(bytes)).python;
        } catch (e) {
            return null;
        }
    }

    _startDaemon() {
        const python = this._python();
        if (!python || !GLib.file_test(python, GLib.FileTest.EXISTS)) {
            Main.notify('Trujamán', 'Falta el motor: ejecuta «trujaman install»');
            return;
        }
        const launcher = new Gio.SubprocessLauncher({
            flags: Gio.SubprocessFlags.STDIN_PIPE | Gio.SubprocessFlags.STDOUT_PIPE,
        });
        this._proc = launcher.spawnv([python, '-m', 'trujaman', 'daemon']);
        this._stdin = this._proc.get_stdin_pipe();
        this._reader = new Gio.DataInputStream({base_stream: this._proc.get_stdout_pipe()});
        this._readLoop();
    }

    _readLoop() {
        this._reader.read_line_async(GLib.PRIORITY_DEFAULT, this._cancel, (src, res) => {
            let line;
            try {
                [line] = src.read_line_finish_utf8(res);
            } catch (e) {
                return;
            }
            if (line === null)
                return;
            try {
                this._reply(JSON.parse(line));
            } catch (e) {
                console.error(`trujaman: ${e.message}`);
            }
            this._readLoop();
        });
    }

    _schedule() {
        this._clearTimer();
        const delay = this._settings.get_int('delay-ms');
        this._timer = GLib.timeout_add(GLib.PRIORITY_DEFAULT, delay, () => {
            this._timer = 0;
            St.Clipboard.get_default().get_text(
                St.ClipboardType.PRIMARY,
                (_c, text) => this._handle(text),
            );
            return GLib.SOURCE_REMOVE;
        });
    }

    _handle(text) {
        const t = (text ?? '').trim();
        if (!t) {
            this._popup.hide();
            this._last = '';
            return;
        }
        const max = this._settings.get_int('max-chars');
        if (t.length < 2 || t.length > max || !/\p{L}/u.test(t) || t === this._last)
            return;
        if (!this._stdin || !this._settings.get_boolean('enabled'))
            return;
        this._last = t;
        this._showPopup('…', {move: true});
        this._send(t, 'popup');
    }

    _send(text, origin) {
        if (!this._stdin)
            return;
        if (origin === 'spell' && text.length > SPELL_MAX) {
            this._indicator.showSpelling({error: `Máximo ${SPELL_MAX} caracteres`});
            return;
        }
        this._id++;
        this._query = text;
        this._origin = origin;
        const msg = {
            id: this._id,
            text,
            mode: MODES[origin] ?? 'translate',
            source: this._settings.get_string('source-lang'),
            spell: this._settings.get_boolean('spellcheck'),
            track: origin === 'popup' && this._settings.get_boolean('track-words'),
            define: this._settings.get_boolean('define-words'),
        };
        if (!this._write(msg))
            this._fail('El motor se detuvo: cierra sesión o ejecuta «trujaman install»');
    }

    _write(message) {
        if (!this._stdin)
            return false;
        try {
            this._stdin.write_all(new TextEncoder().encode(`${JSON.stringify(message)}\n`), null);
            return true;
        } catch (e) {
            this._stdin = null;
            return false;
        }
    }

    _fail(error) {
        if (this._origin === 'spell')
            this._indicator.showSpelling({error});
        else if (this._origin === 'syntax')
            this._popup.showSyntax({error});
        else if (this._origin === 'menu-syntax')
            this._indicator.showSyntax({error});
        else if (this._origin === 'menu')
            this._indicator.showTranslation({error});
        else
            this._showPopup(error);
    }

    _reply(msg) {
        if (msg.mode === 'words') {
            this._indicator.showWords(msg.words);
            return;
        }
        if (msg.id !== this._id)
            return;
        if (this._origin === 'spell') {
            this._indicator.showSpelling(msg);
            return;
        }
        if (this._origin === 'syntax') {
            this._popup.showSyntax(msg);
            return;
        }
        if (this._origin === 'menu-syntax') {
            this._indicator.showSyntax(msg);
            return;
        }
        if (this._origin === 'menu')
            this._indicator.showTranslation(msg);
        else
            this._showPopup(msg.out ?? msg.error ?? '', {
                spell: (msg.spell ?? []).join('\n'),
                query: msg.from === 'en' ? this._query : '',
                selected: this._query,
                seen: msg.seen ?? 0,
                senses: msg.senses ?? [],
            });
        const last = {text: this._query, from: msg.from, to: msg.to, out: msg.out, error: msg.error, spell: msg.spell};
        this._indicator.setLast(last);
    }

    _showPopup(text, options = {}) {
        if (this._settings.get_boolean('show-popup'))
            this._popup.show(text, options);
    }
}
