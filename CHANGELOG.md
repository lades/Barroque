# Changelog

## 1.5.0

- Room 8, the new acquisitions: works that arrive from the museum's web site
  (https://lades.github.io/Barroque/) without a new version of the app. The bar reads the list
  when the app starts, then once a night; it fetches new works in small pieces and takes down
  those that are gone. The first three: the Arnolfini Portrait, The Fighting Temeraire and
  Whistler's Mother. Only pictures and words come this way, never code.
- *Gallery, Room 8* closes the room; the bar then asks the site nothing. Needs firmware 1.4.1.
- A new work is added with a photograph and a card in `acquisitions/`; GitHub does the rest.

## 1.4.0

- The guided tours are now shots, which the app shuffles each time a work is shown: every shot
  opens on the whole width of the picture and comes back to it, and in between scans it from top
  to bottom, dives to a detail (straight, along the whole width, or sliding across), or glides
  from one detail to the next. Every shot plays before any comes back.
- Slower: 1.5 to 3.5 s per move, 2.5 s on the whole width and on each detail.
- A new work in room 3: Einstein sticks out his tongue (Arthur Sasse, 1951). 89 works.

## 1.3.1

- A new app icon: the Mona Lisa in a gilded frame (it was a little house, from the days the app
  was called Maison), in colours sampled from the painting, on the front and on the back.

## 1.3.0

- Guided tours: most works are now shown from a reproduction of the original rather than redrawn.
  The camera takes in the whole width at the height of the subject, then goes from detail to
  detail (the Mona Lisa: the face, the eyes, the smile, the hands), easing in and out. Each LED is
  the average of the photograph beneath it, and the tones are stretched to keep the contrast of
  the original. Scrolls and panels wider than the strip are panned; Muybridge's horse gallops
  again, photograph after photograph of his plate.
- The reproductions are in the public domain, under CC0 or given away for any use;
  studio/sources/CREDITS.md lists them.
- The hand-drawn close-up of the Mona Lisa is retired: the tour does it better. 88 works.
- A few works without a free photograph (Chambord, the Loire, the lighthouse, the tribute to Jean
  Moulin) and the scenes of our own stay drawn LED by LED.
- Labels set right where the photograph says otherwise: the Northern Lights over Alaska, a
  lavender field in Provence, the first balloon at Annonay, a humpback whale at lunchtime.

## 1.2.0

- A second Mona Lisa, up close: her eyes follow you, and the smile comes and goes. Room 1, with
  its label in English, French, German and Spanish.

## 1.1.0

- Room 7, the night shift: three animated works with eyes in the dark (Devil Eyes, Eyes in the
  Woods, Lights Out). They hang only between sunset and sunrise (from 9 pm to 6 am when the
  weather is not known), and then one work in three is theirs. A switch in the gallery settings
  closes the room.
- A night label icon; the texts in English, French, German and Spanish.
- 80 simulated checks, among them: no night work by day, one in three after sunset.

## 1.0.0

First public release, as Barroque. (It grew out of a private household display called Maison.)

**The museum**
- 85 works in six rooms, each redrawn for 72x16 LEDs and composed on the rule of thirds, with a
  label, a deadpan remark and a beep; quiz mode; curtain, dissolve and iris transitions.
- The wheel browses the gallery, forwards and back.
- The back display carries the full label, whole messages, what is coming up, and the keys.
- A guided tour (START held): one of everything, with made-up names, nothing to set up.
- The after-dark room is closed unless opened.
- The screens in English, French, German or Spanish, chosen in the settings, switched without
  reinstalling. The settings screen is in English (or French, with a package built for it).

**The announcements**
- Reminders with icons, jingles, intros and several ways of saying each; nagging until done.
- First names of the household: a volunteer for chores, streaks and trophies, the draw.
- Weather with nothing to fill in (BUSY's weather service places the bar, Open-Meteo gives the
  detail, BUSY's forecast stands in when Open-Meteo is out of reach); dress code, sunrise and sunset.
- Clock, date order and units follow the place ("auto"), or are set by hand.
- Birthdays and dates, the line of the day, the full moon, quiet hours with the phase of the Moon.
- Home Assistant: sensors, a message board, the family calendar, the to-do list, and the
  `barroque_done` event when a chore is done.

**Under the hood**
- Every word in `locales/`, every picture and sound drawn by the Python studio in `studio/`.
- The four languages are shipped squeezed with a shared dictionary and opened one piece at a
  time: about 300 KiB of heap in all, four languages included.
- A simulator (77 checks over a simulated week, in each language), a locale checker, a
  composition linter, a heap estimate under JerryScript.
- Tested in the BUSY Bar Emulator on firmware 1.5.1.
