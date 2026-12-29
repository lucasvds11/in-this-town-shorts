# Weird Town Crimes: how to write a case

One absurd crime, one fair puzzle, one hidden clue, 20 to 32 seconds. Files: `cases/NNN-slug.json` and `videos/crime-NNN-slug.mp4`.

    python3 render_case.py cases/NNN-slug.json --stills /tmp/st     # one PNG per scene, look at every one
    python3 render_case.py cases/NNN-slug.json videos/crime-NNN-slug.mp4

Read cases 001 to 010 before writing. They are the approved reference.

## Rules

1. Scene 1 is the crime in at most 9 words. No greeting, no intro. The weirdest possible object is stolen, eaten, swapped or kidnapped.
2. The puzzle must be fair. Everything needed is said or visible BEFORE the countdown ends. Exactly one answer is right. Write the logic into `solution` and try to defend another suspect: if you can, fix the case.
3. The clue is visual or is a contradiction between a statement and the picture. Never general knowledge, never wordplay only.
4. One countdown scene (3 seconds, 4 if there is a lot to look at). The question in it is short: Who is lying? Which door?
5. The reveal comes right after, with `zoom` and `circle` on the clue, in at most 9 words.
6. Then one dry joke from the culprit. Short, deadpan, confident. "It was overdue." "It is a very bright cat."
7. The last scene is about the yellow umbrella and asks something people can answer in the comments. The umbrella is really hidden in one earlier scene, or shown in the last one. The banner FOLLOW FOR CASE #N+1 is added automatically.
   Season 2, from case 031 on: the running object is a red telephone instead of the umbrella (sprite `telephone`, scene key `ring` for the sound). Hide it in one earlier scene or show it in the last one. Nobody knows who is calling. Never spoil it in a title, a description or this file.
8. 55 to 85 spoken words, 9 to 12 scenes, at most 12 words per scene, captions at most 3 lines.
9. Never use the same puzzle type twice within twelve cases (seven go out per day), and change setting, cast and structure too. No case may feel like a template with new words.
10. Teens and adults: dry humour, no baby talk, nobody hurt, no weapons, no blood, no brands, no real people, no politics, no religion.

## Puzzle types

contradiction with a stated time or fact (001, 008), odd shadow or reflection (002), memory: what is missing (003), follow the trace (004), spot the impostor against a reference (005), match the mark (006), fake photo (007), count the evidence (009), the victim did it (010), wet or dry (011), who is not surprised (012), a clue from the first scene (013), wrong weight (014), map and route (015), order of events (016), two suspects who blame each other (017), living statue: whose eyes move (018), same spelling mistake on a note and a sign (019), number in a mirror (020), which object does not belong (021), wind direction (022), logic: how many witnesses lie (023), a habit in the speech: whose last word comes twice (024), view from the window against the claimed floor (025), pale marks in a sunburn (026), tangled lines: which one leads to the loot (027), something that grows once a day: who lived one day more (028), hole in the wall: whose outline fits, two features combined (029), group photos of several crimes: who is in every one (030), a law of nature is gone and only near the thief it still works (031), identical boats: whose lies too deep in the water for its load (032), snow on every roof but one: who has it warm (033), two compass needles: where the lines cross (034), X-ray of the luggage: who holds the parts of the loot that was taken apart (035), the loot is now used as something else and an old mark gives it away, turned sideways (036), worn keypad: which number uses exactly the dirty keys (037), tracks in wet cement: whose track cuts through all the others, so who came last (038), fallen dominoes: where the falling direction changes, there somebody pushed (039), forced perspective: what covers what shows which small thing is really huge and far away (040).
All types are used now: invent new ones, or return to one that is more than twelve cases old with a clearly different idea.

## Cast (keep look, tag and voice)

| who | hat | colour | extras | voice |
|---|---|---|---|---|
| Detective Dot | fedora | 206,166,104 | coat, `"speaker": "DETECTIVE DOT"` | bf_isabella |
| Deputy Goat | prop `deputy` | | never speaks | |
| Mayor | top | 60,56,96 | monocle left, mustache, medal | bm_george |
| Baker | chef | 226,112,104 | apron | af_bella |
| Fisherman | bucket | 74,128,108 | beard | am_onyx |
| Librarian | bun | 134,92,168 | glasses | bf_emma |
| Mailman | mail | 72,122,214 | | am_puck |
| Guard | guard | 70,82,124 | | am_fenrir |
| Dentist | none | 240,240,246 | hair 230,190,80 | af_nova |
| Plumber | beanie | 92,150,214 | mustache | am_michael |
| Teacher | long | 96,170,120 | glasses | af_sarah |
| Knitter | long | 240,170,70 | | af_jessica |
| Magician | top | 128,66,176 | beard 40,34,50 | am_liam |
| Gardener | straw | 232,136,96 | apron | af_heart |

The narrator is am_adam. New townspeople are welcome. The culprit changes: look at `solution` in the last cases.

## JSON

Case: `case` (number), `slug`, `title` (max 90 characters, a hook, no #shorts, no spoiler), `description` (one question for the comments plus the usual hashtags), `solution`, `scenes`.

Scene: `text`, `voice`, `speaker` (label, only for people without a `tag`), `say` (different spoken text), `bg`, `props`, `chars`, `countdown`, `cd_y` (height of the timer), `hold` (extra seconds), `snowfall`, `shake`,
`zoom` {x, y, z, at, time}, `circle` {x, y, r, at} or a list, `stamp`, `stamp_y`, `stamp_size`, `stamp_at`, `ring` (second at which a telephone rings twice), `thud` (list of seconds at which something heavy falls).
x is a fraction of the width (0 to 1), y is a pixel (0 to 1920). People stand at y 1270. Clues belong in x 0.06 to 0.94 and y 340 to 1300.

bg: day, dusk, night, snow, lineup, museum, room, cutaway (inside left, street right), dark, mountain (snowy peaks and meadow), summit (snow above the clouds), cave, hotel (striped wallpaper, red carpet), desert (table mountains and dunes), lakebed (a lake without water), greenhouse (glass walls, brick base), hall (blue diamond wallpaper, wooden floor), cork (pin board in the detective's office), harbor and harbor_night (open sea to the horizon from y 820), snowfield (white hills and firs, no buildings), polar (ice at night with green northern lights), dunes (wide flat desert in the evening, ground from y 700, so people can stand at different depths), airport (departure hall, a plane behind the windows), castle (stone hall at night, two arched windows, red carpet), bank (green marble, white columns, checkered floor), safe_inside (steel plates, gold bars at the right), brick (front of a brick house with a pavement), zoo (wooden fence, round trees, sand), zoo_yard (the same from further away, sand from y 620, for things that lie on the ground), gym (sports hall, wooden floor from y 760, so things can stand further back), meadow (field with low hills, horizon y 1000, for groups at scale 0.95) and meadow_close (the same field for one person at scale 1.5).

More hats: clown, crown, straw, pirate, wizard, helmet (astronaut), alpine (green with a feather), hood, swim (bathing cap with goggles), cowboy, diver (mask pushed up and snorkel), viking (long horns), viking_short (short horns).

Person: `x`, `emote` (idle, talk, shock, arrest, point, point_left, smile, hold = flat hand to the right, with `toy` true a tiny leaning tower stands on it and with `speak` true the mouth moves), `color`, `hat`, `hair`, `beard`, `mustache`, `glasses`, `monocle` (left, right), `apron`, `coat`, `medal`, `bag` (plain, moon), `shoes` [[r,g,b] or null, same], `pants`, `shadow` (human, goat), `sweat`, `look` (-1, 0, 1), `tag`, `tag_size`, `bubble` (use \n for two lines), `wax` (never moves or blinks), `follow` (eyes follow a swinging sprite, 2.2 is clear), `boxers`, `bib` (race number, digits 0 1 2 5 8, 2 and 5 are mirror images), `wrapped` (finish banner around the head), `burn` (sunburned: true, or with a pale mark: glasses, mask, bandana), `scarf` and `tie` (colour), `shades` (the sun's sunglasses), `braids` (colour, stiff, stick out sideways), `fur` (collar, colour), `tied` (rope over the shoes and two pegs), `scale` (1.5 in groups, 1.9 alone), `y`, `still`.
Left and right on screen are mirrored for the person: `shoes[0]` is on the left of the picture, which is the person's right foot.

Props (`t`): umbrella (x, y, px, bitten), sprite, board (text, size), sign, moon, chalk_moon, lamp, clocktower (hands "9:00" or null), house (color, door, snow), footprints (from, to, n), snowman, chalk_snowman, tub, table (w), shelf (6 items), photo, portrait, face (missing tooth 0 to 4), bite_plate (ridge), cheese_mayor, napkins, wall_window (broken, shards street or inside), pedestal (empty), eyes, bars, tent, boat, goat, pony, deputy (chew), puddle (w, drops), map (y, h, places [[name, fx, fy, colour]], route, umbrella), river (missing), bridge (s), icecream (y, s, melt 0 to 1, cherry, empty), cottage (y, s, windows, color, roof, door, plate, pots, umbrella in a window), fountain (y, s, missing), plinth (y, w, base, text), mirror (y, w, h, char, scale, head; shows the person really mirrored), finish (missing), banner (y, w, h), statue (y, s, nose true, false or "dashed", text), counter (y, w, h, px, items = sprites that stand on it, label), podium (y), bunting (y), boxers (y = top, px, wind), clothesline (y = ground, w, h, px, items true or false, wind), flag (y = ground, h, px, wind 1 or -1, boxers), smoke (y, s, wind), gust (y, h, n, wind), barrel (y, w, h), sailboat (y, s), bigtent (y, s, missing), parrot (y = centre, px, color, talk), ledge (y = top, w, h), sheep (y = ground, s, flip), quote (speech bubble anywhere, y = centre, text, size, tail left, right or down, missing), jar (y = bottom, s, text), hotel (y = ground, u = floor height, w, splash and umbrella = floor 1 to 4, sign), giraffe (statue, y = ground, u = floor height), giraffe_view (window, y = centre, w, h, floor 1 legs, 2 belly, 3 neck, 4 head), pool (y = bottom, w, h, missing), divingboard (y = ground, h, w), lifebuoy (s), sun (x, y, s, glasses true, false or "dashed"), billboard (y = ground, text), saguaro (y = ground, s, burn, face). drain (plug hole, y = centre, w, dry, missing), plug (y = bottom, s), pier (y = top, h, leg), rod (x, y to x2, y2), lines (tangled fishing lines: paths = lists of [fx, y], hot = index that is painted red, at, time). week (wall calendar, y = centre, w, days = list of pages, missing = index that was torn out), bean (plant in a pot, y = bottom, s, leaves, h = stem height, side 1 or -1, pot = colour, count true writes a number on every leaf). wall_hole (y = foot, s = scale, char = person whose exact outline is missing in the wall, rubble false), door (y = bottom, w, h, color, missing). snapshot (printed photo of a whole scene, x, y = centre, w, h, top = first row shown, scene = {bg, props, chars}), road (to the horizon, missing), road_roll (y = ground, s). adrift (floats without gravity: char = person or goat true, x, y = centre, s, rot), hourglass (y = bottom, s, level 0 to 1 = sand left on top, fall false = sand stands still), tree (y = ground, s), boat_load (rented boat, y = water level, s, sink 28 empty to 100 heavy, color, char = person in it, cargo = list of {grid or name, dx, dy, px, pal} on the edge, night), lighthouse (y = ground, s, lit), stairs (spiral staircase, y = ground, h), volcano (y = ground, s, missing, smoke false). pole (North Pole, y = ground, s, missing), compass (y = centre, r, to = [fx, y] the red needle points exactly there, wobble), beam (red dashed line that grows, x, y to x2, y2, at, time), polarbear (y = ground, s), camptent (y = ground, s, open shows the pole inside). dino (skeleton with three horns, y = ground, px 17, missing, wrong = head on the tail), suitcase (closed, y = bottom, w, h, color), belt (conveyor belt, y = top edge, run), xray (suitcase on the scanner screen, y = centre, w, h, label, items = list of {name or grid, dx, dy, px, turn = quarter turns, pal}). torch (y), ghost (bedsheet ghost, y = bottom, s, stain, still), bedsheet (white sheet, y = top edge, w, h, as = curtain, flag or table, ground = foot of the pole or table, holes [[dx, dy, r]], back = colour behind the holes), ballchain (floating chain and iron ball, y = centre, s). keypad (keys 1 to 5 and 6 to 0, y = centre, w, smudge = string of the dirty keys), safe (big closed safe with wheel and keypad, y = ground, s, smudge). cottage also takes `snow` (thick snow and icicles) and `drip` (melted snow drips from the roof). deputy takes `lift` (pixels higher, for a podium). zebra (y = ground, s, bare = without stripes), cement (wet cement from above, y = top edge, h, tracks = list in the order of time with kind ski, wheel or pogo and path [[fx, fy 0 to 1], ...], the last one lies on top, pogo leaves one print at every point), unicycle, skis and pogo (vehicles for a person, y = ground, s, unicycle and pogo with `front`), car (looks left, y = ground, s, color), crosswalk (street, y = top edge, missing). fridges (row of fridges as dominoes, x = left edge of the first, y = ground, w, h, pitch, n, first = colour of the first 0 to 7, split = so many fell to the left and the rest to the right, without it all stand, fall_at = second at which they fall now, phone = index with the red telephone on top, marks = list of [gap, colour] crosses on the floor). leaning_tower (y = ground, h, lean 1 or -1, dash = only the outline), field_fence (wooden fence across the picture, y = ground, s, off), gift_shelf (three boards of tiny towers, y = floor, w, phone = [board, place]). A sprite with `swing` hangs on a string and moves left and right. `"front": true` draws a prop in front of the people.

Sprite names: umbrella, crown, vase, teapot, fish, cactus, trumpet, pickle, donut, napkin, shoe, book, cat, soup, carrot, key, cheese, cake, magnifier, egg, paint, cherry, potato1 to potato4, nose, apple, telephone, dino_skull, dino_ribs, dino_tail, dino_leg, bone, fishbone.
Anything else can be drawn inside the JSON, so no case is limited to this list:

    {"t": "sprite", "x": 0.5, "y": 900, "px": 14, "pal": {"Z": [200, 90, 30]}, "grid": ["..ZZ..", ".ZZZZ.", "..KK.."]}

Letters without `pal`: K dark, W white, Y yellow, O orange, R red, B blue, G green, D dark green, N brown, S grey, P pink, V violet, T tan, C cyan, L light grey, H wood.
If a case needs a new prop, add it to `render_case.py` without changing existing ones.
