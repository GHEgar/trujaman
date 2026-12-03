import Adw from 'gi://Adw';
import Gtk from 'gi://Gtk';
import Gio from 'gi://Gio';
import {ExtensionPreferences} from 'resource:///org/gnome/Shell/Extensions/js/extensions/prefs.js';

const SOURCES = ['auto', 'es', 'en'];

export default class TrujamanPrefs extends ExtensionPreferences {
    fillPreferencesWindow(window) {
        const settings = this.getSettings();
        const page = new Adw.PreferencesPage({title: 'Trujamán', icon_name: 'preferences-system-symbolic'});
        page.add(this._group('Traducción', [
            this._switch(settings, 'Traducir al seleccionar', 'enabled'),
            this._combo(settings, 'Idioma de origen', 'auto detecta es/en', 'source-lang'),
            this._spin(settings, 'Espera tras seleccionar (ms)', 'delay-ms', 100, 3000, 100),
            this._spin(settings, 'Máximo de caracteres', 'max-chars', 20, 5000, 50),
            this._switch(settings, 'Corrección ortográfica en español', 'spellcheck'),
            this._switch(settings, 'Guardar palabras difíciles', 'track-words'),
            this._switch(settings, 'Definiciones de palabras sueltas', 'define-words'),
        ]));
        page.add(this._group('Ventana', [
            this._switch(settings, 'Mostrar ventana junto al cursor', 'show-popup'),
            this._spin(settings, 'Cierre automático (ms, 0 = nunca)', 'hide-ms', 0, 120000, 500),
            this._switch(settings, 'Botón de cerrar', 'close-button'),
            this._spin(settings, 'Ancho máximo (px)', 'popup-width', 200, 900, 20),
        ]));
        page.add(this._group('Letra', [
            this._entry(settings, 'Familia', 'font-family'),
            this._spin(settings, 'Tamaño (pt)', 'font-size', 8, 28, 1),
        ]));
        window.add(page);
    }

    _group(title, rows) {
        const group = new Adw.PreferencesGroup({title});
        rows.forEach(row => group.add(row));
        return group;
    }

    _spin(settings, title, key, lower, upper, step) {
        const row = new Adw.SpinRow({
            title,
            adjustment: new Gtk.Adjustment({lower, upper, step_increment: step}),
        });
        settings.bind(key, row, 'value', Gio.SettingsBindFlags.DEFAULT);
        return row;
    }

    _switch(settings, title, key) {
        const row = new Adw.SwitchRow({title});
        settings.bind(key, row, 'active', Gio.SettingsBindFlags.DEFAULT);
        return row;
    }

    _entry(settings, title, key) {
        const row = new Adw.EntryRow({title});
        settings.bind(key, row, 'text', Gio.SettingsBindFlags.DEFAULT);
        return row;
    }

    _combo(settings, title, subtitle, key) {
        const row = new Adw.ComboRow({title, subtitle, model: Gtk.StringList.new(SOURCES)});
        row.selected = Math.max(0, SOURCES.indexOf(settings.get_string(key)));
        row.connect('notify::selected', () => settings.set_string(key, SOURCES[row.selected]));
        return row;
    }
}
