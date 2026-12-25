# Room 8: new acquisitions

[Français](README.fr.md)

Each work is two files with the same name: a photograph and a card. Put them here, and every BUSY
Bar with room 8 open shows the work by the next morning. No new version of the app is needed.

## Adding a work, from a browser or a phone

1. **Choose a picture you may use**: in the public domain, under CC0, your own, or with the
   author's written permission. Everything here is public.
2. **Name it** with small letters, digits and `_` only: `night_owl.jpg`. About 1200 pixels wide is
   ideal. A photograph of your own must not carry its location (phones offer to leave it out when
   you share).
3. **Write the card**, `night_owl.json`:

   ```json
   {
     "date": "2026-12-26",
     "kind": "painting",
     "licence": "public-domain",
     "credit": "Name of the artist, year. Museum, city",
     "source": "https://commons.wikimedia.org/wiki/File:...",
     "words": {
       "en": { "title": "The Night Owl", "by": "Name of the artist, year", "jokes": ["A deadpan remark."] },
       "fr": { "title": "Le Hibou", "by": "Nom de l'artiste, année", "jokes": ["Une remarque pince-sans-rire."] }
     }
   }
   ```

4. **Add both files** on GitHub: open this folder, *Add file*, *Upload files*, *Commit changes*.

The *Actions* tab shows the *Room 8* job. Green: the work is on the
[site](https://lades.github.io/Barroque/) in two or three minutes, and on the bars after their next
visit (when the app starts, or at night between 2 and 5). Red: open it, the last lines say in words
what is wrong with the card. Nothing is published until every card is right, and the bars keep what
they have.

## The card

| | |
| --- | --- |
| `date` | When the work arrives. The 24 most recent hang; older ones wait in the storeroom |
| `kind` | `painting`, `print`, `drawing`, `photo`, `poster`, `sculpture`, `monument`, `nature`, `cosmos`, `cinema`, `machine`, `mosaic`, `embroidery`, `prehistory` or `tribute` |
| `licence` | `public-domain`, `cc0`, `own` (your photograph) or `permission` (say from whom in `credit`) |
| `credit` | Shown on the site |
| `source` | The page that states the licence. Required for `public-domain` and `cc0` |
| `words` | `en` is required; `fr`, `de` and `es` if you can, English otherwise. Up to 4 `jokes` |
| `points` | Optional: what the camera goes to see, up to 6 of `[x, y, width]`, as fractions of the picture. `[0.5, 0.25, 0.3]`: the middle, a quarter of the way down, a window three tenths of the width. Without it, the camera looks at the upper middle and at both sides |
| `start` | Optional: the height of the opening view, from 0 (top) to 1 |
| `sat`, `gamma` | Optional tones: `"sat": 0` for black and white, `"gamma": 1.3` for darker |

## Correcting, taking down

Change a file, and the bars fetch the work again. Delete both files, and the bars take it down on
their next visit; do so at once if somebody claims their rights. A deleted file stays in the
history of the repository.

## Trying it at home

```sh
cd studio && python -m barroque_studio site ../site
python -m http.server -d ../site        # then http://localhost:8000
```
