// O2a of docs/planer/oppstart.md: the page's scripts without their comments and the space at the end of a line. Everything else
// stays where it was, so the page's line table (build.mjs srcMarks) and the line and column in a player's error still point at
// the source. A tokenizer of its own (the game has no npm dependencies): strings, template strings and regular expressions are
// copied as they are; a comment becomes the line breaks it held. Measured 14.12.2026 with brotli: taking the indentation and the
// spacing inside a line too saved 0.03 MB more of 3.2, and would have moved every column. Verified against an independent
// parser by samme-tre.mjs beside it.

// after these a «/» starts a regular expression, after anything else it divides
const RE_AFTER_WORD = new Set(['return', 'typeof', 'case', 'do', 'else', 'in', 'instanceof', 'new', 'delete', 'void', 'throw', 'yield', 'await', 'of']);
const RE_AFTER_PUNCT = new Set('(,=:[!&|?{};+-*%<>~^'.split(''));
const isWord = c => /[A-Za-z0-9_$\u0080-\uffff]/.test(c);

export function krymp(src){
  const out = [];
  let i = 0, line = '', prev = '', prevWord = '';   // prev: the last significant character; prevWord: the last word, if it ended there
  const stack = [];   // 'b' for a brace, 't' for a ${ in a template string
  const n = src.length;
  const flush = () => { out.push(line.replace(/[ \t]+$/, '')); line = ''; };
  const regexOk = () => prev === '' || RE_AFTER_PUNCT.has(prev) || (prevWord && RE_AFTER_WORD.has(prevWord));
  const emit = s => { line += s; };
  const space = () => { if (line && !/[ \t]$/.test(line)) line += ' '; };

  function template(){   // at the character after a ` (or after the } closing a ${): to the closing ` or a ${
    let s = '';
    while (i < n){
      const c = src[i];
      if (c === '\\'){ s += c + src[i + 1]; i += 2; continue; }
      if (c === '`'){ s += c; i++; emitRaw(s); prev = '`'; prevWord = ''; return; }
      if (c === '$' && src[i + 1] === '{'){ s += '${'; i += 2; emitRaw(s); stack.push('t'); prev = '{'; prevWord = ''; return; }
      s += c; i++;
    }
    throw new Error('krymp: a template string does not end');
  }
  // raw text that may hold line breaks (a template string): each break ends a line as it is
  function emitRaw(s){ const p = s.split('\n'); line += p[0]; for (let k = 1; k < p.length; k++){ out.push(line); line = p[k]; } }

  while (i < n){
    const c = src[i], d = src[i + 1];
    if (c === '\n'){ flush(); i++; continue; }
    if (c === ' ' || c === '\t' || c === '\r'){ if (c !== '\r') line += c; i++; continue; }
    if (c === '/' && d === '/'){ while (i < n && src[i] !== '\n') i++; continue; }
    if (c === '/' && d === '*'){
      const e = src.indexOf('*/', i + 2); if (e < 0) throw new Error('krymp: a comment does not end');
      const breaks = src.slice(i, e).split('\n').length - 1;
      if (breaks) for (let k = 0; k < breaks; k++) flush(); else space();
      i = e + 2; continue;
    }
    if (c === '"' || c === "'"){
      let j = i + 1; while (j < n && src[j] !== c){ if (src[j] === '\\') j++; if (src[j] === '\n') throw new Error('krymp: a string breaks a line'); j++; }
      emit(src.slice(i, j + 1)); i = j + 1; prev = c; prevWord = ''; continue;
    }
    if (c === '`'){ emit('`'); i++; template(); continue; }
    if (c === '/' && regexOk()){
      let j = i + 1, cls = false;
      for (; j < n; j++){ const x = src[j]; if (x === '\\'){ j++; continue; } if (x === '\n') throw new Error('krymp: a regular expression breaks a line'); if (cls){ if (x === ']') cls = false; continue; } if (x === '[') cls = true; else if (x === '/') break; }
      j++; while (j < n && /[a-z]/i.test(src[j])) j++;
      emit(src.slice(i, j)); i = j; prev = '/'; prevWord = ''; continue;   // (a regular expression ends like a value: «/» after it divides)
    }
    if (isWord(c)){
      let j = i; while (j < n && isWord(src[j])) j++;
      const w = src.slice(i, j); emit(w); i = j; prev = 'a'; prevWord = w; continue;
    }
    if (c === '{'){ stack.push('b'); emit(c); i++; prev = c; prevWord = ''; continue; }
    if (c === '}'){
      const top = stack.pop();
      if (top === 't'){ emit('}'); i++; template(); continue; }
      emit(c); i++; prev = c; prevWord = ''; continue;
    }
    emit(c); i++; prev = c; prevWord = '';
  }
  flush();
  const r = out.join('\n');
  if (r.split('\n').length !== src.split('\n').length) throw new Error('krymp: the number of lines changed');
  return r;
}
