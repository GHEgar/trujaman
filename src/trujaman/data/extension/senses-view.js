import GLib from 'gi://GLib';

const POS_COLORS = {noun: '#7fd1ff', verb: '#ff9f6b', adjective: '#9be37a', adverb: '#ffd479'};

const escape = text => GLib.markup_escape_text(text, -1);

function senseMarkup({pos, definition, example, words}) {
    const color = POS_COLORS[pos] ?? '#aaaaaa';
    const head = `<span foreground="${color}"><i>${escape(pos)}</i></span>  ${escape(definition)}`;
    const extra = [];
    if (words.length)
        extra.push(`→ <b>${escape(words.join(', '))}</b>`);
    if (example)
        extra.push(`<span alpha="60%"><i>«${escape(example)}»</i></span>`);
    return [head, ...extra.map(line => `    ${line}`)].join('\n');
}

export function sensesMarkup(senses) {
    return (senses ?? []).map(senseMarkup).join('\n');
}

export function withSenses(text, senses) {
    const body = sensesMarkup(senses);
    return body ? `${escape(text)}\n\n${body}` : escape(text);
}
