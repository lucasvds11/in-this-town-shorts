# 3D history Shorts: how to make one

True stories that nobody believes, told by small toy figures in real 3D scenes. English, 38 to 55 seconds, 10 shots, about 115 to 145 words.
World War 2 is the core, but every second video comes from another time or place (ancient world, Middle Ages, age of sail, 1700 to 1914, Cold War, sport, science, animals).

    python3 make3d.py history/hNNN-slug.py --stills /tmp/st             two pictures per shot plus /tmp/st/sheet.png, look at every one
    python3 make3d.py history/hNNN-slug.py --stills /tmp/st --shot 4    only one shot (counting starts at 0)
    python3 make3d.py history/hNNN-slug.py videos/hNNN-slug.mp4         the finished video, 25 to 45 minutes, start it in the background, it continues where it stopped. If you change a scene, delete its pictures in work/hNNN-slug/ (s04_*.png for shot 4)

Files of a story: `history/hNNN-slug.json` (title, texts, sources), `history/hNNN-slug.py` (the scenes). The video itself goes into the branch media with `python3 post.py --add videos/hNNN-slug.mp4`, never into main.
Read h001 and h002 completely before you write. They are the approved reference for quality, framing and pace.

## What works (numbers from YouTube, 31 December 2026)

3D history Shorts of tiny new channels, about one week old: "He Jumped Out of a Burning Bomber Without a Parachute" 177,000 views (channel with 126 subscribers), "500+ Kills. No Scope. They Called Him The White Death" 95,000, "This Tank Took 252 Hits and Drove Home" 89,000, "How Three Prisoners Hid a Tunnel Under a Gym Horse" 79,000, "Why This Warship Was Covered In Trees" 76,000.
What they share: one person or one object, one impossible sounding fact, a hard number, moving pictures from the first frame, a new picture every 3 to 5 seconds, two to three words of caption at a time, 36 to 83 seconds.
The same stories get copied a lot (tail gunner without parachute, ship disguised as an island, bear Wojtek, White Death, Olympic marathon by car). Prefer a story that is not everywhere yet. If you take a known one, it needs a better fact or a better picture.
The old series fell from about 1,000 views per video to under 30 when it went from 3 to 7 videos a day. Never make more than 4 a day.

## Facts

1. Everything said or shown must be true and supported by at least two independent sources that you have opened today. One of them should be a museum, an archive, an army or navy history page, a university, a newspaper or a book. Put the links into `sources` and name the sources in the description.
2. Where sources disagree, say the careful version ("at least a hundred", "the story goes") or leave it out. Never invent a quote, a number, a name or a feeling. A famous anecdote without a source is a legend: call it that or drop it.
3. Compare every sentence of the finished script with the sources once more before you render.

## Taste

Funny and warm, never mean. No blood, no wounds, no bodies, no torture, no suicide, no sexual topics. Death can be mentioned in one calm sentence, never as a joke.
No genocide, no Holocaust, no atrocities, no terror as a topic. No swastikas, SS runes or other Nazi symbols, no Nazi salute, not even small in the background: German soldiers get plain grey uniforms and the plain cross from `roundel("de", ...)`. No glorifying of any army or leader, no politics of today, no living people, no religion as the punchline, no other studio's characters.
Weapons may appear when the story needs them. Nothing that explains how to build one.

## Script

1. First sentence: who or what, plus the impossible thing, in at most 14 words. No greeting, no "did you know". Example: "In 1942, Britain had an insane plan. An aircraft carrier made of ice."
2. One thought per shot, 7 to 18 words. Spoken language, short sentences, active verbs. Every shot makes you want the next one ("But", "So", "Now").
3. A turn in the middle, the best fact near the end, a last line that lands (a dry fact, not a moral). No "follow for more" in the voice.
4. Numbers in feet, miles and pounds, because two thirds of the viewers are in the United States.
5. Use `say` when the voice reads something wrong: ("... called G.I. Joe.", s6, {"say": "... called G I Joe."}).

JSON: `title` (max 90 characters, a hook without spoiler, no #shorts), `description` (2 lines, one question for the comments, "Sources: ...", then the hashtags), `tags`, `topic` (era and kind), `music` (tense, epic, quirky, sad), `sources`.

## Scenes

A shot is a function that builds its scene and returns `f(t, d)`. f is called for every picture: t = seconds since the start of the shot, d = its length. Set positions from t, never add them up, pictures are rendered in any order.
`SHOTS = [(sentence, function, options), ...]`. Options: `big` (large text on top, for example a year or a number, at most 11 characters per line, `big_at` seconds), `sfx` [(name, at, volume, length)], `hold` (extra seconds), `lead` (silence before the voice), `min` (shortest length), `full` (True: every picture is rendered instead of every second one, needed for flapping wings, running, falling, sudden flashes and everything else that is fast, otherwise it turns transparent, costs double), `say`, `exposure` (brighter or darker, for example .3), `cy` (height of the captions, normally 1335).
Sounds: whoosh, boom, hit, shot, ricochet, splash, crack, pop, click, type, bell, ding, flap, steps, horn, alarm, engine, rumble, wind, sea, fire, rain, crowd.

`studio.py` has figures (`Fig`, 14 hats, moods, poses, walk, run, talk), birds and bats (`Bird`), planes, ships, sailing ships, tanks, trucks, houses, huts, trees, crates, barrels, tables, flags, rooms, windows, maps, the sea, skies, smoke, fire, splash, rain, snow and the camera. Read its docstrings.
For the 1800s and for crowds (since h003): `masonry` (brick town house), `BRICKS`, `boxes` (many boxes as one fast object), `freeze` (bakes a posed figure or house, `copy()` of it is cheap: 60 people cost almost nothing), `lady`, `Horse`, `jackscrew`. `Fig.reach(side, point)` puts a hand exactly on a bar, rope or cup, call it last. Sound: whistle.
For the air war (since h004): `Wellington` (real size bomber you can stand on), `torn` and `drape` (holes and marks on curved surfaces), `Blaze` (fire in the wind), `GLOW` (flames and tracers, `mat(emit=)` next to a lamp turns pink and white), `Streamer` (scarf), `canvas`, `retube` (moving rope).
For animals, Egypt and France before 1850 (since h005): `Giraffe` (neck bends to any point, `mouth(point)` puts the lips on a hand or bucket, raincoat, boots), `HIDE` (pattern), `Cow`, `turban`, `robe`, `fleur`. In h005 itself: `grandhouse` (French town house with slate roof), `hang` (rope between two moving points), `bicorne`, `umbrella`.
For London, buses and night streets (since h006, all in h006 itself): `RT` (double-decker with lit inside, riders, driver, conductor), `leaf`, `tower`, `spans` (Tower Bridge, opens with `lift`), `london` (Thames by night), `post` (street lamp), `signal`, `cap` (peaked cap that leaves the eyes free, `hat="officer"` makes everybody look angry from above), `smile`.
For WW2 on the ground (since h007, all in h007 itself): `Sherman` (real size, soft barrel, `pump` inflates it), `howitzer`, `halftrack` with loudspeakers, `compressor`, `bicycle` with moving wheels, `beret`, `sidecap`, `star`, `tent`, `hedge`, `rhine`.
For the Middle Ages, mountains and galleys (since h008, all in h008 itself): `Galley` (war galley with lateen sail that opens, oars, cradle for the road), `boat`, `Banner` (waving flag with a pattern), `land` + `ALP` + `ridge` (real mountain landscape from a height function, peaks at most 30 to 50 high or they hide the sky), `grove`, `cypress`, `olive`, `Ox`, `team`, `Flip` (walking copies, 100 animals cost almost nothing), `bake` (like freeze, keeps every colour), `cap`, `man`, `soldier`, `spear`, `wall`, `tower`, `tentm`, `plankroad`, `rollers`.
For trainers, Australia and flying over land (since h009, all in h009 itself): `Anson` (twin engine trainer you can look into, `glass=False` for close pictures of the pilot), `paddocks` (farm land from above, move it with location.y), `outback`, `farmhouse`, `fence`, `Chute` (parachute with a man), `Sheep`, `Roo` (kangaroo), `cumulus`, `paper` (newspaper without words).
Before you take a point from `matrix_world` in f(t, d), call `bpy.context.view_layer.update()`, otherwise hands grip where the object was one picture ago. `freeze` keeps only one colour of an object that was frozen before, use `copy` there.
Build what is missing from box, cyl, ball, lathe, slab, body, loft, tube and rock. The object the story is about must be built with care, it is the reason people stop scrolling. If something is useful for later stories, add it to studio.py with a docstring and do not change how existing things look.

Framing, learned from the first videos:
- 9:16 is narrow. At lens 36 and 5 m distance you see 1.9 m of width. Two figures stand at x -0.6 and 0.6, three need 6 m distance. Nobody important may be cut off at the edge.
- The first picture of the video already shows the impossible thing, large and in motion.
- Something important sits between y 350 and 1250 of the picture. Captions are at 1335, the YouTube buttons cover the right edge below 1100 and everything below 1600.
- Faces: 1.2 to 1.7 m camera height, figures turned at most .5 away. Hands must not cover faces or go through bodies. A figure looks at what matters: `look`.
- Small dust `Puffs` look like flying pebbles in clean scenes, leave them out. If something rises or moves slowly, let it go in visible jerks and keep the camera still for the first seconds.
- Captions lie at knee to hip height of figures 6 m away. Kneeling or sitting people there lose their faces: put them elsewhere. Rooms need walls of 7 to 8 m when something tall stands in them, otherwise the top is black.
- Bright yellow and orange turn pale in the sun: darker paint and `exposure` -.4.
- A camera that swings around an object within a second turns to smear between two rendered pictures: give that shot `full` or swing slower.
- Every shot moves: camera travels with `ease(t / d)`, and something in the scene moves too. Change distance, height and place between shots: wide, close, top view, inside, outside. Never two similar shots after each other.
- Backgrounds are filled: hills, trees, houses, clouds, a map or a window on the wall. No empty grey floors.
- Action fits the words: what the voice says happens in the picture at that moment, not seconds before. The start of every sentence is in work/hNNN-slug/plan.json.
- Light: `sky("golden")` and `sky("morning")` look best, `night` needs lamps. Inside use one large warm `area` and one weak cold one.
- `mat(..., grain=, scale=)` on very large objects looks blotchy, use a small scale (.3 to 1.5) there.
- Rendering costs time: at most about 60 trees or houses as `copy()`, at most 100 particles. A picture should take 2 to 4 seconds. If one takes more than 6, simplify the scene.

## Check before it goes out

The two stills per shot miss the action between them: render five small pictures per shot before the long render (falling things, hands, people who sink into something). Every `full` second costs about 100 seconds of rendering, 40 of them take 90 minutes.
Look at the sheet and then at the single pictures: nothing cut off, nothing floating, nothing inside each other, no black faces, the right number of things, clothes and machines fit the time, the picture shows what the sentence says. Fix and render the shot again until it is good.
After the final render: ffprobe (1080x1920, 24 pictures per second, sound, 38 to 58 seconds, under 30 MB), then take one picture per second out of the finished video and look at all of them.
