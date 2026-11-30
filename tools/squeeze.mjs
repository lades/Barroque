// Squeezes the language packs. Four languages written out in full take about 150 KB of the app's
// 512 KiB heap, since the engine keeps every string of the script in memory. Here the pieces of
// text the packs have in common (" the ", "\"variants\":[\"", "Poubelle", "{who}") are replaced by
// one character each, from a range the packs never use. The dictionary is shared by every
// language, and its words may themselves hold other words.
//
// On the device (src/i18n.ts), the language in use is restored by a few passes of one native
// replace(): no loop over characters, which JerryScript would run slowly.
//
// Greedy and deterministic: the same packs always give the same output, so the generated sources
// stay committed and CI can check them.

/** Bytes a string takes in the engine (CESU-8: 1 byte for ASCII, 2 up to U+07FF, 3 beyond). */
export function bytes(text) {
  let n = 0;
  for (let i = 0; i < text.length; i++) {
    const c = text.charCodeAt(i);
    n += c < 0x80 ? 1 : c < 0x800 ? 2 : 3;
  }
  return n;
}

/** The longest run of code points the texts never use, among those stored on 2 bytes. */
function freeRange(texts, wanted) {
  const used = new Set();
  for (const t of texts) for (let i = 0; i < t.length; i++) used.add(t.charCodeAt(i));
  let best = [0, 0];
  let start = 0x100;
  for (let c = 0x100; c <= 0x800; c++) {
    if (c === 0x800 || used.has(c)) {
      if (c - start > best[1] - best[0]) best = [start, c];
      start = c + 1;
    }
  }
  const [first, end] = best;
  return { first, count: Math.min(wanted, end - first) };
}

/**
 * texts: { code: JSON text }. Returns { first, words: string[], texts: { code: squeezed } }.
 * Word k is written as the character first + k; it may only hold words before it.
 */
export function squeeze(input, { size = 1024, longest = 16, perRound = 64 } = {}) {
  const codes = Object.keys(input);
  let texts = codes.map((c) => input[c]);
  const { first, count } = freeRange(texts, size);
  const isToken = (c) => c >= first && c < first + count;
  const words = [];
  while (words.length < count) {
    // every piece of 2 to `longest` characters, counted (overlaps included: checked below)
    const seen = new Map();
    for (const t of texts) {
      for (let i = 0; i < t.length; i++) {
        for (let len = 2; len <= longest && i + len <= t.length; len++) {
          const s = t.slice(i, i + len);
          seen.set(s, (seen.get(s) ?? 0) + 1);
        }
      }
    }
    const gain = (s, n) => n * (bytes(s) - 2) - (bytes(s) + 1);
    const ranked = [];
    for (const [s, n] of seen) {
      if (n < 2 || s.includes("\n")) continue;
      const g = gain(s, n);
      if (g > 0) ranked.push([g, s]);
    }
    if (ranked.length === 0) break;
    ranked.sort((a, b) => b[0] - a[0] || (a[1] < b[1] ? -1 : 1));
    const taken = [];
    for (const [, s] of ranked) {
      if (taken.length >= perRound) break;
      if (taken.some((x) => x.includes(s) || s.includes(x))) continue;
      taken.push(s);
    }
    let added = 0;
    for (const s of taken) {
      if (words.length >= count) break;
      const n = texts.reduce((sum, t) => sum + t.split(s).length - 1, 0);
      if (gain(s, n) <= 0) continue;
      const token = String.fromCharCode(first + words.length);
      words.push(s);
      texts = texts.map((t) => t.split(s).join(token));
      added++;
    }
    if (added === 0) break;
  }
  // how many passes of replace() the device needs: the deepest chain of words within words
  const depth = new Array(words.length).fill(1);
  for (let k = 0; k < words.length; k++) {
    for (const ch of words[k]) {
      const c = ch.charCodeAt(0);
      if (isToken(c)) depth[k] = Math.max(depth[k], depth[c - first] + 1);
    }
  }
  return {
    first,
    words,
    passes: Math.max(1, ...depth),
    texts: Object.fromEntries(codes.map((c, i) => [c, texts[i]])),
  };
}

/** The reverse, as the device does it (used by the build to check the round trip). */
export function unsqueeze(text, first, words) {
  const token = new RegExp(`[\\u${first.toString(16).padStart(4, "0")}-\\u${(first + words.length - 1).toString(16).padStart(4, "0")}]`, "g");
  let out = text;
  for (let i = 0; i < 64 && token.test(out); i++) {
    token.lastIndex = 0;
    out = out.replace(token, (t) => words[t.charCodeAt(0) - first]);
  }
  return out;
}
