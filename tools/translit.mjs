// What the BUSY Bar fonts can draw today is ASCII and the degree sign; anything else comes out
// as an empty square. Texts are written properly in locales/ and folded down to ASCII here.
// A locale may add its own rules ("translit" in app.json): German prefers ae/oe/ue/ss.
//
// The same table is shipped to the device (src/generated/data.ts), so the build, the tests
// and the app agree on what a text looks like on screen.

export const GENERIC = {
  "à": "a", "â": "a", "ä": "a", "á": "a", "ã": "a", "å": "a", "ā": "a", "ą": "a",
  "ç": "c", "ć": "c", "č": "c",
  "é": "e", "è": "e", "ê": "e", "ë": "e", "ē": "e", "ę": "e", "ě": "e",
  "î": "i", "ï": "i", "í": "i", "ì": "i", "ī": "i",
  "ñ": "n", "ń": "n", "ň": "n",
  "ô": "o", "ö": "o", "ó": "o", "ò": "o", "õ": "o", "ø": "o", "ō": "o", "ő": "o",
  "ù": "u", "û": "u", "ü": "u", "ú": "u", "ū": "u", "ů": "u", "ű": "u",
  "ÿ": "y", "ý": "y", "š": "s", "ś": "s", "ž": "z", "ź": "z", "ż": "z", "ł": "l", "ď": "d", "ť": "t", "ř": "r",
  "À": "A", "Â": "A", "Ä": "A", "Á": "A", "Ã": "A", "Å": "A", "Ç": "C", "Ć": "C", "Č": "C",
  "É": "E", "È": "E", "Ê": "E", "Ë": "E", "Î": "I", "Ï": "I", "Í": "I", "Ì": "I", "Ñ": "N",
  "Ô": "O", "Ö": "O", "Ó": "O", "Ò": "O", "Õ": "O", "Ø": "O", "Ù": "U", "Û": "U", "Ü": "U", "Ú": "U",
  "Ÿ": "Y", "Ý": "Y", "Š": "S", "Ž": "Z", "Ł": "L",
  "œ": "oe", "Œ": "Oe", "æ": "ae", "Æ": "Ae", "ß": "ss",
  "’": "'", "‘": "'", "“": "\"", "”": "\"", "„": "\"", "«": "\"", "»": "\"",
  "–": "-", "—": "-", "…": "...", " ": " ", " ": " ", "¿": "", "¡": "",
  "×": "x", "−": "-", "€": "EUR", "£": "GBP",
};

/** True for the characters the device draws. */
export function drawable(code) {
  return (code >= 32 && code < 127) || code === 176;
}

function isUpper(ch) {
  return ch !== undefined && ch.toLowerCase() !== ch && ch.toUpperCase() === ch;
}

/** "Ü" becomes "Ue" in "Über" but "UE" in "MÜLL": a replacement of several letters follows its neighbours. */
export function inCase(replacement, before, after) {
  if (replacement.length < 2) return replacement;
  return isUpper(after) || (after === undefined && isUpper(before)) ? replacement.toUpperCase() : replacement;
}

/** The text as the device will show it. `lost` (optional array) collects what had to be dropped. */
export function fold(text, table = GENERIC, lost) {
  let out = "";
  const chars = [...text];
  for (let i = 0; i < chars.length; i++) {
    const ch = chars[i];
    const code = ch.codePointAt(0);
    if (drawable(code)) out += ch;
    else if (table[ch] !== undefined) out += inCase(table[ch], chars[i - 1], chars[i + 1]);
    else if (code === 9 || code === 10) out += " ";
    else {
      const plain = [...ch.normalize("NFD")].filter((c) => drawable(c.codePointAt(0)) && c !== "°").join("");
      if (plain) out += plain;
      else if (lost) lost.push(ch);
    }
  }
  return out;
}
