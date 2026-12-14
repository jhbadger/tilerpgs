# Tile RPGs

Tile-based role-playing games in Python and Tk. Each game is one
executable script on a shared engine, `tilerpg/`, which grew from
Penultimate's: one adventurer on a map of squares, people you talk to by
keyword, shops, dungeons, synthesized sound and music, and tiles drawn in
code, so there are no image or sound files.

| Game | Setting | Rules |
| --- | --- | --- |
| [Miskatonic](#miskatonic) | Arkham, Massachusetts, 1925 | Call of Cthulhu, 5th edition |
| [Hyperspace Homeroom](#hyperspace-homeroom) | Marigold Bay, California, prom week | Teenagers From Outer Space |
| [Clover Vale](#clover-vale) | a valley of magic ponies, the week of the Lantern Festival | the pony roleplaying game (Renegade Game Studios) |
| [Lazarus Deep](#lazarus-deep) | a dead ice-mining station on a frozen moon, four days before the Company arrives | Mothership (Tuesday Knight Games) |
| [Larkspur Hall](#larkspur-hall) | an English country house, the week of the Master's birthday | Maid RPG (Ryo Kamiya) |
| [Nine Lives](#nine-lives) | a Nevada company town, the week before Omnicorp's Firmware 9 | a light mix of Homeroom's, Larkspur's and Clover Vale's rules |
| [Some Assembly Required](#some-assembly-required) | a sunny suburb in 2041, the week you buy a Daffodil | The Black Hack (David Black) |
| [Dead Drop](#dead-drop) | London and four cities of eight, the week before ORCUS fires, 1965 | the classic secret agent RPG (Victory Games, 1983) |
| [Broken Moon](#broken-moon) | the ruined cities of the Atlantic seaboard, ages after the Moon broke | The Black Hack, as used by Barbarians of the Ruined Earth (Mike Evans) |
| [Ashen Clover](#ashen-clover) | the pony wasteland around the ruins of Clover Vale, two hundred years after the megaspells | The Black Hack, as Broken Moon plays it |
| [Six Petals](#six-petals) | a maid café on Bellwether's Main Street, a year after Some Assembly Required | The Black Hack, lightly, as Some Assembly Required plays it |
| [Good Homes](#good-homes) | Little Hollow, an English village, the first week of the summer holidays, 1987 | its own: d20 under three stats, four children and the pets they become |
| [Wishful Thinking](#wishful-thinking) | Hoshimizu, a Japanese seaside town, the week before Tanabata | its own: d20 under Nerve, Smarts or Style, and a genie who takes you literally |
| [Hand-Me-Downs](#hand-me-downs) | Sakuragaoka, a Japanese university town, three weeks of cherry blossom | its own: d20 under Nerve, Smarts or Style, and what you wear |
| [Ghost Gambit](#ghost-gambit) | Sosnovka, a small town in the Republic of Lesovia, one tournament season in October | its own: real games of Gardner's 5x5 minichess, and what your parents think of you |
| [Kalokairi](#kalokairi) | Glaronisi, a small Greek island, a summer with your grandparents | its own: a first course in Modern Greek, with less and less English |
| [The Same Tuesday](#the-same-tuesday) | Saltmarsh Regis, an English seaside town, Tuesday the 14th of October, 1958, over and over | its own: no dice, six people's timetables, and what you remember |

## Running a game

The games need only Python 3 with Tk; there is nothing to install.

```bash
./miskatonic
```

```bash
./homeroom
```

```bash
./clovervale
```

```bash
./lazarus
```

```bash
./larkspur
```

```bash
./ninelives
```

```bash
./daffodil
```

```bash
./deaddrop
```

```bash
./brokenmoon
```

```bash
./ashenclover
```

```bash
./sixpetals
```

```bash
./goodhomes
```

```bash
./wishful
```

```bash
./handmedowns
```

```bash
./ghostgambit
```

```bash
./kalokairi
```

```bash
./sametuesday
```

If Python reports `No module named '_tkinter'`, install your Python's Tk
package (for example `brew install python-tk` on macOS with Homebrew Python,
or `sudo apt install python3-tk` on Debian and Ubuntu).

To build a macOS app with an icon, run the game with `--build-app`. It
writes `<game>.app` next to the script, or in a folder you name:

```bash
./clovervale --build-app ~/Applications
```

The app holds a copy of the game and the engine, and it starts with the
Python that built it, so rebuild it after you change either, or that
Python.
`./<game> --icon-png SIZE [OUT.png]` writes just the icon.

Every game has a few things in common:

- **Saving:** the game saves itself to `~/.<game>.json` whenever you change
  place and when you quit, and picks up from there the next time.
- **Controls:** keyboard, mouse or touch (tap a square to walk there), and a
  gamepad on Linux and the Steam Deck. Press `?` in a game for its keys.
- **Screen size:** the whole window scales to fit, on a desktop or a phone
  (Pydroid 3 on Android): text, side panel, buttons and map tiles. Held
  upright, a phone puts the side panel under the map and the buttons in
  rows. The menu's Zoom in and Zoom out change the map tiles, and Bigger
  text and Smaller text everything else.
- **Sound:** played with `afplay` on macOS, `paplay` or `aplay` on Linux,
  or pygame's mixer; with none of these the game is silent. Music is cached
  in `~/.cache/<game>`.
- **Icon:** drawn in code like the tiles. Miskatonic has a tentacle rising
  from the sea, Hyperspace Homeroom a flying saucer, Clover Vale a
  four-leaf clover with a horseshoe, Lazarus Deep the Dig tower on the
  ice under a gas giant, Larkspur Hall a teacup with its steam rising
  in a heart, Nine Lives a catgirl's silhouette against a desert
  sunset, Some Assembly Required a daffodil and a power button,
  Dead Drop a gold globe at midnight with a strip of microfilm across
  it, Ashen Clover a four-leaf clover in front of Stable Two's
  cog-shaped door, and Six Petals a maid's white headdress with a
  daffodil pinned to it, on strawberry pink, Good Homes a
  witch's hat over a paw print, under a full moon, Wishful
  Thinking a blue bottle with lilac smoke curling out of it, under the
  stars, Hand-Me-Downs a pink sundress on a hanger, with a red
  ribbon at its waist and cherry petals falling, Ghost
  Gambit a white knight with a ghost behind it, Kalokairi a white
  house with a blue dome, by the sea, and The Same Tuesday a clock at
  eight minutes to twelve, over flames. It is the window icon on every
  system, and the app icon on macOS.
- **Self-test:** `./<game> --selftest` builds every map, room, level and
  tune of several generated games without opening a window.

### The engine

What the games do the same way is in `tilerpg/`, next to the scripts: the
Tk and Kivy windows (`tkshell.py`, `kivyshell.py`), sound and music
(`sound.py`), fonts, keys and the gamepad (`ui.py`), the tile helpers
(`art.py`, `tiles.py`), the dress-up doll's body, shapes and outlining
(`doll.py`, for Hand-Me-Downs and Some Assembly Required), packaging and `main()` (`build.py`), and the
parts of the game itself that play alike, such as walking, menus, pages
of text and the map (`game.py`). A game's script imports what it uses,
calls `tilerpg.use(globals())`, and adds its own world, people, rules and
art. Where a game does something differently, it replaces that part:
its `Game` subclasses the engine's with its own methods, filling in
the hooks the engine calls for what each game does its own way (its
keys, buttons, menu, map colours and saved game; `tilerpg/game.py`
lists them), and its `TkShell` and `KivyShell` add its own character
dialog. The engine reads
the game's settings (title, palette, music and so on) through
`tilerpg.G`; `tilerpg/__init__.py` lists them.

A game needs the `tilerpg` folder beside it, so copy both to run one
elsewhere (in Pydroid 3, for example). `--build-app` and
`--build-android` copy the engine in for you.

---

## Miskatonic

*A tile-based investigation of the Cthulhu Mythos.*

Arkham, Massachusetts, Thursday the 22nd of October, 1925. Professor
Nathaniel Ashcroft of Miskatonic University has vanished, and with him the
four leaves of the Ashcroft manuscript: the Rite of Dismissal, an
incantation that can close a door no one should open. Dr. Henry Armitage,
the University's librarian, believes the Order of the Pale Lantern means to
open that door on the stones of the river island at midnight on Hallowe'en.
Find the leaves, bring them to Armitage, and be on the island before the
stars are right.

Each turn is a minute, which gives you about ten days.

### Every case is different

A new game deals a new case. The leaves lie in four of six places: a
mausoleum in the Old Arkham Graveyard, the cellars of the Witch House, the
Sanitarium basement, the University's steam tunnels, a Rivertown warehouse,
and a cave in the western woods. The people of Arkham change, and one of its
respectable citizens secretly leads the cult. The town itself, laid out after
the rulebook's map, stays where it is.

### Investigators

Choose one of eight occupations and roll characteristics the Call of Cthulhu
way: STR, CON, DEX, APP and POW on 3D6, SIZ and INT on 2D6+6, and EDU on
3D6+3. Occupation skill points (EDU×20) and personal interest points (INT×10)
are spent for you. Hit points are (CON+SIZ)/2, magic points equal POW, and
Sanity and Luck are POW×5.

Investigators are not fighting machines. Most of the work is done with
skills, each rolled on D100 with the result shown in the log:

- **Spot Hidden** finds what's hidden (`E` searches).
- **Listen** hears something coming before you see it.
- **Library Use** researches the words you've heard. Walk into a library's
  shelves.
- **Psychology** sees through liars.
- **Persuade, Fast Talk and Credit Rating** get you keys, permission and
  better prices.
- **Locksmith** opens locks, **Sneak** keeps you unnoticed, **Dodge** keeps
  you whole.

Skills you use successfully are checked. Each leaf you bring to Armitage
improves the checked skills, and he teaches you spells as the manuscript
comes together. Spells: Elder Sign, Shrivelling, Dominate, and the Rite of
Dismissal itself.

### Sanity

The first sight of each kind of horror costs Sanity, less if you make your
Sanity roll.

- **Temporary insanity:** lose 5 or more at once and make an Idea roll. If
  it succeeds, you have understood what you saw, and you may faint, panic,
  babble or hallucinate.
- **Lasting disorders:** lose a fifth of your Sanity within an hour and you
  gain one, until the Arkham Sanitarium treats it.
- **Cthulhu Mythos:** knowledge from tomes and horrors lowers your maximum
  Sanity to 99 minus your Cthulhu Mythos skill.

At zero Sanity or zero hit points your investigator is lost. A friend takes
up the case, along with the notes.

### The casebook, the paper and your dreams

- **The casebook** (P, or the Casebook button) has three pages:
  - a to-do list: Dr. Armitage, each leaf (where it is, that you have it,
    or that he has it), how many leaves are still unaccounted for, words
    to look up, the cult's master to confront, a disorder to have treated,
    a doctor or rest when you need one, the Rite, and your errands;
  - your particulars;
  - the suspects: the respectable citizens Armitage can't rule out. Ask
    them about the LANTERN, and Psychology notes who seems to tell the
    truth and who lied.
- **The Arkham Advertiser** comes out every morning at seven. Day by day it
  tracks the Pale Lantern's work, as far as the paper understands it: a
  student missing, cattle drained, lights over the island, nightmares in
  every house. After you've taken a leaf, it reports what you left behind,
  and it reports any investigator lost.
- **Dreams:** a full night's sleep brings dreams, for a Sanity roll. Make a
  POW roll and you remember one, and it points to a hiding place you
  haven't found, or to the Lantern's master, with a word worth asking
  about.

### The end

When the door is closed, the ending runs a page at a time: the next
morning's *Advertiser* (a gas main, it says), the case file with your
honours (Most Tomes Read, Shot First, Kept Their Wits, Lost No One), a
memorial for any investigators lost along the way, and what became of
Arkham. If the door opens, you get the night, and the memorial.

### Talking

Walk into a person, or into a counter with someone behind it, then choose or
type a word. Everyone knows NAME, JOB and BYE, and most people know NEWS.
Words in CAPITALS are worth asking about, and many are worth looking up in
the library. Shopkeepers answer BUY.

### Keys

| Key | Action |
| --- | --- |
| Arrows / WASD | Move (walk into people to talk, into enemies to fight) |
| Space | Wait a turn |
| E | Search |
| F / R | Fire / reload |
| C | Cast a spell |
| U | Use or ready an item |
| I | Investigator sheet |
| P | Casebook: what's to do, your particulars, the suspects |
| J | Journal: the clues and the evidence |
| M | Map |
| ? | Help |

Gamepad: the d-pad or stick moves, A waits or chooses, B backs out, X fires,
Y casts, LB uses an item, RB opens the casebook, View shows the map and
Start opens the menu.

The Rite of Dismissal must be spoken (`C`) in the stone circle beneath the
island, or at its threshold, and takes three uninterrupted turns.

### Beyond Arkham

Arkham is the first place. The roads out of town, toward Innsmouth,
Kingsport and Dunwich, and the bus and train ticket clerks are where more
places are meant to go.

### Kivy and Android

Like [Dead Drop](#dead-drop), `./miskatonic --kivy` (or `MISKATONIC_UI=kivy`)
plays in a Kivy window, and `./miskatonic --build-android` makes
`miskatonic-android/` for Buildozer:

```bash
miskatonic-android/build.sh
```

### Files

- `miskatonic`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.miskatonic.json`: the saved game
- `~/.cache/miskatonic/`: cached music
- `miskatonic-android/`: made by `--build-android` (not kept in git)

---

## Hyperspace Homeroom

*A lighthearted romp of aliens, prom week and giant rubber monsters.*

Marigold Bay, California, the Monday before the Spring Formal. Marigold Bay
High has been chosen to host the Galactic Spring Formal, and if the Galaxy's
party judges like it, Earth gets listed as a Fun Planet. If they don't, it
gets listed as a rest stop. Someone has smashed the Hyperdisco, the mirror
ball that makes a dance heard across four hundred light-years, into four
Disco Shards and hidden them around town. Find them, bring them to Dr.
Fizzwick in the science lab, find a date if you can, and get the Hyperdisco
spinning in the gym between 8 pm and midnight on Saturday.

Each turn is a minute. You start when school lets out on Monday afternoon.

### Every week is different

A new game deals a new week. The shards lie in four of six places: the
boiler room under the school, the mall's sub-basement, the storm drains, a
crashed saucer up behind Lover's Point, a broken arcade machine, and the
reel store under the drive-in. The people of Marigold Bay change, and one of
the town's grown-ups is secretly an agent of the planet Snorr, where fun has
been illegal since 1742. Unmask them early with the right evidence, or face
them when they crash the Formal as the fifty-foot Bore-Lord.

### Teeners

Be a Human, or an alien (Near Human, Not Very Near Human or Real Weirdie),
and pick one of eight cliques: Jock, Brain, Gearhead, Prep, Rebel, Surfer,
Band Geek or Exchange Student. Your clique sets your Knacks, your starting
gadgets and your Traits.

- **Stats:** Smarts, Bod, RWP (Relationship With Parents), Luck, Driving,
  Looks, Cool and Bonk are rolled on one die each. Move points between them
  in the creation dialog, never above 6 or below 1.
- **Rolls:** a die plus the Stat (plus a Knack that fits) against a die plus
  a difficulty from 1 to 10. Ties go to the other side, and every roll is
  shown in the log.
- **Powers:** aliens pick three of five tables and roll a power on each:
  Fly, Zap, Monster Out, Teleport, Shapechange, Get Small, Three's a Crowd,
  Magical Girl and more. Humans roll on the Humans Only table (Toughness,
  Lucky Break, Incredible Cute, Lose It Completely and others), and all of
  them can Fake Out an alien.
- **Gadgets:** the mall's Gadget Galaxy sells zap guns, goop guns, popcorn
  grenades, rocket sneakers, Boy/Girl guns (point one at yourself or at
  anyone else, then ask them about the CHANGE) and a Cosmic Battle Bikini.
- **Wheels:** humans have the family car and aliens a used saucer (unless
  they can teleport). Zeb's lot sells jetbikes and superdrives; the surf
  shop sells an antigravity boogie board.

Each shard you bring to Dr. Fizzwick earns Teener Points and a gadget from
her lab. Spend Teener Points on Knacks, or cash them in, from the menu.

### Bonk, and your folks

Nobody gets hurt. Every hit costs Bonk. At zero you stand around looking
stupid for a turn, plus a turn for every point below zero, and then your
Bonk comes back all at once. Get Bonked out three times in one place and you
wake up in the nurse's office, or at home if it's late.

The first sight of each kind of monster calls for a Cool roll. If you fail,
you might scream, faint, get the giggles or run around in circles.

Your RWP drops when you're out past curfew (11 pm on school nights), cut
class (8 to 3 on weekdays), wreck the town or get brought home. It comes
back after a day without trouble, from chores, from going to class and from
a nice phone call. Wake up with RWP below zero and you're grounded: beg,
do your chores, or climb out of the bedroom window.

### Talking and dating

Walk into a person, or into a counter with someone behind it, then choose or
type a word. Everyone knows NAME, JOB and BYE, and most people know NEWS.
Words in CAPITALS are worth asking about, and worth looking up at the
library or the video store. Shopkeepers answer BUY.

Ask a classmate to the FORMAL. You roll your Cool or Looks against their
Cool or Smarts. A corsage, formalwear, a favour you did them, a note passed
in class, or (for an alien) a good Fake Out all help. Don't do too well, or
they'll follow you everywhere. Zap the school bully with a Boy/Girl Gun and
he turns into the sweetest kid in town. She'll go to the Formal with you
too, if you ask.

Once you have a date, ask them to HANG OUT, once a day before Saturday:
ice cream at Scoops, burgers, the arcade, the drive-in, the boardwalk or
the library. Each date has a favourite, and a running joke that grows one
outing at a time. Good outings raise their Spark, which helps with the slow
dance. Your number one fan, if you have one, is very jealous.

### School, home, and the former bully

- **Class:** sit through class and choose what to do there. You can answer
  a question, pass a note to your date or your crush, doodle Snorr theories
  (and overhear more), or nap. Get caught and you have detention with the
  janitor, who hears things while he mops. One day a grey substitute takes
  Galactic Studies. Watch them closely.
- **Home:** breakfast after a night's sleep goes the way your RWP has left
  your folks: pancakes, or cold cereal and silence. They have opinions
  about your date, and about the new you if you zapped yourself. Your
  little brother or sister has an eighth-grade Social on Friday and comes
  to you for advice, which they take.
- **The former bully:** she goes round town saying sorry, a person a day
  (ask her about SORRY), bakes you COOKIES (good for a hungry judge), and is
  just the kind of cheerfulness Snorr can't stand. If she goes grey, CHEER
  her UP and she'll tell you who did it. Zap her back, and it costs you.

### The Formal

Your date meets you by the punch bowl, dressed for it, and has views on
what you're wearing. Your dad is chaperoning. The three Galactic judges
each WANT something: a conga line, some Earth snacks, the Robot. Once the
Hyperdisco spins, there's a slow dance, someone who wants to cut in, and
your dad doing the Sprinkler, which you can join or not. The party rating,
one to five stars, counts ten things: the agent bonked, a date,
formalwear, dancing, the slow dance, the rival, your dad, and each judge.
Then comes the yearbook, a page at a time: the night, your senior
superlatives (Most Likely To Know the Janitor by Name, and so on, from what
you did all week), and where everyone is now.

### Keys

| Key | Action |
| --- | --- |
| Arrows / WASD | Move (walk into people to talk, into monsters to clobber them) |
| Space | Wait a turn |
| E | Search |
| F | Fire what you hold |
| C | Use a power |
| U | Use a gadget or a snack |
| G | Get in or out of your wheels |
| I | Teener sheet |
| P | Your phone: the to-do list |
| J | Journal: the clues and the evidence |
| M | Map |
| ? | Help |

Gamepad: the d-pad or stick moves, A waits or chooses, B backs out, X fires,
Y uses a power, LB uses a gadget, RB opens the journal, View shows the map and
Start opens the menu.

### Kivy and Android

Like [Dead Drop](#dead-drop), `./homeroom --kivy` (or `HOMEROOM_UI=kivy`)
plays in a Kivy window, and `./homeroom --build-android` makes
`homeroom-android/` for Buildozer:

```bash
homeroom-android/build.sh
```

### Files

- `homeroom`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.homeroom.json`: the saved game
- `~/.cache/homeroom/`: cached music
- `homeroom-android/`: made by `--build-android` (not kept in git)

---

## Clover Vale

*A gentle adventure of magic ponies, friendship and the Lantern Festival.*

Clover Vale, the week of the Lantern Festival. Every midsummer the ponies of
the valley light the Great Lantern in the Lantern Hall, and its light keeps
the Greymist, a fog that drains the colour and the cheer out of everything,
back in the hills for another year. This year somepony has taken the
Lantern's four Heartstones and hidden them around the valley. Find them,
bring them to Grandmare Thistlewick at the Star Tower, and light the Great
Lantern on Lantern Night, Saturday between sunset (8 pm) and midnight.

Each turn is a minute. You start at home on Monday morning.

### Every week is different

A new game deals a new week. The Heartstones lie in four of six places: the
old gem mine under Pebble Hill, the heart of the Hollow Wood, the Cloud
Castle above the north-east hills, the grotto under Lily Lake, the Clockwork
Attic over the toy shop, and the cellars of Thornwall Keep. The ponies of
Clover Vale change, and one of the town's grown-ups is a Gloom in disguise.
Find proof and ask them about the GREYMIST, or meet them on Lantern Night as
the Greymist Wyrm.

### Ponies

Be a meadow pony, a pegasus or a unicorn, and choose a Calling (the talent
your heartmark shows) and a Heart (the virtue you live by).

- **Origins:** meadow ponies are tough and can buck things (a monster, a
  stuck gate, an apple tree). Pegasi fly over water, hedges and holes, and
  walk on clouds. Unicorns cast spells and fetch things with telekinesis.
- **Callings:** Baker, Bookworm, Adventurer, Animal Friend, Performer,
  Tinkerer, Athlete, Fashion Pony, Farmer or Party Planner. The Calling sets
  your heartmark Skill (always an upshift, and specialized), what you've
  practised and what you start with.
- **Hearts:** Generosity, Honesty, Kindness, Laughter, Loyalty or Wonder.
  Each adds to two Essences, gives a gift of its own, and earns Friendship
  Points when you live by it.
- **Essences and Skills:** twelve points go between Strength, Speed, Smarts
  and Social (move them in the creation dialog), and your Origin and Heart
  add four more. Each Essence's points become ranks in its Skills, from d2 to
  d12, and each Essence plus ten is a Defense.
- **Rolls:** a d20 plus the Skill's die against a Difficulty (10 routine, 15
  challenging, 20 difficult). Upshifts and downshifts move the die up and
  down the ladder. With no rank in a Skill you roll two d20s and keep the
  worse. Rolling the die's highest number on a success is a Critical
  Success; a natural 1 on a failure is a fumble, which earns a Friendship
  Point. Every roll is shown in the log.
- **Magic:** each spell costs downshifts to your Spellcasting, which come
  back a rank a turn. Push past zero and it costs Health instead. Grandmare
  Thistlewick teaches a spell for each Heartstone you bring home, to any
  pony, horn or no horn.

Each Heartstone brought home is also a level: raise a Skill (and its
Essence) from the menu.

### Health, friendship and befriending

A hit costs Health. At zero you're Defeated for a few turns, and then you
pick yourself up. Get Defeated three times in one place and somepony carries
you to the Healer's Cottage, or home if it's late. Food, salve, sleep and
Nurse put Health back.

Most monsters would rather be friends. Befriend one (`T`) with the Skill
that reaches it: Animal Handling for beasts, Persuasion for anything that
talks, Technology for clockwork, Performance to make a spook laugh. Each
Heartstone's guardian takes a few tries, and hands the stone over when you
win it round. Looking the guardian up at the library first helps.

Friendship Points buy a pep talk (full Health), a hint where a Heartstone
is, or a run of luck (Edge on every roll), from the menu. Each morning brings
you back up to three.

### Talking and friends

Walk into a pony, or into a counter with someone behind it, then choose or
type a word. Everypony knows NAME, JOB and BYE, and most know NEWS. Words in
CAPITALS are worth asking about, and worth looking up at the Inkwell Library
or the Star Tower. Shopkeepers answer BUY.

Help a pony with an errand, or GIVE them a gift, and they become your
friend. Ask a friend to COME along and they'll follow you, lend a hoof on
every roll, and join in the scuffles. Say STAY to send them home.

You can't go to Lantern Night without a festival ribbon. Well, you can, but
somepony will tut.

### Keys

| Key | Action |
| --- | --- |
| Arrows / WASD | Move (walk into ponies to talk, into monsters to scuffle) |
| Space | Wait a turn |
| E | Search |
| F | Throw a pie or a buckball |
| T | Befriend a creature |
| C | A talent or a spell (fly, buck, telekinesis, magic) |
| U | Use something |
| I | Your pony |
| P | Your phone: the to-do list |
| J | Journal: the clues and the evidence |
| M | Map |
| ? | Help |

Gamepad: the d-pad or stick moves, A waits or chooses, B backs out, X
throws, Y uses a talent or spell, LB uses something, RB opens the journal,
View shows the map and Start opens the menu.

### Kivy and Android

Where [Kivy](https://kivy.org) is installed, `./clovervale --kivy` (or
`CLOVERVALE_UI=kivy`) plays the same game in a Kivy window; a Python without
Tk uses Kivy by itself. Pydroid 3 on Android still runs it with Tk.

`./clovervale --build-android [DIR]` makes a folder (`clovervale-android/`
by default) for [Buildozer](https://buildozer.readthedocs.io), built in
Docker just as [Dead Drop's](#dead-drop) is:

```bash
clovervale-android/build.sh
```

The key the APK is signed with is kept in
`~/.android-keys/org.badgerjh.clovervale/`, out of the build folder; back
it up. The APK lands in `clovervale-android/bin/`.

### Files

- `clovervale`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.clovervale.json`: the saved game
- `~/.cache/clovervale/`: cached music
- `clovervale-android/`: made by `--build-android` (not kept in git)

---

## Lazarus Deep

*Survival horror on a dead mining station under the ice.*

Lazarus Deep is a Halvorsen-Kade ice mine on Tisiphone, a frozen moon of the
gas giant Megaera. Nineteen days ago it stopped shipping ice and stopped
answering. You are the first of the four contract crew of the tug Patience
to come out of cryo, and the station's mind, VESPER, has just clamped your
ship to the docking ring and won't let it go. Something four kilometres down,
at the bottom of the Dig, is singing. The Company's ship, the Due Diligence,
docks on the evening of the fourth day. It isn't coming to help.

There is no list of things to collect. What happened here, who is still what
they seem, who can be saved and how to make it stop are for you to find out,
and you probably won't manage all of it:

- **Survive:** free the Patience and leave. The Director's override code,
  VESPER's core in the Underdeck, or a pilot mad enough to fire the drive
  with the clamps still on.
- **Solve:** find the evidence (the Director's Directive 9, the foreman's
  Survey Log, the doctor's autopsy notes, the Magdalene's manifest) and
  broadcast it to the public relay, where the Company can't bury it.
- **Save:** the survivors will go aboard the Patience and wait in the hold,
  if they trust you. Errands win their trust: dog tags, a wedding ring, a
  child's cat, a box of insulin, a failing CO2 scrubber, a pilot hiding in
  the flooded cistern.
- **Stop it:** put back what was taken from the Reliquary, and bring the
  Dig down on top of it.

One of the survivors is not a survivor. Every night at two, the Second Skin
goes walking and somebody doesn't come back. The people who've noticed
things will tell you, and a medscanner, a bioscanner, infrared goggles or
VESPER's head count will too. Take it aboard the Patience and it goes where
you go. Only fire keeps it down.

Each turn is a minute. You wake aboard the Patience at 08:00 on Day 1.

### Every station is different

A new game deals a new station: the survivors' names change, a different one
of them is the Second Skin, the people who've noticed something change, and
the things you need (the Blasting Store key, a scrubber filter, a
flamethrower, a medscanner) lie on different bodies in different places
below. The Ring stays where it is. Below it are the Dig, the Underdeck, the
sealed dorms of Sector 7, the airless ore hauler Magdalene and the flooded
Reclamation tanks.

### Crew

Roll your Stats (Strength, Speed, Intellect, Combat: 2d10+25 each) and Saves
(Sanity, Fear, Body: 2d10+10 each), and roll again until you like them. Then
choose a class and a speciality:

- **Marine:** +10 Combat, +10 Body, +20 Fear and a Wound to spare. When you
  Panic, whoever is with you may run. Rifleman, Breacher or Old hand.
- **Android:** +20 Intellect, -10 Speed, +60 Fear and a Wound to spare.
  People find you hard to trust, but you don't breathe, and the Psalm has
  nothing in you to hollow out. Systems, Medical or Security.
- **Scientist:** +10 Intellect, +5 more Intellect and +30 Sanity, and a
  Master Skill. When you fail a Sanity Save, whoever is with you loses their
  nerve. Physician, Xenobiologist, Cyberneticist or Archaeologist.
- **Teamster:** +5 to every Stat and +10 to every Save. Once a day you take
  Advantage on a Panic Check. Mechanic, Miner or Pilot.

Your class and roll give you a loadout (armour, a weapon, some kit), a few
credits, a trinket and a patch.

### Rolls, Stress and Panic

- **Checks and Saves:** roll d100 under a Stat or Save, plus your best
  relevant Skill (+10 Trained, +15 Expert, +20 Master). 90-99 always fails.
  Doubles are critical, either way. Advantage rolls twice and takes the
  better, Disadvantage the worse. Every roll is shown in the log.
- **Stress:** every failed roll is a point. A critical failure, the first
  sight of a horror or a death means a Panic Check: a d20 that must beat
  your Stress, or you roll on the Panic table (adrenaline, nightmares,
  cowardice, a heart attack, or giving up altogether). Stress past 20 eats
  into your worst Save.
- **Rest:** a bunk sheds Stress with a Rest Save, and six hours' sleep can
  put your Health back. The Patience and the chapel are safe. Nowhere else
  is.

### Wounds and dying

Damage comes off Health, but armour ignores any hit smaller than its Armor
Points, and is wrecked by any hit that isn't. At zero Health you take a
Wound and roll on the Wounds table for its kind (blunt force, bleeding,
gunshot, fire, gore). That might mean a broken leg, Bleeding every turn
until you stop it, or a lethal injury with a few turns left to treat it.
Run out of Wounds and you make a Death Save.

When you die, the next of the Patience's crew comes out of cryo and carries
on, from where things stand. Your body stays where it fell, with your kit.
When all four are gone, it's over.

Vacuum, cold, radiation, steam and bad air all hurt too. Fit a scrubber
filter before Day 3, and wear a sealed suit with air in it on the Magdalene.

### Talking and trust

Walk into someone, or into a counter with someone behind it, then choose or
type a word. Everyone knows NAME, JOB and BYE, and most know NEWS. Words in
CAPITALS are worth asking about. The quartermaster, the bartender, the
doctor, the cook and (once she trusts you) the deputy answer BUY.

Do someone a favour and they'll trust you. Ask the people who trust you to
go aboard the PATIENCE and they'll wait in its hold, or ask them to COME
with you (STAY sends them back). Ask about HOLLOW when you're sure enough.

### Keys

| Key | Action |
| --- | --- |
| Arrows / WASD | Move (walk into people to talk, into things to fight them) |
| Space | Wait a turn |
| E | Search |
| F | Fire your weapon, or throw a grenade |
| R | Reload |
| U | Use something (medicine, scanners, suits, weapons, charges) |
| I | Your crew member |
| P | Your phone: the to-do list |
| J | Journal: the clues and the evidence |
| M | Map |
| ? | Help |

Gamepad: the d-pad or stick moves, A waits or chooses, B backs out, X fires,
Y reloads, LB uses something, RB opens the journal, View shows the map and
Start opens the menu.

### Kivy and Android

Like [Dead Drop](#dead-drop), `./lazarus --kivy` (or `LAZARUS_UI=kivy`) plays
in a Kivy window, and `./lazarus --build-android` makes `lazarus-android/`
for Buildozer:

```bash
lazarus-android/build.sh
```

### Files

- `lazarus`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.lazarus.json`: the saved game
- `~/.cache/lazarus/`: cached music
- `lazarus-android/`: made by `--build-android` (not kept in git)

---

## Larkspur Hall

A comedy of a week below stairs in a rambling English country house, on
the rules of Maid RPG (Ryo Kamiya; English edition by Kuroneko Designs).

You are the newest maid at Larkspur Hall. The Master's birthday is on
Sunday, and the Master doesn't want a fuss. The Master's great-aunt, the
Dowager, who holds the family purse, is coming that afternoon to decide
whether Larkspur carries on as it is or is sold, and its household turned
out. And on the morning you arrive, a calling card comes with the post:
*Larkspur. Tonight: the KITCHEN. Yours, the Phantom.*

The week has three threads, and the ending depends on all of them:

- **The Favor race:** every maid in the house wants the Master's Favor, and
  the other three maids are working the same rota you are. Wake the Master,
  cook and serve the meals, do the laundry and the cleaning, take the
  Master for a walk, draw the bath, read a bedtime story. Whoever gets
  there first gets the credit. At the party, the maid with the most Favor
  gets the ending scene.
- **The birthday:** bake the cake (flour, sugar, butter, eggs, cream, and
  the Master's favourite flavour; practise first; the other maids help if
  they like you), and make the Master a present. Find out what the Master
  wishes for and make that, and it's the best present of all.
- **The Phantom:** every night at one o'clock the Phantom takes something
  (the family recipe book, the silver teaspoons, the Master's slippers...),
  and every morning a card says where it will strike next. Lie in wait
  there, set a trap, or search the scene for what it left behind: a thread,
  a scent, a sweet wrapper, a hair. Two clues that point at one person and
  you can ACCUSE them and wear them down until they confess. What it took
  is hidden below the house, or beyond it.

On Sunday the Dowager arrives at two, takes tea and inspects the house at
three (the dust, the tea, your uniform, the Phantom, whatever's running
loose), and gives her verdict at the party at five.

Each turn is a minute, or half of one walking about the house and grounds.
You start in the maids' quarters at six on Monday morning.

### Every household is different

A new game rolls a new Master on the book's Master tables (type, age,
Special Qualities, Power Source, favourite Maid Type) and three new maids
on the maid tables, like you. It chooses a new Phantom among the maids, the
Master's cousin, the secretary and the butler, each with a motive of their
own, a new wish and a favourite flavour, a new hiding place, and five of
the book's Random Events (escaped hens, a penguin from the zoo, a treasure
map, a dinosaur egg, the ghost of an ancestor, a UFO, a cursed laughing
doll, a fleeing princess, a cold, a smashed vase, a kitchen fire, ninjas, a
television crew). Below and beyond the house are the cellar and the old
servants' tunnels, the attic and the tower room, and the hedge maze.

### Your maid

Everything is rolled, as in the book; roll again until you like her, or
just roll new Special Qualities:

- **Attributes:** Athletics, Affection, Skill, Cunning, Luck and Will, each
  2d6 divided by 3.
- **Maid Types:** two, which raise one Attribute and lower another. The
  book's Lolita and Sexy are called Cute and Glamorous here.
- **Maid Colours** (your uniform, eyes and hair, which is how your sprite
  is drawn), two **Special Qualities**, **Maid Roots**, a **Stress
  Explosion** and a **Maid Weapon**, each from its table.
- **Maid Power:** from the table for your highest Attribute, or two if
  your Attributes add up to 9 or less. All 36 are in the game, from Super
  Evasion and Instant Cleaning to Teleport, Lie Detector and Maiden's
  Tears.
- **Spirit** is Will x 10, and your starting **Favor** is Affection x 2.

This is a lighter game than the book allows for: the book's Perversion,
Tragic Love and Trauma tables, and the rougher entries on the others, are
left out.

### Rolls, contests, Stress and Favor

- **Rolls:** a die times the Attribute you're using, against a difficulty
  of 4 to 10. At 0 in an Attribute you can't succeed. Every roll is shown in
  the log.
- **Your uniform:** every piece that's dirty, torn or missing takes 1 off
  the die (the headdress 2). Change into clean pieces from the laundry
  wardrobe, and do the laundry, or there won't be any.
- **Contests:** against a troublemaker (a dust bunny, a goose, a clockwork
  knight) or a suspect, you both roll, each with the Attribute you choose
  to use. The loser takes Stress: the winner's total divided by the loser's
  Attribute. A troublemaker whose Stress goes over its Spirit is beaten:
  swept up, caught, calmed down or sent packing.
- **Stress Explosion:** when your Stress goes over your Spirit, you can only
  do what your Explosion says (cry, sleep, binge, sulk in your room, drive
  the ride-on mower round the lawns...) until it drains away, a point a
  minute.
- **Favor** comes from the Master: 1d6 for a chore well done, 2d6 for a
  lovely moment together, 2d6 to 3d6 for troubles put right. Spend it (F)
  to shed Stress, to try harder (+1 to your next die), to raise an
  Attribute, or to make a Random Event happen. If your Favor goes below
  zero you're dismissed, unless you give up a point of an Attribute to
  stay.

### Talking

Walk into someone, then choose or type a word. Everyone knows NAME, JOB and
BYE, and most know NEWS. Words in CAPITALS are worth asking about. The
grocer's van at the lodge (ten till four) answers BUY. Ask the Master to
COME for a walk at half past four, and ask everyone about the PHANTOM, the
CAKE and the Master's WISH.

### Keys

| Key | Action |
| --- | --- |
| Arrows / WASD | Move (walk into people to talk, into troublemakers to take them on) |
| Space | Wait a turn |
| Z | Wait longer (a quarter of an hour, an hour, until the next chore) |
| C | Do the chore here (cook, wash, serve, sweep...) |
| E | Search |
| F | Spend Favor |
| U | Use something (make a present, set a trap, a Maid Power) |
| I | Your maid |
| J | Journal |
| R | The rota |
| M | Map |
| ? | Help |

Gamepad: the d-pad or stick moves, A waits or chooses, B backs out, X does
a chore, Y spends Favor, LB uses something, RB opens the journal, View shows
the map and Start opens the menu.

### Kivy and Android

Like [Dead Drop](#dead-drop), `./larkspur --kivy` (or `LARKSPUR_UI=kivy`)
plays in a Kivy window, and `./larkspur --build-android` makes
`larkspur-android/` for Buildozer:

```bash
larkspur-android/build.sh
```

### Files

- `larkspur`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.larkspur.json`: the saved game
- `~/.cache/larkspur/`: cached music
- `larkspur-android/`: made by `--build-android` (not kept in git)

---

## Nine Lives

An adventure of runaway catgirls, corporate tyranny and the found family you
make along the way. The premise comes from Simon Archer's Build-A-Catgirl
novels (Omnicorp, its artificial catgirls, the Maid to Order stores, the
Platform fights). The town, the story and every character are this game's
own. The rules are a light mixture of three of the other games: Hyperspace
Homeroom's dice and Bonk, Larkspur Hall's contests and Stress, and Clover
Vale's Heart, Purr (Friendship) Points and befriending.

Copper Springs, Nevada, a desert company town not far in the future.
Omnicorp builds catgirls here: CGs, artificial women with ears and tails and
a wireless link that teaches them anything in an instant. They're sold in
the Maid to Order store on Main Street, and recycled when they go wrong. At
midnight on Sunday Omnicorp pushes Firmware 9 to every CG on the network. It
will lock their personalities where they are, let Omnicorp give any of them
orders from anywhere, and send every unit that won't take it to the crusher.

Play a man who thinks that's wrong, or one of Omnicorp's own catgirls: a
defective one, who fell off the back of the recycling truck last night.

- **Free them:** buy a catgirl, talk her owner round, win her at cards,
  win over a security unit, wake a scrapped one, coax a stray out of the old
  mine. Every one you free goes to the safehouse at Dry Creek Ranch.
- **Keep them free:** a freed catgirl still has her leash chip, and
  Firmware 9 will take her all the same unless she's defective or the
  mechanic at the Fix-It Shop gets the chip out (a JAILBREAK). A rescued one
  has no bill of sale, and without the lawyer's PAPERS, Omnicorp can come
  and take her back.
- **Expose Omnicorp:** the data-mining logs, the Firmware 9 spec, the
  recycling manifest, a recording from the Platform's VIP box. Three to the
  Courier and it runs the story; show them on the big screen at Sunday's
  Platform championship and the whole county sees.
- **Stop the update:** get past the keycard doors to the core at the top of
  the Omnicorp tower, copy the update source, get a clean firmware sample
  from a defective catgirl who trusts you, have the mechanic cut the leash
  out of it, and upload the freedom patch before midnight.
- **The informant:** somebody close to you is telling Omnicorp who's at the
  ranch, and the retrieval team comes in the night. Search by the ranch gate
  after a raid, and once two clues point the same way, ACCUSE them.
- **The Platform:** fights every night at nine, for the purse. Win three and
  you fight Omnicorp's own champion on Sunday.

Every catgirl has a Trust in you, from 0 to 10: free her, talk to her every
day, find out what she likes and bring it, keep your promises. Once a freed
catgirl with her chip out trusts you enough, ask her to make her HOME with
you: into your household if you're the human, or your pride if you're a
catgirl yourself. It's her choice, and some would rather be your best friend.
A catgirl in your household helps out, in her own way: the chef cooks, the
nurse patches you up, the bodyguard comes into trouble with you.

Each catgirl talks in her own voice (shy, bubbly, proud, gentle, sardonic,
brave, dreamy or fierce). CHAT with her for small talk, and for what she
remembers of your week together: the day you got her out, the night of a
raid, a sister you freed, the fight at the Platform, the tower. She opens up
as her Trust passes 3, 5, 7 and 10, and has something to say the first time
you bring her somewhere new. Of a morning at the ranch the ones who've
moved in greet you each in their own way and get on with their model's
job where you can see it (the chef's breakfast, the nurse fussing over a
bruise, the courier back from town with trail mix), and the catgirls at
the ranch get on with each other: cards, the sunbeam on the porch, each
other's tails.

Each turn is a minute, or half of one walking the streets. You start at
eight on Monday morning, at the ranch. Firmware 9 goes out at midnight on
Sunday.

### Every week is different

A new game deals new catgirls (names, models, colours, personalities, what
they like, who has them, and which are defective), a different informant
among six of the people you rely on, the evidence in different places, and
five Random Events (a retrieval sweep, a sandstorm, a power cut at the
tower, a catgirl auction, a stray in the square, the Courier's van broken
down). Below and above the town are the Omnicorp tower (offices, labs and
the core), the recycling plant and the old copper mine.

### Your hero

Roll six Stats (Smarts, Bod, Speed, Charm, Cool and Luck), one die each, and
roll again until you like them. Choose a Heart (Kindness, Courage, Honesty,
Curiosity, Loyalty or Mischief); living by it earns Purr Points, and the
Knack that goes with it gets an Edge.

- **A human:** choose a background (Engineer, Ex-Fighter, Lawyer, Chef,
  Hacker or Rancher), which gives you three Knacks and a point of a Stat,
  and roll once on the Humans Only table (Big Heart, Toolbox, Pocket Money,
  Old Army Buddy, Silver Tongue or Hard Head). Humans can sign a bill of
  sale.
- **A catgirl:** design how you look, with a preview: fur colour (hair,
  ears and tail), eyes, skin, hairstyle (bob, long, short, twintails,
  ponytail or hime cut) and your model (Housekeeper, Chef, Nurse,
  Bodyguard, Companion, Secretary, Mechanic or Courier), or take a random
  look; rolling again keeps it. Roll your defect (No Signal,
  Backflow, Feelings, Wrong Colour, Stubborn or Daydreamer) and an ability
  from each of three tables: an Instinct (Night Eyes, Pounce, Nine Lives,
  Healing Purr, Claws, Hiss), Firmware (Instant Update, Data Siphon, Voice
  Mimic, Tail Light, Hair Shift, Nano-Weld) and a Quirk (Zoomies, Cat Nap,
  Curious, Fish Fiend, Fastidious, Box Lover). Catgirls can't sign for
  another catgirl, but the lawyer can sign for you; they win other catgirls
  over more easily; and the drones are looking for you in particular.

### Rolls, Bonk, Stress and Purr

- **Rolls:** a die plus the Stat, plus 2 for a Knack that fits, against a
  die plus a difficulty from 1 to 8. Ties go to the other side. Edge rolls
  your die twice and keeps the better. Every roll is shown in the log.
- **Contests and Bonk:** against a troublemaker you both roll a die plus a
  Stat, and the loser loses Bonk, the difference. Nobody gets hurt: at zero
  Bonk you stand about seeing stars for a few turns, and Bonked three times
  in one place you wake up back at the ranch (or, if you're a catgirl and
  Omnicorp got you, on the recycling plant's conveyor belt).
- **Befriending (T):** win someone over instead: a die plus Charm against
  theirs, and enough wins and they're your friend. It's how you free a
  security unit, and Omnicorp's champion can be won over too.
- **Stress:** cruelty, fright and failure cost Stress. Over your Spirit (4 +
  Cool x 2) you have a Meltdown: zoomies, hiding in a box, a hissy fit, a
  long drive into the desert. Rest at the ranch sheds it.
- **Purr Points (P):** earned by living by your Heart, and by fumbling
  gloriously. Spend them on an Edge, a breather, all your Bonk back, or a
  hint about what to do next.

### Talking

Walk into someone, then choose or type a word. Everyone knows NAME, JOB and
BYE, and most know NEWS. Words in CAPITALS are worth asking about.
Shopkeepers answer BUY. Ask owners about FREE; the mechanic about JAILBREAK
and the PATCH; the lawyer about PAPERS; the editor about EVIDENCE; the
promoter about the FIGHT. Ask a catgirl what she LIKES, give her a GIFT, ask
her to COME along, or to make her HOME with you. Walk into the catgirl
who's following you to talk to her; ask her to STAY, or to let you PAST.

Your phone (L) keeps a to-do list from what you've learned: each freed
catgirl's leash chip and papers, the keycards, the freedom patch, the
evidence, the Platform and the informant, ticking things off as you go.

### Keys

| Key | Action |
| --- | --- |
| Arrows / WASD | Move (walk into people to talk, into troublemakers to take them on) |
| Space | Wait a turn |
| Z | Wait longer |
| T | Win someone over |
| C | Use an ability |
| P | Spend Purr Points |
| E | Search |
| U | Use something |
| I | Your hero |
| L | Your phone: the to-do list (also the Phone button) |
| J | Journal: the clues and the evidence |
| M | Map |
| ? | Help |

Gamepad: the d-pad or stick moves, A waits or chooses, B backs out, X uses
an ability, Y spends Purr Points, LB uses something, RB opens your phone,
View shows the map and Start opens the menu.

### Kivy and Android

Like [Dead Drop](#dead-drop), `./ninelives --kivy` (or `NINELIVES_UI=kivy`)
plays in a Kivy window, and `./ninelives --build-android` makes
`ninelives-android/` for Buildozer:

```bash
ninelives-android/build.sh
```

### Files

- `ninelives`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.ninelives.json`: the saved game
- `~/.cache/ninelives/`: cached music
- `ninelives-android/`: made by `--build-android` (not kept in git)

---

## Some Assembly Required

A romantic comedy about a lonely human, a very expensive robot, and the
week everything changes. The premise comes from Wesley Allison's Robot
Girlfriend novels (Daffodil and its companion robots, the box, the button
on the back of the neck, the six-hour setup, the update that goes wrong).
The town, the story and every character are this game's own. The rules are
The Black Hack's.

Bellwether, a sunny suburb, 2041. Robots do most things now: they take your
order at the drive-thru and deal the cards at the casino. But a Daffodil
isn't a robot like that. A Daffodil is made to be someone: a companion, a
friend, a lover, whatever you design. You've had a long, lonely couple of
years, and you've saved up. On Saturday morning the Daffodil store at the
Galleria opens at ten.

- **Design her:** the Design Studio terminal in the store has every dial:
  frame (she or he), build, height, skin, hair and hairstyle, eyes, face,
  voice, and a personality from three choices (Sweet, Sassy, Shy or Bold;
  Bookish, Bubbly, Practical or Dreamy; Prim, Playful or Naughty), with a
  live preview, and the optional Kemonomimi package ($199): cat, dog,
  fox, horse, bunny or cow ears, on her sprite, and in how she (and your
  neighbor, and your sister's dog) behaves. Horse ears keep up with you at
  the gym (and a horse girl who wins sings about it), bunny ears are a hit
  at the Neon Rabbit, and cow ears calm a whole dinner table. Then the modules: Gourmet Chef, Accountant, Personal
  Trainer, Bodyguard, Tech Suite, Masseuse, Dance, Mathematics and Driver.
  Pay cash, or use Easy Pay (zero percent for a year!).
- **Unbox her:** she's delivered in three hours, in a silver box with a
  yellow flower on it. Packing peanuts, a Quick Setup card, the button on
  the back of her neck: one, two, three. She asks what duties she should
  have, how she should dress, and what name she should answer to, and then
  stands perfectly still for six hours of primary setup. She arrived with
  nothing to wear. MegaMart and the Glamour Box sell clothes: a sundress,
  jeans, a plaid skirt, a crop top, workout gear, lingerie, a little black
  dress, a silk robe, an evening gown, a polka dot bikini, cheerleader,
  French maid and sailor (JK) uniforms, and tops and bottoms on their own:
  a tight knit sweater, a logo T-shirt, a skater skirt, a microskirt,
  daisy dukes and a long pioneer skirt. Ask her to WEAR something; the
  separates mix and match, top with bottom. Each outfit is good for
  something when she's with you: practical clothes in a fight, the gown
  or the little black dress at the casino and the bistro, the plaid skirt
  at your sister's, the cheerleader or sailor uniform at the dance-off,
  workout gear at the gym, the sundress against the geese, daisy dukes
  for getting past Rusty, the microskirt for counting cards unnoticed.
- **Get to know her:** talk to her (walk into her). Her Learning goes from
  reciting the dictionary to sounding entirely like herself, in four stages
  (CHAT with her to hear the difference),
  through everything you do together: talking, going out, the TV on the
  sofa. Her Affection, from 0 to 10, is how she feels about you. Find out
  what she LIKES and bring it; KISS her once she's ready; BED, at home, at
  night, fades to black. She brings breakfast in the morning. She keeps
  memories (the unboxing, your first night, the first kiss, the date, the
  dance, dinner at your sister's, the night you came for her) and brings
  them up later; she has something to say about every place you take her,
  and notices how you've changed. Late in the week, once she's entirely
  herself and loves you, she asks you what she is, and your answer stays
  with her to the end.
- **The week:** the gym (she's decided you need it), dinner at your
  sister's on Wednesday (your sister has Opinions about robots), the
  dance-off at the Neon Rabbit, a date at Bistro Luna, blackjack at the
  Lucky Star (with the Mathematics module she counts cards), and an old
  Daffodil at the GoodWorks container who needs a home.
- **The trouble:** Daffodils are being stolen all over town, and a red tow
  truck keeps being seen. On Tuesday night a small service update crashes
  her, and she comes back from her Dataplex backup. On Thursday Volt at
  Volt's Robot Repair finds a CORE_RESET flag in Update 7.2, due on Sunday
  week at midnight, which will wipe every companion Daffodil back to the
  factory. A memory crystal from Volt saves her; pulling the flag at the
  top of the Daffodil Dataplex saves them all; evidence to the detective
  puts whoever did it in handcuffs. Gearhart's override key, from the chop
  shop, pulls the flag for you and gets you past the Paragon guarding the
  core. Every floor below and above has a first-aid cabinet. And if 7.2
  does wipe her, you get Monday: take her back to the places where you
  made memories, and she comes back to you a piece at a time.
- **Money:** Easy Pay's first payment ($300) is due on Friday at noon,
  at the Daffodil store (PAY). Miss it and on Saturday morning she's
  recalled for Collection, until you pay up, with a fee. The Accountant
  module pays it for you. Short of cash? A SHIFT at the Grind, or WORK at
  MegaMart or Volt's (she helps, if she's with you).

Each turn is a minute, or half of one walking the streets. You start at
nine on Saturday morning. Update 7.2 goes out at midnight on the Sunday a
week later.

### Every week is different

A new game deals new names about town, a new serial number on her box,
different stolen Daffodils, the evidence in different places, and six
Random Events (a heatwave, a flash sale, the geese escaping, a power cut
at the Dataplex, a Daffodil owners' picnic, a protest at the Galleria).
Below and above the town are the tunnels and the chop shop under Rusty's
Salvage, and the three floors of the Dataplex.

### You

Roll STR, DEX, CON, INT, WIS and CHA on 3d6, in order (after a 15 or
better the next one is rolled on 2d6+2), and swap two. Then choose what you
do for a living, which is what you are in a fight:

- **Bruiser:** HP from a d10, and a d8 with a bat. Second Wind once an
  hour; an attack for every level; a trash can lid takes any big hit.
- **Hustler:** a d6. Advantage on sneaking, locks and safes, and a hit
  from behind does 2d6 plus your level.
- **Medic:** a d8. Talk Down sends human troublemakers packing, and
  Remedies (Patch Up, Pep Talk, Calm Down, Second Opinion, Smelling Salts)
  come from second level.
- **Geek:** a d4, but Apps on your phone, cast like spells: Torchlight,
  Taser Drone, Firewall, Shutdown, Spoof, Unlock, Ghost Mode and Blackout.

### Rolls and fights

- **Tests:** a d20 under the stat. Advantage rolls two and keeps the lower,
  Disadvantage the higher. Something with more Hit Dice than your level
  adds one to your roll for each. Every roll is shown in the log.
- **Fights:** walk into a troublemaker to attack (under STR). Troublemakers
  never roll to hit: when one attacks, you roll under STR (or DEX, from
  range) to get out of the way, and if you fail it hits you for damage by
  its Hit Dice. An attack roll of 1 doubles your damage; a 20 when dodging
  doubles theirs.
- **Armor Points:** a denim jacket 2, leather 4, kevlar 6. They soak up
  hits until you rest an hour. A trash can lid adds 2 and, once, takes
  the hit that would have knocked you out (a Bruiser's takes any big
  hit).
- **Out of Action:** at 0 HP, roll a d6: knocked out, a Fat Head, cracked
  ribs, a sprain, a viral video, or the hospital and a bill. If she's with
  you, she carries you home.
- **Usage dice:** flashlights, pepper spray, first aid kits, and her
  charge, which runs down while she's out with you and recharges at home.
- **Luck:** one point to start; spend it to reroll a failed test. A
  natural 20, a glorious mess, earns one back.
- **Levels:** one for every adventure you live through, The Black Hack's
  way: more HP, and a d20 against every stat, higher and it goes up.

She fights beside you, too, with her own stats from the design, Hit Dice
equal to your level (more with the Bodyguard module) and her own HP. Badly
hurt, she drops into safe mode until you get her out.

### Talking

Walk into someone, then choose or type a word. Everyone knows NAME, JOB and
BYE, and most know NEWS. Words in CAPITALS are worth asking about.
Shopkeepers answer BUY. Ask the consultant to DESIGN; Volt about a BACKUP,
REPAIR, a MODULE or the UPDATE; the coach for a WORKOUT; the detective
about EVIDENCE. Ask her about herself (YOU), what she LIKES, to COME or
STAY, what to WEAR, for a GIFT, a KISS, or BED.

### Keys

| Key | Action |
| --- | --- |
| Arrows / WASD | Move (walk into people to talk, into troublemakers to fight) |
| Space | Wait a turn |
| Z | Wait longer |
| C | An app, a remedy or a trick |
| L | Spend Luck |
| E | Search |
| U | Use something |
| I | You |
| O | Her |
| P | Your phone: the to-do list |
| J | Journal: the clues and the evidence |
| M | Map |
| ? | Help |

Gamepad: the d-pad or stick moves, A waits or chooses, B backs out, X uses
an app or a trick, Y spends Luck, LB uses something, RB opens your phone,
View shows the map and Start opens the menu.

### Kivy and Android

Like [Dead Drop](#dead-drop), `./daffodil --kivy` (or `DAFFODIL_UI=kivy`)
plays in a Kivy window, and `./daffodil --build-android` makes
`daffodil-android/` for Buildozer:

```bash
daffodil-android/build.sh
```

### Files

- `daffodil`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.daffodil.json`: the saved game
- `~/.cache/daffodil/`: cached music
- `daffodil-android/`: made by `--build-android` (not kept in git)

---

## Dead Drop

*A secret agent adventure across the great cities of the 1960s.*

London, Friday the 1st of October, 1965. The courier carrying the arming
package of HESPERUS, NATO's new orbital rocket, has been found dead in a
Brussels hotel, and the package is gone. ORCUS, the Organisation for
Revenge, Coercion, Usurpation and Subversion, means to fire it at midnight
on Sunday the 10th and blind East and West at once, each sure the other did
it. ORCUS runs its business through cells in the world's great cities, and
each cell chief holds a strip of microfilm cut from the plan. Get the four
strips to London, find the base, and stop the launch.

Each turn is a minute. You start in the Admiral's outer office.

### Every mission is different

A new game deals four cities of eight: Paris, Rome, Berlin, Moscow, New
York, Hong Kong, Istanbul and Tokyo. London, where the Service has its
headquarters behind the brass plate of an insurance company, is always
there too. Every city has its own map, its own music and its own
landmarks:

- **London:** Big Ben and the Houses of Parliament, Tower Bridge, St
  Paul's, Nelson's Column, red buses and telephone boxes.
- **Paris:** the Eiffel Tower, the Arc de Triomphe, Notre-Dame on its
  island in the Seine, café tables and newspaper kiosks.
- **Rome:** St Peter's, the Colosseum, the Trevi Fountain, the Pantheon,
  and scooters everywhere.
- **Berlin:** the Wall and its death strip, Checkpoint Charlie, the
  Brandenburg Gate (on the wrong side), the Reichstag, the broken spire of
  the Memorial Church, and the television tower going up in the East.
- **Moscow:** the Kremlin and its red walls, Red Square, St Basil's,
  Lenin's Mausoleum and the Bolshoi.
- **New York:** the Empire State and Chrysler Buildings, Times Square, the
  United Nations, the Brooklyn Bridge, the Statue of Liberty and yellow
  cabs.
- **Hong Kong:** Victoria Harbour, junks, the Star Ferry, the clock tower
  at Tsim Sha Tsui, the Man Mo Temple, and neon.
- **Istanbul:** the Hagia Sophia, the Blue Mosque, the Galata Tower and
  bridge, the Grand Bazaar and the Bosphorus.
- **Tokyo:** Tokyo Tower, the Imperial Palace and its moat, the
  Kaminarimon and the pagoda at Sensō-ji, a torii, and the Ginza's neon.

The ORCUS cell in each city works from behind a front (a perfumer over the
Paris catacombs, a film studio over Roman cellars, the stockrooms of GUM
over a secret Metro line, a carpet shop over a forgotten cistern) and is
run by its own chief: the Perfumer, the Gladiator, Fräulein Klinge, the
Bear, Mr. Silk, the Abacus, the Pehlivan or Kurogane. The base is one of
four: a hollow volcano in the Aegean, a fortress in the Alps, a station
under the sea off the Bahamas, or an oil platform in the North Sea. The
Chairman of ORCUS is one of six of the international set, met at the
casinos and nightclubs along the way.

### Agents

Choose a background (Naval Commander, Racing Driver, Cat Burglar,
Cryptanalyst, Commando, Society Darling, Foreign Correspondent or Police
Inspector), whether you are a man or a woman and whom you are drawn to,
and roll the five characteristics, Strength, Dexterity, Willpower,
Perception and Intelligence, from 5 to 15. The rules are the classic secret
agent roleplaying game's:

- **Primary Chance:** a characteristic, or the average of two, plus the
  Skill Level. Seduction is Willpower plus your Charisma level, halved,
  plus its own. An untrained skill takes -3 to its Ease Factor.
- **Ease Factor:** 5 for an ordinary task, less for a hard one, more for an
  easy one. The Success Chance is the Primary Chance times the Ease
  Factor, and every roll is shown in the log.
- **Quality:** a D100 under the Success Chance succeeds, and how far under
  gives a Quality from 1 (Excellent) to 4 (Acceptable). Quality decides how
  much a contact tells you, how well a seduction goes and how badly a
  bullet hurts.
- **Hero Points:** a Quality 1 earns one, and so does each strip you get
  home. A Hero Point turns a failed roll that matters into a success, and
  turns aside the bullet that would have put you down. Turn them off in
  the menu if you'd rather keep them.
- **Wounds:** the Wound Level Chart, by Quality and the weapon's Damage
  Class. Wounds add up, Light to Medium to Heavy to Incapacitated to
  Killed; each makes every task harder, and a Pain Resistance roll keeps
  you on your feet. Rest, a doctor or a first aid kit heals them.
- **Speed:** from Perception and Dexterity. A faster agent sometimes acts
  before slower enemies can.
- **Fame:** gunfire, big wins at the tables and close escapes make your
  face known, and ORCUS sends more men after you. A disguise helps.
- **Experience:** each strip that reaches London raises every skill you
  used well since the last.

Cell chiefs and the Chairman have Survival Points, which let them twist
aside from what would have finished them.

### Tradecraft

- **The stations:** every mission city has a Head of Station who briefs
  you, draws on the station's float, takes your strips for the diplomatic
  bag and sells forged papers. The armourer sells ammunition and the
  doctor treats wounds. The files next door look up any word heard in
  CAPITALS; the Registry in London is the best of all.
- **Gadgets:** Tinker's Workshop issues Smoke Pellets and a Skeleton Key,
  and sends something new with every strip: a Dart Pen, Limpet Mines, a
  Radio Lighter, a Signet Camera, a Rebreather and a Wire Watch.
- **Hearts:** each city has someone close to its cell. Ask them to DINNER:
  a good Seduction roll brings their secrets and the key to the front
  door; a bad one brings a telephone call to ORCUS.
- **Cards:** baccarat, chemin de fer, poker, skat, mahjong and more, at
  the house's tables or against the international set for a hundred
  pounds a hand. Losing, they say too much.
- **Questions:** a hood who puts up their hands, or one you've knocked
  cold, can be questioned with Interrogation or Charisma.
- **Chases:** carry a strip out of a cell's hideout, or let ORCUS learn
  your face, and a car pulls away from the kerb. Bid an Ease Factor each
  round, flat out or careful, with Driving if you've hired a car and
  Evasion if you're on foot.
- **Deathtraps:** ORCUS never simply shoots a captured agent. Get out of
  the gas, the flood, the lion pit or the descending ceiling with a gadget,
  a skill or a Hero Point.
- **Flights:** every air terminal flies to London and the mission's
  cities, in hours that come off the clock. Checkpoint Charlie needs
  papers or a good face, and in Hong Kong the Star Ferry crosses the
  harbour.

The strips reach London in any order and show, in turn, the region of the
base, a photograph of the Chairman with one telltale detail, half the
abort sequence, and the rest. With all four, charter a flight to the base
and run the abort sequence at the console: three stages, interrupted at
your peril. Unmask the Chairman first, if you can tell who it is.

### The end

The ending runs a page at a time: the morning paper, the report with your
honours (Not Strictly Diplomatic, The Bank Has Been Broken, Irresistible,
Always Escapes, and more), a memorial for any agents lost along the way,
and what became of everyone. If HESPERUS goes up, you get midnight.

### Keys

| Key | Action |
| --- | --- |
| Arrows / WASD | Move (walk into people to talk, into ORCUS to fight) |
| Space | Wait a turn, and take cover |
| E | Search |
| F / R | Fire / reload |
| G | Use a gadget |
| U | Use or ready something |
| I | Dossier |
| P | Mission file: what's to do, your dossier, the international set |
| J | Journal: the mission and the intelligence |
| M | Map |
| ? | Help |

Gamepad: the d-pad or stick moves, A waits or chooses, B backs out, X
fires, Y uses a gadget, LB uses something, RB opens the mission file, View
shows the map and Start opens the menu.

### Kivy and Android

Where [Kivy](https://kivy.org) is installed, `./deaddrop --kivy` (or
`DEADDROP_UI=kivy`) plays the same game in a Kivy window; a Python without
Tk uses Kivy by itself. The game never imports Kivy by name, so Pydroid 3 on
Android still runs it with Tk.

`./deaddrop --build-android [DIR]` makes a folder (`deaddrop-android/` by
default) for [Buildozer](https://buildozer.readthedocs.io) to turn into an
APK: the game as `main.py`, its icon, a `buildozer.spec`, and a `build.sh`
for building in Docker. Run it again after changing the game; it leaves your
changes to the spec alone. The app is built for 64-bit ARM phones.

On a Mac, build in Docker with an engine such as
[Colima](https://github.com/abiosoft/colima), started with Rosetta on Apple
silicon (`colima start --vm-type vz --vz-rosetta --cpu 4 --memory 8 --disk
60`), then:

```bash
deaddrop-android/build.sh
```

It uses the same `buildozer-home` and `buildozer-platform` Docker volumes as
Penultimate and Apple Blossom Village, so nothing need be downloaded or
compiled again; build one project at a time. The debug key the APK is
signed with is kept in `~/.android-keys/org.badgerjh.deaddrop/`; back it
up, since without it the app (saved game and all) must be uninstalled
before the next build installs. The APK lands in `deaddrop-android/bin/`; install it
with `adb install -r deaddrop-android/bin/*.apk`. The app saves when you
switch away from it, and the phone's Back button closes menus and
conversations.

### Files

- `deaddrop`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.deaddrop.json`: the saved game
- `~/.cache/deaddrop/`: cached music
- `deaddrop-android/`: made by `--build-android` (not kept in git)

---

## Broken Moon

*A barbarian adventure in the ruins of the Atlantic seaboard.*

Ages ago the Moon broke. Its pieces still hang in the sky, and some of them
fell: sorcery came down with the moonstone, and the old cities of the coast
went to ruin and weeds. Malgorath the Gilded, the Sorcerer-King, rules from
the cracked dome of the Capitol in Washington, and when the Red Shard rises
full, at midnight at the end of the twenty-first day, he means to use its
light to make a slave of every living thing between the mountains and the
sea. His door is sealed by a Moon Ward that only three Moonstones open, and
his three warlords hold them. Win the stones, walk through the ward, and
end him.

Each turn is a minute in a city (a square of the wilds takes an hour). You
start in the Meeting Hall of the Free Hold of Philadelphia, the morning
after you walked in off the road with the chain still on your wrists.

### The wilds

Between the cities lie the wilds of the old coast, walked a square at a
time. Walk off the edge of a city to go out into them, and onto a city to
go in (you come in on the side you came from). Each city is one square,
and the old highways join them: they are the quickest way and the safest.
The mountains run down the west and the sea along the east, with the
Chesapeake reaching up past Baltimore and three rivers coming down to the
sea. Off the highways are scrub, old woods, hills, marsh, the fallen towns
of the old world, and craters where pieces of the Moon came down (their
light makes you moon-sick, unless you're a Robot). Monsters roam the
wilds, more of them at night and off the highways, and of the kinds that
live near the nearest city: dogs and raiders round Philadelphia, ape-men
towards New York, gearlings and ghouls towards Boston, crabs and crocs on
the bay, the Sorcerer-King's gilded guards near Washington, and ghosts by
the fallen moonstone. The wilds are drawn fresh for each game; the cities
and the highways stay where they are. M shows the wilds' map while you're
in them.

### The coast

Five ruined cities, each its own map and its own music, and each with its
old landmarks painted across several squares and then ruined: bitten off,
cracked, rubble at their feet and vines climbing them.

- **Philadelphia, the Free Hold:** the cracked Liberty Bell, hung again in a
  frame of salvaged beams; Independence Hall; City Hall, its bronze statue
  lying in the courtyard where it fell; and the Art Steps. The Elder, a
  smith, a trader, a healer, an inn and a lizard-keeper.
- **New York, the Drowned City:** the Spire (the Empire State, broken off a
  third of the way down, with the Ape-King on top), the Steel Needle with its
  spire snapped, the Drowned Lady standing in the harbor with her head at
  her feet, and the Broken Bridge. The Tinkers' Camp, and a slave pen.
- **Boston, the City of Bells:** the Old North steeple, the Granite Needle on
  its hill, the Gold Dome with the old train tunnels beneath it, and the Iron
  Ship aground in the harbor. The Bell-ringers' hall and a junk shop.
- **Baltimore, the Crab Coast:** the Star Fort on the point, the White
  Column, the Clock Tower, and the great Red Letters over the harbor, half of
  them dark. The fishers' camp, a bait shop, and a slave pen.
- **Washington, the Gilded City:** the Shattered Dome with the Moon Ward on
  its steps, the Broken Needle with its tip in the grass, the Seated Giant's
  temple and the White House. A rebels' cellar and the great slave pen.

A riding lizard crosses the wilds twice as fast, and walking off the edge
of a city on one also offers a ride down the highway to any city you've
already been to. Something may follow you in off the road. The lairs below
(or, in New York, up) are three levels each, and dark: light a torch.

### Heroes and rules

The rules are The Black Hack's, as Barbarians of the Ruined Earth uses
them; the names, places and story are the game's own. Six stats are rolled
2d6+5. Everything that might fail is a d20 rolled under a stat: Strength to
hit or block in melee, Dexterity to shoot or dodge, Constitution against
poison, Intelligence for spells and traps, Wisdom to search, Charisma to
haggle. Foes never roll to hit; you roll to get out of the way, and their
Hit Dice decide the damage. A foe two Hit Dice above your level gives you
Disadvantage. Armor soaks hits, a shield takes a big one and breaks. At zero
hit points you roll on the Out of Action table (a knock on the head, a
cracked skull, a lost limb, or worse), and a Destiny Point lets you roll
again. Food, torches and ammunition have usage dice that step down as you
use them. You go up a level for each Moonstone, and when the Hold hears
you've broken two slave pens.

Eight classes, each with its own hit die, damage, weapons, armor and
tricks: the **Barbarian** (big and stout), the **Beastman** (claws, sees in
the dark, a hide that thickens when hurt), the **Scavenger** (strikes from
the shadows, finds more), the **Robot** (plating, no need to eat, but
lightning hurts), the **Death Priest** (miracles: Heal, Heighten, Banish,
Deathsight), the **Sorcerer** (spells on an Intelligence test: Firebolt,
Sleep, Ward, Mend), the **Urchin** (small, sneaky and bossy) and the
**Raptor** (pounces, clever, coaxes life from dead power cells).

### Talking

Walk into people to talk; choose a word or type one. Everyone knows NAME,
JOB and NEWS; words in capitals are worth asking about. Traders, the smith
and the lizard-keeper TRADE (and can be haggled with), the healer HEALS,
and the innkeeper has beds.

### Keys

| Key | Does |
| --- | --- |
| Arrows / WASD | Move; walk into foes to fight, people to talk, doors to go in |
| Tap / click | Walk there; next to you, step or fight or talk |
| Space | Wait |
| Z | Rest an hour |
| E | Search |
| F | Fire, throw or shoot |
| C | Cast a spell or call a miracle |
| U | Use, eat, light a torch, wield or wear something |
| I | Your hero |
| J | Journal |
| M | Map |
| ? | Help |

Gamepad: the d-pad or stick moves, A waits or chooses, B backs out, X fires,
Y casts, LB uses something, RB opens the journal, View shows the map and
Start opens the menu.

### Kivy and Android

Like Dead Drop, `./brokenmoon --kivy` (or `BROKENMOON_UI=kivy`) plays in a
Kivy window, and `./brokenmoon --build-android` makes `brokenmoon-android/`
for Buildozer:

```bash
brokenmoon-android/build.sh
```

### Files

- `brokenmoon`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.brokenmoon.json`: the saved game
- `~/.cache/brokenmoon/`: cached music
- `brokenmoon-android/`: made by `--build-android` (not kept in git)

---

## Ashen Clover

*A pony adventure in the wasteland, two hundred years after the
megaspells.*

Two hundred years ago the ponies and the zebras ended their war with
megaspells, and the world burned. A grey cloud hides the sun, and the Pink
Cloud still sits on the old capital. Clover Vale is ruins and ash, and the
ponies who hid in Stable Two under its hill have only now opened the door.
In Coltchester, the Foundry City, the slaver Red Eye is making a Goddess
in his Cathedral: a mind of many minds. At midnight at the end of the
twenty-first day she wakes, and her Unity spell will take every mind in
the wasteland into hers. The Cathedral is sealed by an old Ministry seal
that only three Ministry passkeys open, and Red Eye's three lieutenants
hold them. Win the passkeys, walk through the seal, and end her.

Each turn is a minute in town (a square of the wasteland takes three
quarters of an hour). You start in Stable Two, under the ruins of Clover
Vale, where nopony has opened the door in two hundred years. A song has
been getting in over the radios and calling the Stable's ponies to the
door in their sleep, and the Overmare is sending you out to stop it.

The setting follows a fan novel of a wasteland of ponies; the ponies
themselves are Clover Vale's, drawn on the same body shapes. The names,
places and story are the game's own, with a few of the novel's
characters (Velvet Remedy, Calamity, Homage, Red Eye) met along the way.

### Stable Two

The Stable under the hill: the living quarters, the clinic, the cafeteria,
the Overmare's office, the armory, the stores, the reactor and
hydroponics, along a corridor that ends at the great cog of a door. Its
ponies wear the Stable's blue and yellow; the doctor heals you, Security
and the quartermaster will sell you a start, and the Overmare is glad to
see you back. The door opens into the ruins of Clover Vale.

### The wasteland

Between the towns lies the wasteland, walked a square at a time as in
Penultimate. Walk off the edge of a town to go out into it, and onto a
town to go in (you come in on the side you came from). Each town is one
square, and old roads join them. They are the quickest way and the
safest. Off the roads are ash flats, dead woods, hills, a river, the sea
along the south, glowing craters (radiation, unless you're in power
armor), and, inside a ring of mountains, the Pink Cloud round
Crownspire. Monsters roam it, more of them at night and off the roads, and
of the kinds that live near the nearest town: bloatsprites and raiders
round Clover Vale, hellhounds towards Maretropolis, ghouls and ghosts in
the pink, crabs and cragadiles on the coast, and Red Eye's slavers near
Coltchester. The wasteland is drawn fresh for each game; the towns and
roads stay where they are. M shows the wasteland's map while you're on it.

There is more out there than monsters:

- **Things to dig through.** About two dozen fallen-in shacks, crashed
  sky-wagons and overturned caravan carts lie scattered off the roads.
  Walk into one to dig through it for caps, potions, ammunition, gear and
  Rad-Purge. Each can be picked over once.
- **Two holes in the hills.** Stable Eighty-Eight, whose door was forced
  long ago, is full of ghouls and still-running robots, with the Ghoul
  Overmare at the bottom and leaking reactors on the way. The Gutter Mine
  is where Gutterclaw's raiders hole up and sell their captives to Red
  Eye. Both are two levels deep and nothing to do with the passkeys.
  Beating either boss opens a strongbox (caps, potions, and Rad-Purge or a
  rifle) and is worth a level.
- **Strangers on the road.** A caravan trader sells supplies, guns and
  Rad-Purge, and passes on rumors. A wounded pony needs a potion or a
  successful Intelligence roll to bind their wounds. Help them and they
  pay what they can and tell you where one of the two holes is, marking
  it on your map. A raider at a roadblock walks up and wants 10 caps. Pay,
  talk your way past (Charisma), or fight them and the gunner hiding in
  the dirt.
- **Radiation.** Walking through a glowing crater gives you rads: one if
  you pass a Constitution roll, 2 to 5 if you don't. Steel Rangers are
  safe in their armor. Each rad takes a point off the most HP you can heal
  to, until a dose of Rad-Purge (from traders and caravans) or a healer
  clears them.

Five towns, each its own map and its own music, each with its landmarks
painted across several squares and then ruined.

- **Clover Vale, New Clover:** Stable Two's cog door in the hillside (walk
  into it to go back down), the Lantern Hall with the Great Lantern cold
  in its cupola, the Star Tower's split dome, and Grandmare Thistlewick's
  statue on the green. The Mayor,
  a gunsmith, a general store, the Last Lantern saloon, Velvet Remedy's
  clinic and Calamity's sky-wagon.
- **Maretropolis, the Tower City:** the broken Stable-Tec Tower (Grimjaw
  and his hellhounds at the top), Tenpony Tower, the Harbor Mare and the
  Broken Bridge. Homage's Tower Market, and a slave pen.
- **Crownspire, under the Pink Cloud:** the Palace Spire, the Victory
  Obelisk, the Ministry of Arcane Science with the Hollow Magister in its
  vaults, and a Cloud Guard sky-ship fallen into the lake. The Steel
  Rangers' bunker and their quartermaster. Below, the pink pools in the
  low places: don't stand in it.
- **Hoofport, the Rust Coast:** Fort Shackle, where Sawtooth the Raider
  Queen keeps her passkey, the old lighthouse, the Clock Tower stopped at
  the minute the bombs fell, and the Sparkle-Cola sign. The fishers' camp,
  a bait shop, and a slave pen.
- **Coltchester, the Foundry City:** Red Eye's Cathedral with the seal on
  its steps, the Twin Stacks, the Old Exchange and the Overseer's Manor. A
  rebels' cellar and the great slave pen.

With Calamity's sky-wagon, walking off the edge of a town also offers a
flight to any town you've already been to. Something may follow you in.
The lairs below (or, in Maretropolis, up) are three levels each, and
dark: light your lantern.

### Wastelanders and rules

The rules are Broken Moon's: The Black Hack's, as Barbarians of the Ruined
Earth uses them. Six stats rolled 2d6+5; a d20 rolled under a stat for
everything that might fail; foes who never roll to hit; damage by Hit
Dice; armor (barding) that soaks it; usage dice for rations, lamp oil and
ammunition; the Out of Action table and Destiny Points. Wounds also close
on their own, 1 HP every two hours while you're fed and not poisoned.
Bosses are gentler than Broken Moon's: fewer hit points (3 per Hit Die, 4
for the Goddess), blows of at most 1d10, no Disadvantage for being
outclassed, and the Goddess takes full damage from weapons.
Caps are bottle caps. You go up a level for each passkey, and when New Clover hears you've
broken two slave pens.

Eight kinds of wastelander, each with its own hit die, damage, weapons,
armor and tricks: the **Brawler** (an earth pony who bucks first), the
**Griffon** (a Talon sellsword: talons, sees in the dark, Hard as Nails
when hurt), the **Stable Dweller** (a unicorn with a PipBuck, whose
targeting spell strikes from the shadows and whose scanner finds more),
the **Steel Ranger** (power armor that soaks, sees in the dark and feeds
you, but lightning shorts it), the **Zebra Shaman** (brews: Heal,
Heighten, Banish, Night-Eye), the **Unicorn Mage** (spells on an
Intelligence test: Arcane Bolt, Sleep, Shield, Mend), the **Scamp** (a
small, sneaky, bossy foal of the ruins) and the **Pegasus** (dives on the
unready, and coaxes one more charge from a dead spark cell). Ponies shoot
pistols and rifles from battle saddles.

### Talking

Walk into ponies to talk; choose a word or type one. Everypony knows NAME,
JOB and NEWS; words in capitals are worth asking about. Traders, the
gunsmith and Calamity TRADE (and can be haggled with), Velvet Remedy
HEALS, and the saloon has beds.

### Keys

| Key | Does |
| --- | --- |
| Arrows / WASD | Move; walk into foes to fight, ponies to talk, doors to go in |
| Tap / click | Walk there; next to you, step or fight or talk |
| Space | Wait |
| Z | Rest an hour |
| E | Search |
| F | Fire, throw or shoot |
| C | Cast a spell or brew a potion |
| U | Use, eat, light your lantern, wield or wear something |
| I | Your PipBuck: stats |
| J | Your PipBuck: quests |
| M | Map |
| ? | Help |

Gamepad: the d-pad or stick moves, A waits or chooses, B backs out, X fires,
Y casts, LB uses something, RB opens the PipBuck, View shows the map and
Start opens the menu.

### Kivy and Android

Like Broken Moon, `./ashenclover --kivy` (or `ASHENCLOVER_UI=kivy`) plays
in a Kivy window, and `./ashenclover --build-android` makes
`ashenclover-android/` for Buildozer:

```bash
ashenclover-android/build.sh
```

### Files

- `ashenclover`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.ashenclover.json`: the saved game
- `~/.cache/ashenclover/`: cached music and tiles
- `ashenclover-android/`: made by `--build-android` (not kept in git)

---

## Six Petals

*A management sim, a romance and a rescue, in a maid café staffed by
Daffodils.* A sequel, of sorts, to [Some Assembly
Required](#some-assembly-required): the same Bellwether, a year on.

Bellwether, Monday the 2nd of June, 2042. Hattie's old café on Main Street
went bust in the spring, and you've signed the lease anyway, with what's
left of your savings and a Daffodil Business Lease: six Daffodils,
designed by you. A maid café. Bellwether has never had one. The rent
($2,400) is due on Sunday at seven, and the Bellwether Gazette's food
critic is coming on Sunday afternoon. Across the street, the Monolith
Café, all glass and faceless Servitors, wants your lease.

Each turn is a minute, or half of one walking along Main Street. The café
opens at eleven and closes at seven, every day.

### Your six Daffodils

After you choose who you are (a barista, a bouncer, an accountant, a drama
teacher or a gamer, each good at something), the Design Studio asks six
times: name, maid or butler, hair, hairstyle, skin, eyes, kemonomimi ears
(cat, dog, fox, bunny, horse or cow), the colour of the uniform, a
**temper** (Sweet, Sassy, Shy or Bold), a **mind** (Bookish, Bubbly,
Practical or Dreamy), a **specialty** (Barista, Pastry Chef, Entertainer,
Dancer, Game Master, Bodyguard, Linguist or Marathon), and three free
points. Together these make six stats from 1 to 10: **Grace**, **Charm**,
**Wit**, **Cooking**, **Stamina** and **Fight**. Cancel the first dialog
and the factory designs them for you.

### Running the café

Customers come in and sit down: an office worker checking her watch, a
student with an exam tomorrow, a regular in a limited-edition T-shirt, a
tourist with a phrasebook, a little old lady who wants a proper scone, a
family with a loud child, a nurse off a night shift, a couple on a first
date, a weightlifter, a poet, an influencer, and now and then a loud man
who's already shouting. Walk into one (or press `S`) and choose who serves
them.

Each kind of customer cares about one stat, and likes (or can't stand)
certain tempers, minds, specialties and ears. How they look is the clue;
what they like, you find out. After each service the log says what
counted and what they liked, and the journal (`J`) keeps it. Old Hattie,
on her bench in the park, gives you two TIPS a day; the library has a book
that tells you what counts for everyone; Kenji, at the Neon Rabbit, knows
all about regulars.

A good match earns a tip, reputation and experience; a bad one costs
reputation, and the loud man may throw a punch. Reputation brings more
customers. Serving tires them: watch their energy, and send them on a
BREAK to their pods, or bring a power cell.

### Training, and friendship

The back room has six stations: the stove (Cooking), the long mirror
(Grace), the karaoke stage (Charm), the game table (Wit), the treadmill
(Stamina) and the sandbag (Fight). Walk into one and choose who trains
there for an hour. Stay close and you're coaching: faster, and faster
still at what you used to do for a living. Volt sells one upgrade chip
per Daffodil.

Talk to them. PRAISE once a day; find out what each LIKES and bring it
from the Glamour Box; ask about YOU and their STATS. After closing, ask
one on a DATE, take them somewhere (the library, the Neon Rabbit's
karaoke, Bistro Luna, or the riverside in the park) and ask to ENJOY it.
Each has a favourite place, and once you're friends, a WISH: grant it and
they'll never forget it. Be friends with all six; CONFESS to one, on a
good night, and they're your sweetheart (the others notice).

### The trouble

On Tuesday night, scrappers break into the café for your Daffodils' cores,
and you and your six fight them off in the dining room; their boss,
Gristle, has a key to the storm drain and a work order on Monolith
letterhead. A quiet man in grey comes in for lunch on Tuesday and Thursday;
serve him well and you'll find out who he works for. On Friday night,
the one who loves you most is taken. Down the storm drain are the drains,
the old service tunnels and, behind a steel door, Monolith's Refurbishing
Lab, where the Overseer guards the pod she's in. At ten on Sunday morning
she's wiped. Bring Victor Crane's ledger to Detective Reyes and the
Monolith Café closes.

**Fights:** walk into a troublemaker to attack (a d20 under Might). When
it attacks, you roll under Agility to get out of the way. Those who COME
with you fight beside you, with their Fight; badly hurt, they drop into
safe mode until the morning, or a power cell, or Volt. At 0 HP you wake up
in your own bed, three hours later.

On Sunday the critic comes at two: ask about the CRITIC around town (the
maître d', the librarian, Hattie) to find out what she likes. At seven the
rent's due (or pay Mr. Okafor early, at Bistro Luna), and the ending is
the Gazette's review, the books, what became of your six, and Main
Street.

### Keys

| Key | Action |
| --- | --- |
| Arrows / WASD | Move (walk into people to talk, customers to serve, stations to train, troublemakers to fight) |
| Space | Wait a turn |
| Z | Wait longer (a quarter of an hour, an hour, until someone needs serving, until opening or closing, bed) |
| S | Serve a customer |
| T | Your team |
| E | Search |
| U | Use something |
| I | You |
| J | Journal: customers' tastes, the critic, clues |
| P | To-do |
| M | Map |
| ? | Help |

Gamepad: the d-pad or stick moves, A waits or chooses, B backs out, X
serves, Y shows your team, LB uses something, RB opens the to-do list,
View shows the map and Start opens the menu.

### Kivy and Android

Like the others, `./sixpetals --kivy` (or `SIXPETALS_UI=kivy`) plays
in a Kivy window, and `./sixpetals --build-android` makes
`sixpetals-android/` for Buildozer:

```bash
sixpetals-android/build.sh
```

### Files

- `sixpetals`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.sixpetals.json`: the saved game
- `~/.cache/sixpetals/`: cached music and tiles
- `sixpetals-android/`: made by `--build-android` (not kept in git)

---

## Good Homes

*Four children, a pet shop, and a witch.* An original story.

Little Hollow, Monday the 20th of July, 1987: the first morning of the
summer holidays. Three children have gone missing in three weeks, Ben
Oduya, Tommy Dale and Lucy Fenn, and there are posters on every lamp
post. Three weeks ago a pet shop opened on the High Street:
Thistlewick's Pet Emporium, FREE TO A GOOD HOME, run by a smiling woman
who never takes her gloves off. Her pets are the cleverest anyone ever
saw. The puppy can count.

You and your three friends mean to find out why.

### The gang

Four dialogs, one a child: name, boy or girl, hair, skin, shirt, and
what sort of friend each is. Every one of the four is different:

| Nature | Good at | If the witch got hold of them |
| --- | --- | --- |
| Loyal | Pluck | a dog: sniffs out the others (E), barks Malkin away (F). Noisy |
| Curious | Wits | a cat: climbs counters and shelves, sees in the dark, opens latches, pounces (F) |
| Chatty | Wits | a parrot: flies, takes things from high places, and **speaks** (F), the only one of you a person would understand |
| Quiet | Quick | a mouse: through the bars of any cage, mouseholes and letterboxes, opens latches, hides (F) |

Stats are **Pluck**, **Quick** and **Wits**, about 6 to 15; tests are a
d20 under one of them. Cancel the first dialog for a random gang.

### Investigating

Each turn is a minute, half of one walking about the village. The
leader (you) walks; the others follow. Talk to people by walking into
them, and ask about the words in CAPITALS (or type your own): your mum,
Constable Dobbs, Mr. Bramble at the library, Mrs. Mallow at the sweet
shop, Dr. Ash the vet, Mrs. Pennywhistle and her new cat Biscuit, the
Hendersons, Major Pike, Mr. Coil and his python Monty, and Miss
Thistlewick herself. Old Tom, a ginger stray, lives in the alley behind
the High Street. The journal (J) keeps what you learn.

Sooner or later the four of you go through the pet shop's back door at
night, which isn't locked, or isn't even shut. If you don't, she comes
for you on Tuesday night anyway.

### Pets

She turns you into the animals above and puts you in her cages, with a
price tag on each. At the full moon, midnight on Sunday, you stay as you
are for ever.

By day the shop is open, and customers come in wanting a puppy, a
parrot, a cat, a rabbit, or a mouse for Mr. Coil's python. When one of
you is the sort they want, you choose how to behave: be adorable and be
sold, sit still and hope, or misbehave (and the witch notices). A pet
that's rolled in the coal dust looks poorly, and nobody buys it. A mouse
in Mr. Coil's sights can only burrow into the straw and hope.

By night (eight till seven) she's asleep upstairs, and Malkin, her cat,
prowls the shop. Tab swaps between the four of you; walk into a friend
to change places, or press T (Talk) beside one to chat, have them come
or stay, or give or take what they carry. At seven
in the morning her spell pulls every pet she still owns back to its
cage, and everything of hers back where it belongs. A pet she's sold is
free of it: it can slip out of its new home at night, if someone opens
its kennel or cage from outside, and wait under the bandstand in the
park by day.

To beat her you need the words of her spell, from the book in her study
(locked, and the key is on a hook too high for anyone but a bird), and
her wand, from her nightstand, upstairs, beside her bed, while she
sleeps. Then someone with a voice has to say the words, with the wand,
close to her. A dog on the stairs, or a fight, may wake her; each time
she catches you, she sleeps more lightly.

### The ends

- **Every one of you, home:** the spell undone, every child she changed
  a child again, wherever they were, and the witch a toad.
- **Good homes:** at the full moon, the ones of you who were sold live
  out their lives as pets: the Hendersons' dog, Major Pike's parrot,
  Mrs. Pennywhistle's second cat, a dog on a beach in Cornwall. The ones
  nobody bought go with the witch to the next town.
- **Monty's dinner:** a mouse Mr. Coil buys is fed to his python at six
  the next evening, unless someone gets it out of his kitchen first.
  Nothing brings that one back.

### Keys

| Key | Action |
| --- | --- |
| Arrows / WASD | Move (walk into people and animals to talk, or ask them to move PAST; into a friend to change places; into a latch, a hook or a door to try it) |
| Space | Wait a turn |
| Z | Wait for something to happen |
| Wait button | Wait a moment, till something happens, till dark or till morning |
| Tab / X | Swap to another of the gang |
| F | Your knack: Bark, Pounce, Speak or Hide |
| T | Talk to someone beside you; for a friend, also come, stay, give, take and squeeze past |
| U | Use something (put down or hand over what you carry) |
| E | Search (the dog sniffs) |
| I | The gang |
| J | Journal |
| M | Map |
| ? | Help |

Gamepad: the d-pad or stick moves, A waits or chooses, B backs out, X
uses your knack, Y shows the gang, LB uses something, RB swaps, View
shows the map and Start opens the menu.

### Kivy and Android

Like the others, `./goodhomes --kivy` (or `GOODHOMES_UI=kivy`) plays in a
Kivy window, and `./goodhomes --build-android` makes `goodhomes-android/`
for Buildozer:

```bash
goodhomes-android/build.sh
```

### Files

- `goodhomes`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.goodhomes.json`: the saved game
- `~/.cache/goodhomes/`: cached music and tiles
- `goodhomes-android/`: made by `--build-android` (not kept in git)

## Wishful Thinking

*A boy, a bottle, and a genie who takes everything literally.* An
original story, in the manner of a romantic-comedy anime.

Hoshimizu, Monday the 1st of July, 2024: six days before Tanabata, the
Star Festival, when the Weaver and the Cowherd cross the Milky Way to
meet for one night a year and everyone in town ties a wish to the
bamboo at the shrine. You're a second-year at Hoshimizu High, good at
exactly one nerdy thing, and you've been in love with Haruka Shiomi,
who sits by the window, since the first day of first year. She doesn't
know. Nobody knows.

On the way to school you find a bottle on the beach. In it is Pari, an
apprentice genie, twelve hundred years old and last let out in 1793.
She has to grant seven wishes by the seventh night of the seventh month,
or the Lamp Board seals her up for another thousand years. She is eager,
kind, and very, very literal.

### Every week is different

Each new game makes a new week: where Haruka's lost hairpin went (a
crow's nest, the park pond, or the box of a cat who wants tuna), and so
who knows about it. The town keeps a timetable: classes, clubs, shop
hours, who's where after school, Ryuji Kurosawa asking Haruka to the
festival on Thursday at the school gate, the festival itself on Sunday
evening, and the fireworks at nine.

### You

One dialog: name, hair, glasses, skin and club (Anime, Games, Science or
Stars), each good for something: the crane game, the maths test, a
conversation about Deneb. Stats are **Nerve**, **Smarts** and
**Style**; tests are a d20 under one of them. Nerve starts low. Talking
to Haruka at all takes Nerve; so does passing her a note in class, or
asking her to the festival.

### Wishes

F makes a wish: pick one from the list, or type it in your own words.
Pari grants what you *said*:

| You wish... | You get |
| --- | --- |
| to be popular | a pop idol, with screaming fans |
| for lots of money | a sack of gold dinars of the Caliph (sand at midnight) |
| to be taller | three metres tall, and no door fits you |
| to be smart | smartly dressed, in a white suit and top hat |
| Haruka would notice me | you glow in the dark |
| to be brave | a lion's heart, ears and tail |
| to understand girls | you understand the town's cats (all girls) |
| to fly | a flying carpet: fast, and over water |
| ...and others | rain (a cloud of your own), the perfect lunch (a roast camel), a date for the festival (a box of dates), a rival who'd get lost (in the woods) |

Every wish wears off at midnight. After each, Pari asks if that's what
you meant: laughing it off pleases her, and shouting doesn't. Some
misfires help: Haruka shares her umbrella with a boy under his own rain
cloud, and three metres tall you can reach the crow's nest. No wish makes
anyone love anyone; Pari won't even try.

### Hearts

Haruka's heart and Pari's go from 0 to 100, shown in the side panel.
Haruka warms to someone who talks to her, studies with her in the
library, comes to class, finds her grandmother's hairpin, asks her out
after school (the café, the arcade, the beach, the lookout at dusk),
remembers what she likes, and asks her to the festival before Ryuji
does. Pari warms to a master who's kind about her mistakes, shows her
the modern world (automatic doors, ramune, karaoke), and asks what *she*
wishes for. Ask her that when she trusts you, and you learn the oldest
rule in the field guide: a master can spend a wish to set his genie
free. Nobody ever has.

### The end

Under the fireworks on Sunday night, whoever's beside you, you can say
how you feel, or say nothing. At midnight the Board grades Pari: free
(you wished it), passed (seven wishes, and sent to a new master far
away), or sealed for a thousand years. The ending is put together from
who you told, what she said, and what became of Pari, Ryuji and Dai.
The happy ones: Haruka says yes; or Pari, wished free, chooses you; or
she passes, loving you, and leaves a tanzaku on the bamboo every year.

### Keys

| Key | Action |
| --- | --- |
| Arrows / WASD | Move (walk into people to talk, or ask them to move PAST; into things to use them) |
| Space | Wait a moment |
| Z | Wait for something to happen |
| Wait button | Wait a moment, till something happens, an hour, or till morning |
| F | Make a wish |
| T | Talk to someone beside you (Pari, say) |
| R | Rub the bottle: Pari in, or out |
| U | Use or give something |
| E | Search |
| I | You: stats, hearts, wishes, things |
| J | Your diary: to do, what you know, this week |
| M | Map |
| ? | Help |

Gamepad: the d-pad or stick moves, A waits or chooses, B backs out, X
makes a wish, Y shows you, LB uses something, RB rubs the bottle, View
shows the map and Start opens the menu.

### Kivy and Android

Like the others, `./wishful --kivy` (or `WISHFUL_UI=kivy`) plays in a
Kivy window, and `./wishful --build-android` makes `wishful-android/`
for Buildozer:

```bash
wishful-android/build.sh
```

### Files

- `wishful`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.wishful.json`: the saved game
- `~/.cache/wishful/`: cached music and tiles
- `wishful-android/`: made by `--build-android` (not kept in git)

## Hand-Me-Downs

*A nerd, a gacha machine, and a big sister who always wanted a little
one.* An original story, in the manner of a romantic-comedy anime.

Sakuragaoka, Monday the 6th of April, 2026: the first day of the
university term, and the cherry trees are in bloom. You're a first-year,
very good at exactly one nerdy thing. Walking home at two in the
morning, in the rain, you put a hundred yen into a pink capsule machine
that has never been in that alley before, and eat the sweet inside.

You wake up a girl. Your big sister Mika, who shares her flat with you
and who has always, always wanted a little sister, takes it very well:
by breakfast she's emptied half her wardrobe into your dresser.

### Every morning: the dresser

Walk into the dresser in your room and you stand in front of the mirror
in your pyjamas. Pick, slot by slot, and the doll beside the list puts
each thing on as you choose it:

- **Knickers**: plain, bows, stripes, boyshorts, period knickers, lace,
  red velvet, pink with a Mochi-Neko kitten, leopard print, white lace,
  and **seamless** nude ones (Petal Boutique). Anything else shows its
  outline through white or black slacks, the leather mini or a slinky
  dress: Style -1
- **Bra** (optional): sports, plain, pink, black, a bralette; a red
  satin **corset** (Petal Boutique, with the velvet knickers to match),
  which only goes under something that covers it, so no crop tops,
  bandeaus, tank or off-shoulder tops; the pink Mochi-Neko kitten
  bra (Twinkle, with the knickers); a leopard-print bra and a white
  lace bra (Petal Boutique, each with knickers to match); a
  blue-and-white striped bra to go with the striped knickers (Second
  Chance, ¥1,400); and a nude
  **strapless** bra (Second Chance). Under a bandeau or an
  off-shoulder top, any bra with straps shows them, on the doll too:
  Style -1
- **Camisole** (once you've got one): white cotton (Second Chance) or
  champagne silk (Petal Boutique), under your top. It shows at the
  midriff under a crop top, and it means a light top in the rain goes
  clingy but never see-through
- **Legs** (once you've got some): tights, opaque black or white (the
  pharmacy), sheer black (Petal Boutique) or fishnets (Second Chance).
  They count for Style under a skirt or a short dress, not under
  trousers or a long skirt. On a windy day they help hold a skirt down,
  and if a gust wins anyway, opaque tights mean the street sees
  nothing much (no Nerve lost). Twinkle has black-and-grey striped
  tights and the pharmacy white over-the-knee socks; Second Chance has
  leg warmers, red ones over white socks and purple ones over stripes.
  (Socks are no help against the wind)
- **Top**: your old FRAG MASTER tee and hoodie; cuter tees at Second
  Chance (a pink bunny, a strawberry, a sleepy cat on the pocket, a mint
  baby tee with blossoms on the sleeves); a blouse, and at Petal Boutique
  a dusty-rose one with a keyhole neckline (a little cleavage, tastefully;
  it wants a bra); crop tops (pink, white ribbed, sailor stripes, a
  cropped hoodie, a cropped tee with a heart), bandeaus (black, pink
  with a bow, floral), a cardigan, an off-shoulder top, a yellow plaid
  blazer... or
  a **dress** (sundress, shirt dress, floral, little black dress,
  Lolita, and, if you earn it, a maid's uniform; a **yukata**: Mika's
  old navy one comes the day before Sakura Night, and Petal Boutique has
  a pink one with goldfish), which does the bottom too; or **cosplay** from Second Chance: Princess Seren's Moonveil
  gown and the healer's robes from *Starfall Online*, Kenji's game, and
  the dress from *Pastel Comet*, the magical-girl show Yui pretends she
  doesn't watch
- **Bottom**: jeans, a pleated skirt, shorts, white trousers, track
  pants, a mini, a long skirt, leather, microskirts (black, denim, a
  white tennis one), a red skater skirt with a white heart and a pink
  skirt with a big bow at the waist (both Second Chance), and the yellow
  plaid mini that goes with the blazer: together
  they're a matching set, worth a point of Style more. The **heart set**
  (the cropped heart tee, the heart skater skirt and Twinkle's red heart
  earrings) is worth two more, and everyone has something to say the
  first time they see you in it. So is the **bow set**, worth three:
  the pink bandeau with a little bow, the bow skirt, Twinkle's pink
  satin hair bow, and a matching bow tied round your neck (it counts as
  your necklace)
- **Sets for the other styles**, each worth three Style, a line from
  everyone the first time they see it, and an accomplishment. The first
  time, the person it's made for gives five hearts instead of two:
  - **elegant, the pearl set** (Ren's favourite): the little black dress,
    a strand of pearls (new, ¥6,800 at Petal Boutique), pearl earrings
    and black court shoes. Accomplishment: **Opera Night**
  - **bold, the red set** (Aya's): a red satin slip dress (new, ¥8,800
    at Petal Boutique), red stilettos, ruby-red drop earrings (new,
    ¥3,200 at Twinkle) and Aya's bold red lip. **Red Alert**
  - **sporty, the team set** (Natsuki's): the red track tank, track
    pants, proper running shoes and a terry sweatband (both new, at
    Second Chance). **Personal Best**
  - **cool, double denim** (Kenji's): the denim jacket, the denim
    microskirt, black canvas high-tops (new, Second Chance) and black
    studs. **Double Denim**

  The heart set is Yui's favourite and the bow set Mika's.
- **More clothes, from The Fitting Room**, the dress-up doll that grew
  out of this game: a plain white tee, a camisole top, a smiling poop
  emoji and an ironed white blouse; a houndstooth crop top and mini
  (together, a point more); jackets with something on under them
  (leather, varsity, a bolero, a big open beach shirt) and two coats,
  done up, which the wind can't get under and nothing shows through;
  sandals, flip-flops, wedges and satin shoes; sun hats and a bucket
  hat; beads, bangles, a wristband and white gloves; a knitted shirt
  with gingham and hearts, and a tiered white skirt (Petal Boutique); an
  orange ribbed crop top with a berry pleated mini and orange socks
  (together, +2); an off-shoulder striped top with a flowered microskirt
  (+1); and pearls with a little pink bow
- **Seven more sets**, with a line from everyone, a favourite and an
  accomplishment each, like the others:
  - **the wedding set** (Yui's): an ivory satin wedding dress (Second
    Chance, ¥14,800, worn once, or nearly), a tulle veil and satin
    shoes. Style +3. **Here Comes the Bride**
  - **the Holstein set** (Natsuki's): a cow-print bandeau and microskirt,
    and ears with little horns. +2. **Till the Cows Come Home**
  - **the bunny set** (Ren's): a black satin bunny suit with a tail,
    ears, and a collar and cuffs. It wants a strapless bra and seamless
    knickers. +3. **Down the Rabbit Hole**
  - **the stewardess set** (Mika's): a 1960s jacket, pencil skirt,
    pillbox hat and flight bag, all sky blue. +3. **Cabin Crew**
  - **the San Romero Knights set** (Kenji's): Juliet Starling's cheer
    top and skirt from *Lollipop Chainsaw*, red leg warmers and a pink
    scrunchie. +3. **Zombie Hunter**
  - **the Rosalind set** (Aya's): her sister's lacy tee, tiered skirt,
    purple leg warmers and rose bow. +3. **Little Sister**
  - **the Snow White set** (Ren's): a blue bodice laced in red and a
    yellow satin skirt (both Second Chance), and the big red ribbon Mika
    gives you. It wants a strapless bra. +3. **Fairest of Them All**
- **The Alice dress** (Second Chance, ¥8,400): pink and blue, with a
  frilled apron, and a paw on the bow. Yui's read the book every spring
  since she was seven. **Curiouser and Curiouser**

  Nobody lets a wedding dress, a cow, a bunny, Alice or Snow White pass. Everyone in town,
  from Professor Kuroda to the old lady with the dog, has something to
  say the first time they talk to you in each; so does Dr. Ishida's
  lecture, so does Mum, if that's what you wear to dinner, and once a
  day so does somebody in the street
- **Shoes**: your old sneakers (too big), canvas sneakers, running
  shoes, black high-tops, Mary Janes
  with socks; heels (court shoes, red stilettos, gold strappy sandals,
  pink platforms); and boots (fluffy white, pink ankle boots with bows,
  brown knee-highs)
- Later, once you've bought or been given some: **hair** things
  (Mika's red ribbon comes in the first week; Twinkle has Seren's star
  tiara, cat ears and a pink satin bow), **jewellery** (a necklace, a
  choker, a bow round your neck or a bracelet), **earrings** worn alongside it (all clip-ons: pearls,
  cherry-blossom studs, gold hoops, dangly stars and little red hearts
  at Twinkle, crystal
  drops at Petal Boutique, silly cherries and black studs at Second
  Chance), **make-up** (Aya's lessons, below), **perfume** (Citrus Splash at the pharmacy, Sakura Petal at
  Twinkle, Vanilla Noir and, at ¥9,800, Hanagasumi at Petal Boutique: the
  dearer, the more Style) and a **bag** (Mika's old I ♥ NY tote; Twinkle and Second
  Chance sell more), each a new slot at the dresser

Up and down choose a slot, left and right change it, Done gets you
dressed (or tap: left half back, right half on). **Save this look**
keeps what you've put together in one of four places; after that the
dresser opens on **Saved looks**, where left and right put a whole look
on at once (whatever of it you still have), so a morning can be Right,
Down, Return. Each piece has a style:
cute, cool, elegant, sporty, casual, bold, boyish or cosplay. Each
piece adds its own stars to your Style, and then it's about the **look**:
the style most of your pieces share. Every two pieces in it are worth a
point, and every piece that doesn't share it costs one, so a committed
look (all elegant, all cute) beats a pile of the priciest things in each
slot. The dresser tells you your look, how many pieces are in it and how
many don't go; the try-on tells you whether the new thing does. Your old hoodie and jeans are boyish, and
Kenji notices them. He loves cosplay above everything, and the princess
most of all.

At the start you choose your new figure: **flat** or **busty**. Flat, a
bra is up to you. Busty, going without costs Nerve all day (more in a
thin top), and people say so: Aya approves, Mika despairs, Yui offers
her cardigan, Kenji studies the ceiling. A few people also remark on a
busty figure the first time you meet, with practical advice, mostly
about bras.

What's underneath matters too, though nobody sees it. Lace knickers are
worth a point of Nerve, and so is a matching set (white and white, pink
and pink, black lace, lavender, the grey sports set, the red corset
and velvet, the Mochi-Neko kittens, leopard print, white lace, or blue
and white stripes).
Leopard is Aya's favourite at night, white lace Yui's and Ren's. The corset holds you up
and in all day; lunch is a negotiation. Boyshorts are
comfy: needing the loo bothers you less. Period knickers stop a leak.
The sports bra helps on a run with Natsuki; busty without one, a run's
a disaster. The lavender bralette is pretty but no support: busty,
you'll feel it, but nobody else will notice. Wear the same top two days running and somebody says so.

On a **windy** day, a short skirt outdoors is a gamble: every so often a
gust has a go at it (a Nerve roll; microskirts are worst, then skater
and mini skirts and short dresses; long skirts, trousers and the yukata
are safe). The skirts lesson helps, and so does a bag to hold it down.
Lose, and the whole street sees your knickers (the kitten ones, the
black lace and the period knickers each get their own line), anyone
with you has something to say, and it's Nerve -1 for a couple of hours.
Hold it down and you earn **Gone With the Wind**.

On a **rainy** day, take an umbrella (¥600 at SunnyMart; you only need
one), or a few steps outdoors leave you **soaked**: Style -2 until you
dry off, an hour or so out of the rain. Light tops (the white blouse,
the striped top, white and pale tees, the white crop top, emerald silk,
the sundress and the runway dress) go see-through: Nerve -2, or -3
without a bra. If someone who likes you (25 hearts, or a kiss) is
nearby when you're soaked, they lend you something warm: Kenji's
hoodie, Yui's cardigan, Ren's jacket, Natsuki's track jacket or Aya's
denim one, each with a scene and four hearts. It covers you up. Give it
back the next day you talk to them, for two hearts more and a line of
their own.

A fitting room at Petal Boutique or Second Chance works like the dresser.
The You page shows you as the mirror does, in whatever you've got on,
beside your stats, hearts and what you're carrying.

### Being a girl

The test of most things is a d20 under **Nerve**, **Smarts** or
**Style**. Nerve starts low and Style lower; both grow as you learn.
Each lesson is a first time, and each is worth a point:

- your first hooked bra (Mika helps, if she's home)
- the ladies' (after the gents', probably: everybody hears about it)
- sitting in a skirt (Aya or Natsuki will tell you)
- walking in heels (Mika helps, if she's home)
- your hair (ask Mika) and make-up (ask Aya). Make-up is a dresser
  slot, and it shows on your face. Aya's first lesson is **natural**
  (blush and a little tint: cute, casual, one star). Ask again once she
  likes you more: **a bold red lip** at 25 hearts (bold, elegant, two
  stars), then **full glam** at 40 (winged liner, shimmer and gloss:
  bold, cool, elegant, two stars), one look a day. People notice. Ren
  looks at a red lip and doesn't mind, Kenji forgets his sentence, Yui
  wants to look at glam for a minute, and Aya calls you her baby.
- your first period, some day in the second week: pads, tampons,
  cramps, painkillers, the hot-water bottle, and Nurse Fujita's bed
- pockets, or the lack of them: only your old jeans, track pants,
  hoodies and jackets have real ones. Go out in anything else without a
  bag and you're juggling phone, keys and purse (Style -1), and now and
  then you put one down in a shop and leave it there. You find out when
  you need it: no purse, no buying; no keys, no getting in unless Mika's
  home; no phone, no phoning. Go back for it. Mika gives you her old tote
  (at the door, if she sees you, or ask her about POCKETS), and the bag
  goes everywhere after that
- the yukata: left over right. Wrap it the other way and the first
  person you meet tells you, in horror, that that's for the dead (and
  you can see it on the doll, if you know). At Sakura Night a yukata
  wins extra hearts
- getting home: after you've talked to Yui about the stalker, she walks
  home with you after the shifts you work together, a different walk
  each time. The first time she teaches you how: together, bright
  streets, keys ready, text when you're in. While she's with you, the
  man in the beige coat doesn't follow

**Style** is your clothes plus what you've learned (minus a stain,
yesterday's top, or juggling with no bag), and it counts:

- a **first impression**: the first time you talk to Kenji, Yui, Ren,
  Natsuki or Aya, a Style roll for three hearts and a line of their own
- **outings**: a Style roll for two hearts more, and somebody stares
- **dressing for someone**: each of them wants a look for one outing.
  Natsuki wants you sporty for laps of the park, Kenji wants cosplay at
  the arcade, Yui cute at Café Momo, Ren elegant at the river, and Mika
  sister outfits (cute) in the park. Aya just wants to be impressed,
  wherever you go: outfit Style +12. Three pieces of the look (for Kenji,
  a costume and something for your hair) is four hearts and a line of
  their own. The wrong look for it (heels and silk for a run) costs two.
  Anything else gets a hint. After the first time, your diary knows what
  they want, and the "Where?" menu stars it.
- **Sakura Night**: a Style roll under the first lantern, three hearts
- **nights together** go well a little more often in Style
- at Style 12 or more, Petal Boutique, Second Chance and Twinkle take
  10% off, because you wear their things well (Mika's 20% beats it)
- maid café tips (¥100 an hour for each point over 5), and the audition,
  where Style 10 gets you in even if Chouchou doesn't love the outfit

You need the loo every few hours (the right one). Put it off and it
costs you Smarts, then Nerve; put it off for hours and you have an
accident, wet until you change, unless a friend nearby covers for you.
During your period you change at a toilet every few hours. Kusuri-ya and
SunnyMart sell what you need. In white, a leak is a stain, and again a
friend nearby covers for you.

### Work and money

Ask a manager for a **JOB**, then for **WORK**, five till nine:

| Where | Getting the job | Pay |
| --- | --- | --- |
| SunnyMart | Mr. Tanaka hires anyone who can smile | ¥1,100 an hour |
| Hinode Diner | say Mrs. Hino's order back to her (Smarts) | ¥1,200, and dinner |
| Ribbon Maid Café | come dressed cute, then *moe moe kyun* (Nerve) | ¥1,300, plus tips for Style |

Each has a coworker on some nights. One of them is a secret. You spend
the money at Petal Boutique (where Mika works; her discount, when she's
in), Second Chance, Twinkle (hair things, jewellery, perfume, gold
sandals), the
pharmacy, the café and the arcade.

**Try before you buy.** Pick clothes off a shop's list and you see them
on your doll first, in what you've got on (underwear peeks, a skirt
gets a top if you came in a dress). The page shows the price, the
styles, your outfit's Style now and with it, which set it belongs to and
how much of that set you'd have, whether it wants a bra, and whether
the corset would show. Left and right go through the rest of the shop,
Return (or the Buy button) buys it, and Escape (or the Back to the
shop button, top right) goes back to the list.

Work at the maid café and, on your first shift or your second, a regular
starts sitting at table four: a man in a beige coat who asks your real
name and when you finish. A shift or two after that (your second or
third) he leaves a note, and when you walk out he is waiting on the
street and follows you, three steps behind. You can lose him in the
streets or go home: Mika, if she's in, deals with him, and if she isn't
he'll be back. Or you can walk into him and face him. Tell him to stop,
loud, with Nerve (easier each time you try, and you learn **saying no**).
Shout for anyone close enough to hear: friends each have their own way
of stepping in. Or phone Mika, Kenji or the police box. Ask Yui, Chouchou,
Mika, Kenji or Natsuki about the **STALKER**, before or after. Yui has
advice beforehand. Afterwards she tells you how common this is for
maids, and asks you to walk home with her.

### Hearts

Kenji (your best friend, who doesn't know), Yui (whom you've liked for a
year), Ren (captain of tennis) and Natsuki (track team, sits behind
you) can each become friends or more; so can Mika and Aya, as friends.
Each likes a different style, and says so when they see you. They warm
to talking (words in CAPITALS are worth asking about), gifts, notes in
lectures, **HANG OUT** (the café, the arcade, the cherry trees, the
river at dusk), and **THE TRUTH**, once they're close enough to hear it.

Over 70 hearts, Kenji, Yui, Ren, Natsuki or Aya (never Mika) can be
asked for a **KISS**: once a day each, as many people a day as you like,
three hearts every time. The first kiss with each is their own.

Once you've kissed someone and their hearts are 95 or more, after six in the
evening (and not on Sakura Night) you can **SPEND THE NIGHT**. The first
time you have no idea what you're doing, and fumble, and laugh, and
figure it out together; later it goes well (you're getting good at this
bed stuff) or doesn't quite work (they hold you a long time after, which
is sweet). It fades out before anything happens on screen. Either way you
sneak home before dawn and wake in your own bed. The first time with a
boy, and the first time with a girl, Mika is waiting at breakfast.
After a boy, she asks if he used protection. If not, she shouts: you can
get pregnant now, and SunnyMart and Kusuri-ya sell condoms. After a girl,
she's supportive and completely out of her depth. Condoms come three to a
pack. Mr. Tanaka sells them without a word, and Natsuki, if she's on
shift, won't meet your eye. Mrs. Sato says girls didn't buy these in her
day, but better safe than sorry. If you have any, a night with a
boy uses it.

At night, what's underneath finally matters. Black lace (bra or
knickers) is worth two hearts; the pink bra, the bralette, the bow and
the stripes one each; a matching set two more. Plain white is fine.
Boyshorts get a raised eyebrow, a sports bra gets you stuck halfway
over your head (-1 each), and period knickers are -2. A boy may fight
your bra hooks for a minute; no bra is one less thing to go wrong. The
total, from -3 to +4, is added to the night's hearts, and it makes a
good night more likely than one that doesn't quite work. The corset and
velvet (two each) and the kittens (one each) count too, and a whole set
means more to some people than others, on top of that: Ren and Aya
adore the red corset (+2), Kenji and Natsuki like it (+1), but it's a
bit much for Yui (-1); Yui adores the kittens (+3: she has the pencil
case), Kenji knows exactly which limited edition they are (+2),
Natsuki laughs till she has to lie down (+1), Ren had expected something
else (0), and Aya wants a word about your lingerie drawer (-1).

Kiss two people and, sooner or later, each finds out about the other.
The next time you talk to one of them, they ask you straight out. You
can choose them (the other is over, and hears about it), choose the
other (this one is over, and you have to watch them take it), say you
like them both and don't know yet (honest, and it costs a little), or
say the other didn't mean anything (it works, until the other hears
what you said). Only people you've kissed get jealous: a friend, however
close, is just a friend.

### The last week

The last week before Sakura Night has something on most days:

- **Mum** (Wednesday, seven till nine, at the flat). Mika warns you on
  Monday: Mum's coming to dinner, and she doesn't know. You're Mika's
  friend from work. Three questions over dinner: how you know Mika,
  your old favourite on your plate, and how you hold your chopsticks.
  Each careless answer (and your old hoodie) makes her look at you
  harder, and some take a Nerve roll. At the end you can tell her the
  truth, or keep the secret; if she's half guessed, Mika covers for
  you, and Mum leaves knowing something. What she knows changes the
  ending. Miss the dinner and Mika is cross, and Mum leaves you a
  plate.
- **Mika's fashion show** (Thursday at six, Petal Boutique). Mika asks
  on Tuesday. Say yes and you walk the runway: Style for the walk (much
  easier if you've learned heels), Nerve for the turn, and a finale
  (a twirl, a wink, or a kiss blown to Mika). The better it goes, the
  more Mika and your friends in the audience love it, and the more
  you're paid; you keep the dress, and two good passes teach you **the
  runway**. Say yes and don't turn up, and Mika walks it herself.
- **The Starfall cosplay contest** (Saturday, two till four, Galaxy
  Arcade). Kenji asks you, from Monday, to be his Princess Seren.
  Your costume counts (Seren's gown best, with the tiara better still;
  the healer's robes, or Pastel Comet at a pinch; a costume from
  something else entirely counts a little), then Style for the
  pose and Nerve for Seren's line (easier for anime and games fans:
  though if you know it too well, Kenji wonders). First prize is
  ¥10,000. Or turn up without him and enter on your own. Agree and
  miss it, and Kenji comes fourth out of four.

### The cure, and the end

Professor Kuroda can analyse the capsule, if he believes you. What he
finds sends you to someone old who knows the legend of the tanuki, and
then, on a rainy night after nine, to the alley where the machine is
back. RETURN costs ¥10,000, and only works at midnight on the 26th,
under the full moon.

Kuroda wants to know what you found. Go back and tell him about the
TANUKI and he gives you ¥5,000 towards the machine "for the data", and
tells you when it'll next rain. Show him the blue capsule and he won't
analyse it: chemistry can tell you what's in a thing, he says, not what
to do with it (Nerve +1). He keeps everything you told him, in the
ending, in a folder marked TANUKI.

The 26th is Sakura Night: ask someone, or be asked, and meet at the park
gate. At nine the lanterns go on the river, and you can say how you feel,
or say nothing. At midnight, with the blue capsule in your hand, you
choose: back to being the boy you were, or staying the girl you are. The
ending is put together from that choice, who said yes, and what became
of everyone.

Everyone in the game is an adult: university students and grown-ups.

### Your phone

Texts arrive between scenes, a few a day, from whoever you've met and
gets on with you: Kenji's game news and crane-game plans, Yui's books
(and the library cat, Professor), Ren's cooking and tennis, Natsuki's
running records and onigiri feuds, Aya's fashion verdicts, and Mika's
pudding updates. Out after ten at night, Mika texts to ask where you
ARE. On a rainy day with no umbrella, someone tells you to get one.
Each line comes once, in the log as it arrives and on the phone
(**P**, the **Phone** button, or Phone in the menu) afterwards, newest
first. The button counts the texts you haven't read ("Phone 3"), and
says "Phone !" when there's an invitation waiting for an answer.

Someone with 20 hearts or more may **invite** you instead: their
favourite outing, an hour or two from now. Answer on the phone. Say yes
and it goes in your diary; be there in time (from half an hour before to
an hour after) and they're waiting: two hearts for turning up, then the
outing as if you'd asked them. Say yes and don't come, and you get a
sad text and lose four hearts. Saying no costs nothing; not answering
gets you a "guess you're busy!" and costs nothing either.

Waiting never sleeps through the phone: a text stops it, so you see
every invitation while there's time to answer, and half an hour before
a date you've said yes to, you get a reminder and the wait stops. No one
invites you in the middle of a shift, a lecture or an outing.

Once you've kissed someone and they're at 95 hearts, they may text of an
evening to ask for **the night**: meet them at nine or later (Kenji at
the arcade, Ren and Aya at the river, Yui and Natsuki in the park; in the
rain, all of them at the arcade), and go home with them from there, or
say not tonight. It's the surest way to find Aya after dark. They ask
from six till nine, every other night at most, and never on an evening
you've promised to Mum. Turning up is two hearts and standing them up
loses four, as with any invitation.

### Accomplishments

Fifty-one of them, each a title and what you did to earn it: **Wrong Door**
(walk into the men's room out of habit), **Unhooked**, **Shark Week**,
**Moe Moe Kyun**, **Not Today** (get the creepy regular banned),
**Peer Reviewed**, **Hello, Mum**, **Seren Supreme**, **Heart Eyes**,
**Gift-Wrapped** (the whole bow set), **Opera Night**, **Red Alert**,
**Personal Best**, **Double Denim**, **Here Comes the Bride** and **Till
the Cows Come Home** (some of the other sets), **Dressed to Kill** (dress the
way three different people want, on a date with each), **Drowned
Rat**, **Borrowed Warmth** (wear somebody's jacket home in the rain,
and give it back),
**Spin the Bottle**, **Heartbreaker**, **Laced**, **Purrfect**,
**Wild Side** and **Something White** (a night in the leopard or white
lace set), **Leg Day** (opaque tights beat the wind), **Layered** (a
camisole beats the rain),
**Omnisexual** (spend the night with every one of your classmates), and
the two endings, **Back to Normal** and **Hand-Me-Downs**, among others.
Each one gets a fanfare and a line in the log the moment you earn it.
They're kept from one month (one game) to the next, so a new game is a
chance at the ones you missed. Menu → Accomplishments shows the lot,
earned or not, with this month's marked, and the last page of the
ending counts them up.

### Keys

| Key | Action |
| --- | --- |
| Arrows / WASD | Move (walk into people to talk, or ask them to move PAST; into things to use them: the dresser, your desk, a toilet) |
| Space | Wait a moment |
| Z | Wait for something to happen |
| Wait button | Wait a moment, till something happens, an hour, or till morning |
| T | Talk to someone beside you |
| U | Use or give something |
| E | Search |
| I | You: stats, outfit, hearts, things |
| J | Your diary: to do, what you know, what you've learned |
| M | Map |
| ? | Help |

At the dresser: up and down pick a slot, left and right change it,
Return on Done dresses you, and Escape (or the Close button, top
right) closes the drawer. On Saved
looks, left and right put on a whole look; Return on Save this look
keeps the one you've got.

A page of story ignores keys and taps for its first half-second, so a
key pressed for what came before can't close it before you've read it.

Gamepad: the d-pad or stick moves (and works the dresser), A waits or
chooses, B backs out, X talks, Y shows you, LB uses something, RB opens
the diary, View shows the map and Start opens the menu.

### Kivy and Android

Like the others, `./handmedowns --kivy` (or `HANDMEDOWNS_UI=kivy`) plays
in a Kivy window, and `./handmedowns --build-android` makes
`handmedowns-android/` for Buildozer:

```bash
handmedowns-android/build.sh
```

### Files

- `handmedowns`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.handmedowns.json`: the saved game
- `~/.cache/handmedowns/`: cached music and tiles
- `handmedowns-android/`: made by `--build-android` (not kept in git)

## Ghost Gambit

*A child, a small board, and a chess master who's been dead since 1798.*
An original story, somewhat in the spirit of manga about board games.

Sosnovka, in the Republic of Lesovia, a Slavic country that isn't on your
map. You're eleven. Your grandmother sends you up to the attic for her
photograph album, and in the old trunk there's a chessboard, five squares
by five, with a gentleman in a powdered wig sitting up out of it.
Dobromir Sokol was chess master to the Prince, and he died the week
before his great match. Only you can see him, and he means to make a
champion of you. You have three weeks.

You choose a boy or a girl, a name, hair, style, eyes, skin, jacket and
favourite piece.

### The chess

Every game is played out on the board, by the rules of Gardner's
minichess: a rook, knight, bishop, queen, king and five pawns a side.
Pawns move one square, never two, and promote to queens; there's no
castling and no en passant. Stalemate, bare kings, a position three
times, or twenty moves each without a capture or a pawn move are draws.

Click a piece and then a square, or use the arrow keys and Return. The
opponents are a small alpha-beta search, held back to suit each one's
rating: an 860 sees a move ahead and blunders, Kazimir Orlov (1720) does
neither.

- **H**: Dobromir whispers a move. As often as you like in a friendly
  game; in a tournament, none to three a game, as your friendship grows
- **U**: take a move back; in a tournament, one for each friend cheering
- **G**: let Dobromir play for you. He's very good. But whose game is it?
- **D** offers a draw, **R** resigns, **Escape** has it all as a menu

The rivals differ in manner as well as strength, and your notebook says
how, once you've played them. Milena charges and checks, Boba grabs and
pushes pawns, Yara knows her openings and swaps pieces off, Nadia brings
her queen out early, Teo leaves bait, and Ded Matvej always plays the
same opening. Kazimir just plays the best move, unless you check him
early: that rattles him.

### Going over a game

When a game's over, **L** (or the button) goes over it with Dobromir. He
looks at every move you made yourself, picks the one or two that cost you
most, and sets up the board there for you to find something better. Then
he shows why it's better, and **P** plays the game on from that point, as
practice: the real result stands. Your last game is in his lesson menu
too, if you'd rather leave it until later.

### Learning

If you've never played, say so when Dobromir asks, and he shows you how
the pieces move, one at a time, on a board where nobody moves but you.
It's under **L** whenever you want it, and doesn't count as a lesson.

**L** asks Dobromir for a lesson: six of them, each two positions to
solve, up to two lessons a day. After the second you can play him at
odds, without his queen, then a rook, then a knight, then even. There are
more puzzles in the bookshop, the kiosk's weekly magazine and, if the
museum's curator trusts you with it, Dobromir's own notebook.

### The season

| When | What | Where |
| --- | --- | --- |
| Saturday 7 October | the Sosnovka Junior Open, 3 rounds | the House of Culture: sign up with Pan Hrubý |
| Saturday 14 October | the Kamenec Regional, 4 rounds | by the 7:30 train |
| Saturday 21 and Sunday 22 October | the National Youth Championship, 5 rounds | Svetograd, by the 7:00 train |

The top three go on from each. For the trains you need a ticket and a
permission slip signed by Mama, who signs only if she trusts you: do your
homework, help with the chores, be home by nine. If you're knocked out
you can play on in town, or skip to the end from the menu.

### Friends and enemies

Milena, Boba, Yara, Nadia, Teo and Kazimir each remember how you treat
them. Talk, play, give them things, be kind or be rude, and mind what you
say after a game. Friends give you advice and cheer for you; enemies
blunder half as often against you. How it ends depends on them, on how
far you get, and on who was really playing.

Each of them has a story too. Once you know somebody, go back on another
day, and look for the out-of-town children between rounds: they may have
something to tell you, or to ask. What you answer is remembered, in your
notebook (**J**), by them, and at the end. Kazimir's runs all the way
from the park to the last round of the National.

### Keys

| Key | Does |
| --- | --- |
| Arrows, WASD | move; walk into people and things to talk to and use them |
| T | talk to whoever's beside you, or to Dobromir |
| L | a lesson |
| U | use or give something |
| E | who's near you |
| Space, Z | wait a moment; wait a while |
| I, J, M | you; your notebook, with what to do next; the map |
| V, B, N, ? | sound, music, new game, help |

Like the others, `./ghostgambit --kivy` (or `GHOSTGAMBIT_UI=kivy`) plays
in a Kivy window, and `./ghostgambit --build-android` makes
`ghostgambit-android/` for Buildozer.

### Files

- `ghostgambit`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.ghostgambit.json`: the saved game
- `~/.cache/ghostgambit/`: cached music and tiles
- `ghostgambit-android/`: made by `--build-android` (not kept in git)

---

## Kalokairi

*A summer on a Greek island, and twenty-four letters.* Καλοκαίρι:
summer. An original story, and a first course in Modern Greek.

You're eleven, and Greek, in the sense that your grandparents are. The
ferry leaves you on Glaronisi (Gull Island) for six weeks, with a hat, a
bag and one word of the language. Pappous spent thirty years on cargo
ships and speaks English. Yiayia doesn't, and neither does nearly anybody
else. They'll teach you: the baker and Nikos, the baker's son; the
grocer, the fisherman and Katerina from the boats; the teacher, the
doctor, the priest, the postman, the goatherd and a goat called Bemba,
who eats hats.

You choose a boy or a girl, a name at home and the Greek one you were
baptised with, where home is, hair, style, eyes, skin and shirt. (The
Greek knows about all of these: a girl is καλή and a boy καλός.)

### The twelve days

Each day has a story and four things to do, for anyone with a yellow
**!** beside them. Most have a lesson, then something to go and do with
it: find the thing with that name, pick four tomatoes, buy the bread,
take the letter to the right door. When they're done, walk into your bed.

It covers greetings and names, the alphabet, the house, numbers and
shopping, likes and food, the family, directions, the time and the days,
what hurts, the present, past and future of the commonest verbs, and the
three genders and their articles: some two hundred words and phrases, and
a page of grammar for most days.

### Less and less English

| Days | With the Greek there is |
| --- | --- |
| 1 to 3 | the Roman alphabet, how to say it, and what it means |
| 4 and 5 | how to say it, and what it means |
| 6 and 7 | what it means |
| 8 and 9 | hints, for the new words only |
| 10 to 12 | nothing: Greek |

The menus, dates and notebook turn to Greek as well. Καλημέρα is
*Kaliméra* in Roman letters and *kah-lee-MEH-rah* in the guide, which
goes by English spelling, with the loud part in capitals; the program
works both out from the Greek, for any word. **X** (Τι; "What?") shows
all of it, for anything, on any day. The menu can also keep the help on
all summer, or turn it off from the start.

If the computer has a Greek voice the lines are spoken, and some
questions are by ear: on macOS that's `say` with the Melina voice, and on
Linux `espeak-ng`. Without one the game is complete, but silent in Greek.

### Besides the lessons

- Walk into anything, a lemon tree or the fridge, to hear what it's called
- Twenty-four pebbles are lying about, each with a letter painted on it
- Shops sell treats, if you ask in Greek; everyone has a favourite
- The words you get wrong come round again, in the lesson and when you
  practise (**P**, or ask Sofia, the teacher)

### Keys

| Key | Does |
| --- | --- |
| Arrows, WASD | move; walk into people and things to talk to and name them |
| X | Τι; the last thing said again, with all the help |
| T | talk to whoever's beside you |
| J, K, G | your notebook, with what to do next; your words; the grammar |
| P | practise the words you know least |
| U, E | your bag; who's near you |
| I, M | you; the map |
| O | the Greek voice, on or off |
| V, B, N, ? | sound, music, new game, help |

In a lesson, Space goes on, 1 to 9 or the arrows and Return answer,
Backspace takes back a word, L says it again and Escape leaves. A mouse
or a finger does all of it too.

Like the others, `./kalokairi --kivy` (or `KALOKAIRI_UI=kivy`) plays in a
Kivy window, and `./kalokairi --build-android` makes `kalokairi-android/`
for Buildozer.

### Files

- `kalokairi`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.kalokairi.json`: the saved game
- `~/.cache/kalokairi/`: cached music and tiles
- `kalokairi-android/`: made by `--build-android` (not kept in git)

---

## The Same Tuesday

*Everyone in town has done this before. Only you've noticed.* An original
story.

Saltmarsh Regis, Tuesday the 14th of October, 1958. You get off the 7:10
train, meaning to change. There's a grey sea, a tea room, and a pier with
a clock on the end of it. At eight minutes to midnight the pier burns, the
clock stops, and you get off the 7:10 train.

This is the first version: one town, six people and one mystery, which is
the same every game (but for the number of a safe).

### The day

A step takes half a minute and a question a whole one, and the day runs
from ten past seven in the morning till midnight. The six go about it by
timetable, walking every square of the way, and do just what they did
yesterday, at the same minute, except for what you do about it. So follow
them; be in the room; stand where you can hear.

Talking to somebody makes them late, and whatever was waiting on them goes
another way.

### What you keep

Your pockets empty every morning. Your notebook (**J**) doesn't:

- **What you know**, and what you've still to find out
- **The words** you've learned, which you can say to anybody from the start
  of the next day. Choose them from the menu, or type them; you can't say
  what you've no way of knowing
- **A timetable** of who you've seen where, hour by hour, and, in small
  letters, where they told you they'd be. An `!` is where those don't agree
- **How each Tuesday ended**

There's more than one way to stop what happens, and stopping it isn't
always enough. There's also a train at twenty to ten. If you're stuck, put
your penny in Madame Zara, in the arcade.

### Keys

| Key | Does |
| --- | --- |
| Arrows, WASD | move; walk into people to talk, and into things to look at them |
| Space | wait a minute |
| Z | wait longer, or until a time |
| T | talk to whoever's beside you |
| E | look at what's beside you |
| J | your notebook |
| I, M | your pockets; the map |
| V, B, N, ? | sound, music, new game, help |

Like the others, `./sametuesday --kivy` (or `SAMETUESDAY_UI=kivy`) plays in
a Kivy window, and `./sametuesday --build-android` makes
`sametuesday-android/` for Buildozer.

`./sametuesday --selftest` also lets the day run by itself, and plays it
through to each of its ends, once by somebody who begins by knowing
nothing.

### Files

- `sametuesday`: the game
- `tilerpg/`: the engine, shared with the other games
- `~/.sametuesday.json`: the saved game
- `~/.cache/sametuesday/`: cached music and tiles
- `sametuesday-android/`: made by `--build-android` (not kept in git)

---

## Licence

MIT; see [LICENSE](LICENSE).
