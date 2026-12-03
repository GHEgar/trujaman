import GLib from 'gi://GLib';

const COLORS = {
    'Subject': '#7fd1ff',
    'Verb': '#ff9f6b',
    'Object': '#9be37a',
    'Indirect object': '#c4f0a8',
    'Complement': '#d3b8ff',
    'Manner': '#ffd479',
    'Place': '#ff8fb8',
    'Time': '#6be3d4',
    'Frequency': '#f0c674',
    'Other': '#aaaaaa',
};
const KINDS = {statement: 'afirmación', question: 'pregunta', negative: 'negación'};

const escape = text => GLib.markup_escape_text(text, -1);

function sentenceMarkup({tense, kind, parts}) {
    const head = `<b>${escape(tense)}</b>  <span alpha="60%">${KINDS[kind] ?? kind}</span>`;
    const colored = parts
        .map(({text, role}) => `<span foreground="${COLORS[role] ?? COLORS.Other}">${escape(text)}</span>`)
        .join(' ');
    const rows = parts.map(({text, role, note}) => {
        const color = COLORS[role] ?? COLORS.Other;
        const extra = note ? `  <span alpha="60%">${escape(note)}</span>` : '';
        return `<span foreground="${color}"><b>${escape(role)}</b></span>  ${escape(text)}${extra}`;
    });
    return [head, colored, ...rows].join('\n');
}

export function syntaxMarkup(msg) {
    if (msg.error)
        return escape(msg.error);
    return (msg.sentences ?? []).map(sentenceMarkup).join('\n\n') || 'Sin oraciones';
}
