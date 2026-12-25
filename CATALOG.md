# The museum of modest art

**89 masterpieces on 72 × 16 pixels, most of them as a guided tour**: shots that the app shuffles, each opening on the whole picture and coming back to it, scanning it from top to bottom, diving to a detail or gliding slowly from one detail to the next, each with its museum label, a deadpan remark and a little beep. The Mona Lisa from her eyes to her hands, Hokusai's wave, Vermeer's pearl, Van Gogh's stars, Muybridge's horse at the gallop, Einstein sticking out his tongue, the Frolicking Animals scrolls, the moai, Earthrise and the Pale Blue Dot ("You are here. The blue LED."). Each LED is the average of a free reproduction of the work, the tones stretched to keep the contrast of the original. A few scenes of our own are drawn LED by LED. After sunset, the night shift comes out: Devil Eyes, Eyes in the Woods and Lights Out hang only in the dark.

## Room 8: new acquisitions

New works arrive by themselves, without an update: when the app starts and then once a night, the bar reads the museum's web site (lades.github.io/Barroque), fetches the new works and takes down those that are gone. Only pictures and words, never code. Gallery > Room 8 closes the room, and the bar then no longer asks. Needs firmware 1.4.1 and Wi-Fi; without them the room is simply empty.

## Both displays

The front faces the room; the back faces you. While a work hangs on the front, the back carries its full label: room, title, artist, remark. Messages appear whole on the back, the clock has what is coming up behind it, and the keys are always written at the bottom.

## Between two works, the announcements

- **Reminders**: bins, recycling (every other week too), dishes, laundry, bedtime, homework, plants, the pet's dinner, or your own text, each with its icon, its jingle and half a dozen ways of saying it. The bin lorry drives in. OK means done.
- **Whose turn it is**: give the first names of the household, and chores name a volunteer. Done several times running earns a streak, and now and then a trophy.
- **Weather with nothing to fill in**: the bar is placed by BUSY's weather service, Open-Meteo gives the detail. A 24-hour chart, rain, wind, frost, sunrise, and the dress code. Clock, dates and units follow the place.
- **Birthdays and dates**: a week before, the day before, and fireworks on the day.
- **The line of the day**: Friday the 13th, the full moon, Mondays.
- **Quiet hours**: a dimmed clock with the phase of the Moon.

## In four languages

The screens speak English, French, German or Spanish: choose in the settings (General, Language).

## Controls

- **Wheel**: the next or the previous work (or the volume, if you prefer)
- **OK**: next; during a reminder, done
- **START**: weather, fun fact, joke, dates, to-do list, the draw, coming up
- **START held**: the guided tour, one of everything, nothing to set up
- **OK held**: what is coming up, and how the weather and Home Assistant are doing

## The notification light

With General > Notification light on (the default), the light flashes once, in the colour of the message:

- when a scheduled reminder comes up or nags again, except the weather, the fun fact and the joke;
- for a birthday or date, on the day itself only;
- when a Home Assistant sensor message is shown, except "Someone is away" and sensors displayed "For as long as it is true";
- when something new appears on the Home Assistant message board;
- during the guided tour.

Never during quiet hours.

## Brightness and volume

Quiet hours can also set the bar's brightness (off by default): Quiet hours > Brightness at night during quiet hours, Brightness by day (Automatic by default) the rest of the time. It is set when the app starts, when quiet hours start or end, and when these settings change. The last brightness stays after you leave the app.

With General > The wheel set to "Sets the volume", the wheel changes the bar's volume, which stays as set after you leave the app.

## Home Assistant, if you have it

Sensors (a window open while the heating runs, someone on a call...), a message board your automations write to, the family calendar, the shopping list, and an event (barroque_done) when a chore is done.

## Privacy

Nothing leaves the bar but the weather request (to BUSY's weather service and Open-Meteo, with approximate coordinates), the reading of the museum's web site for room 8 (hosted by GitHub, which sees the bar's internet address; no identifier and no setting is sent) and, if you set it up, the requests to your own Home Assistant. The Privacy section of the README, in the source repository, has the details.

The after-dark room is cheeky, never explicit, and closed unless you open it.
