import St from 'gi://St';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';

const TITLE = 'font-weight: bold; color: #ffd479;';
const ORDER = 'font-weight: bold;';
const EXAMPLE = 'color: rgba(255,255,255,0.6); font-style: italic; font-size: 9pt;';

const RULES = [
    {
        title: 'Adjetivos: OSASCOMP',
        order: 'Opinion · Size · Age · Shape · Colour · Origin · Material · Purpose + noun',
        examples: [
            'a beautiful big old round red Mexican wooden dining table',
            'a small new black leather bag',
        ],
    },
    {
        title: 'Oración: S V O M P T',
        order: 'Subject · Verb · Object · Manner · Place · Time',
        examples: [
            'I fixed the bug quickly at the office yesterday.',
            'She deploys the app carefully to production every Friday.',
        ],
    },
    {
        title: 'Sustantivo + sustantivo',
        order: 'El que describe va primero, sin «of»',
        examples: ['the trash icon · the period pill · the config file'],
    },
    {
        title: 'Preguntas',
        order: '(Wh-) + auxiliar + sujeto + verbo',
        examples: ['Can you show me the config file?', 'How do I change it for all sessions?'],
    },
    {
        title: 'Frecuencia',
        order: 'Antes del verbo, después de «be»',
        examples: ['I always run the tests.', 'It is usually fast.'],
    },
];

function label(text, style) {
    const item = new St.Label({text, style});
    item.clutter_text.line_wrap = true;
    return item;
}

export function buildGuide(menu) {
    const submenu = new PopupMenu.PopupSubMenuMenuItem('Guía rápida de inglés');
    const row = new PopupMenu.PopupBaseMenuItem({activate: false});
    const column = new St.BoxLayout({
        vertical: true,
        x_expand: true,
        style: 'spacing: 2px; min-width: 420px; max-width: 420px;',
    });
    RULES.forEach(({title, order, examples}, index) => {
        if (index > 0)
            column.add_child(new St.Widget({style: 'height: 8px;'}));
        column.add_child(label(title, TITLE));
        column.add_child(label(order, ORDER));
        examples.forEach(example => column.add_child(label(example, EXAMPLE)));
    });
    row.add_child(column);
    submenu.menu.addMenuItem(row);
    menu.addMenuItem(submenu);
}
