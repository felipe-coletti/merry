# Merry: design document

**English** | [Português](README.pt-BR.md)

A living document. It records **what the game wants the player to feel** and
**why** each mechanic works the way it does. The numbers are a reference and
may change; the code is always the source of truth (each section says where).

When a decision changes, update the matching section and add a row to the
[decision log](#decision-log). Update the Portuguese version too: CI fails
if a commit changes only one of them (see [Translations](#translations)).

**The game in short:** a top-down shooter made of fast, lethal levels with
no checkpoints, where dying sends the player back to the start of the
level. It ends in a long boss fight that tests mastery: learn the attacks,
dodge and strike in the openings.

## Pillars

Every new mechanic should serve at least one of them and contradict none.

1. **Feel like Merry.** She kills creatures so she does not have to stop and
   reflect. The game rewards pushing forward and killing, not stopping.
2. **One woman, one gun.** She invades paradise with nothing but a magnum.
   The gun is already lethal on its own: nothing in the game increases its
   damage.
3. **Momentum.** The player builds up speed at the start of the level and
   runs to keep adrenaline full until the end.

**Deaths are dry, on purpose.** No screen shake, no freeze on a hit, no
bodies flying: a creature just dies. It is the point of reality in
Merry's distorted view: anything can be killed, even in paradise. What
rewards a kill is what it does to Merry (the bar, her speed, the streak,
the music), never the death itself.

## Merry

Code: `src/entities/characters/player.py`, `src/entities/characters/merry.py`

| | Value |
|---|---|
| Health | 100 |
| Base speed | 300 px/s |
| Invulnerability after a hit | 0.5 s (does not apply to continuous damage, such as the beam) |

- 8-direction movement, at the same speed diagonally.
- Collision with the scenery uses the bottom half of the sprite (the feet,
  `src/utils/feet.py`); so do stepping on a dropped sword and reaching the
  exit.
- **The current sprite is a placeholder.** The final version is in production
  and should be saved to `assets/images/characters/merry/merry.png`. The
  expected sheet layout (frame size, one row per direction) is in
  `src/graphics/skin/character_skin.py`; if it changes, `CharacterSkin` must be
  adjusted.

## Magnum

Code: `src/entities/weapons/magnum.py`, `src/entities/weapons/weapon.py`

| | Value |
|---|---|
| Damage per shot | 25 (fixed, see pillar 2) |
| Cylinder | 6 rounds |
| Starting reserve | 6 rounds |
| Ammo pickup | +6 rounds |
| Time between shots | 0.55 s |
| Reload | 1.5 s (faster with adrenaline) |
| Projectile speed | 1800 px/s |

## Adrenaline

Code: `src/entities/characters/player.py`

**Intent:** with a full bar the player feels unstoppable. With an empty bar
they feel like just a human trying to survive. In the lore, the bloody
spectacle is what keeps Merry engaged.

- **Gained only by killing**, never by hitting or dodging (pillar 1).
- **Lost fast and constantly, on purpose:** after 1 s without a kill it
  drops 2 points per second. Stopping is punished (pillar 3).
- **Effects scale with the bar** (half the bar, half the bonus):

| Adrenaline | Speed | Reload |
|---|---|---|
| 0 | 300 px/s | 1.5 s |
| 50 | 450 px/s | 1.0 s |
| 100 | 600 px/s | 0.75 s |

- **It does not increase damage** (pillar 2).
- **It is the music's loudness** in a level (see Sound): the spectacle
  is heard as it grows.
- **Kill streaks:** each kill adds one to the streak. After the last
  kill the streak falls one by one, each count lasting 1 s, and the next
  kill goes on from what is left (a kill on "x4" after a short gap may
  make "x4" again, not "x5"). The streak
  shows as "x2", "x3"... beside the bar, and that is
  the bonus: "x3" gives 30% more adrenaline than the base, up to double
  at "x10" (10, 12, 13, 14, 15, 16... for butterflies). The first kill,
  which shows no count, gives only the base. It rewards going straight to the
  next kill, never stopping to decide.
- **Reloading is never a gamble.** It is only a pause, with nothing to
  time or win. Merry kills so she does not have to think about what she
  feels; stopping should be empty, not another task.
- **The view stays the same.** A view that widened with the bar was
  tried and dropped: it felt worse.

**Required pace:** one butterfly (10 points) covers 6 s of the bar (1 s of
delay plus 5 s of decay). To keep the bar steady, the player must kill at
least one butterfly every 6 s. Filling it from zero takes 7 butterflies
in one streak (10 + 12 + 13 + 14 + 15 + 16 + 17), against 10 without it;
one full cylinder gives 80 instead of 60.

## Enemies

Code: `src/entities/enemies/enemy.py`

**Enemies sleep** until Merry comes within 500 px of them (about half the
screen's diagonal, so they wake up as they come into view) or shoots them.
From then on they chase her. Without this, every creature in a long level
would go after her at once.

### Cyan butterfly

Code: `src/entities/enemies/butterflies/`

| | Value |
|---|---|
| Health | 1 (any shot kills) |
| Contact damage | 10 |
| Speed | 120 px/s, always toward Merry |
| Adrenaline on death | 10 |

It is the "fuel" for adrenaline: weak, numerous, comes to the player.

### Angel

Code: `src/entities/enemies/angel/`

An enemy with two forms. Gives 25 adrenaline on death. It flies: it passes
over obstacles, but does not leave the floor area.

**Weak up close:** the beam only touches the ground at its tip, so it
cannot hit Merry when she is close to the angel. That is why it keeps its
distance in both forms.

**Form 1: orbiting swords**

- Four swords spin around it. Touching them deals 20 damage.
- **Distance:** stays 190 to 250 px from Merry. Far enough that she does not
  touch the orbiting swords (about 145 px of reach), close enough for the
  stab to reach her.
- **Stab (active attack):**
  1. The sword closest to Merry leaves the orbit. The spot where it should
     be keeps turning with the others.
  2. It turns around the angel until it points at Merry.
  3. It locks for 0.4 s: this is the player's window to dodge.
  4. It stabs, thrusting 110 px, and deals 20 damage.
  5. It pulls back and returns to its spot in the orbit.
  - The angel stands still during the stab, so the attack is readable.
    There is 1 s between stabs.
- The swords block shots.
- **Falls after 3 shots.** When it falls, it drops the swords, which stay on
  the ground. Only the blade cuts, and only Merry's feet on it: moving
  over a dropped sword hurts when her feet touch its blade. Her feet are
  the same as for the scenery, the bottom half of her sprite
  (`src/utils/feet.py`); the guard, grip and pommel, and the rest of
  her body passing over it, are safe. While they orbit and stab, the
  whole sword hurts on any part of her.

**Form 2: the eye**

- The eye follows Merry with its gaze.
- **Distance:** backs away and stays 320 to 440 px from Merry.
- **Cycle:** 1 s idle, 1 s charging, 1.5 s firing.
- **Charge:** an orb of light grows over the iris. The aim is locked.
- **Beam:** the orb stretches to where Merry was when it fired, as wide as
  the iris. It deals 25 damage per second, with no invulnerability.
  - The angel flies, so the beam comes down at an angle and **only touches
    the ground at its tip**. The rest passes over Merry without hurting her.
  - The damage area is a circle around the tip, with a radius equal to
    Merry's height, measured from her feet. The beam aims at her feet.
  - The beam turns after Merry at most 25° per second.
  - The tip grows or shrinks after her at most 150 px per second.
  - Both limits exist so the beam can hit without guaranteeing a hit:
    standing still takes the whole beam (37.5 damage). Running sideways,
    backing away or running under the beam toward the angel escapes with
    part of the damage.
- **One shot to the eye kills it, on purpose.** The eye will get some kind
  of defense, still being designed. Right now any shot counts as a shot to
  the eye.

### Final boss: Cupid and Aphrodite (planned, not in the code yet)

**Concept:** Merry reaches the final area and finds Cupid. She shoots him
three times in the head and he falls. A dramatic pause; then the body starts
to move, and the real final boss comes out of it: **Aphrodite**, the true
symbol of love in that world, the incarnation of lust.

**Cupid scene (semi-automatic)**

- The player keeps control of the shot, but not of the outcome.
- Merry fires **two shots automatically** and Cupid falls.
- A shoot prompt appears on screen: the **third shot is required** and
  moves the scene forward.
- The prompt stays on screen afterwards: Merry fires once for every press,
  as many times as the player wants.

**Aphrodite**

- **Look:** a giant boss that takes up a large part of the screen. In
  contrast to Cupid's innocent look, she has a provocative, fan-service art
  style. She must read as unmistakably adult, which also sharpens the
  contrast with Cupid.
- **Health bar** on screen, like a classic boss.
- **Health: 2500** (starting point, to be tuned in playtests). That is 100
  shots. At full adrenaline Merry deals at most about 42.5 damage per
  second, so the fight lasts about 1 minute of nonstop shooting, or close
  to 3 minutes if the player can attack about 35% of the time.
- **Dying restarts the fight from the beginning,** even near the end.
  There are no checkpoints between phases.
- **No ammo in the arena.** The last level before the boss is full of
  ammo; a player who did not stock up has to go back for it. The reserve
  has no limit, so it can hold the 100 rounds the fight needs.
- **Going back:** the player can only return to the level right before the
  boss, and replays it from the start.
- **Ammo after dying:** it goes back to what Merry had at the save at the
  start of the fight. Running out of ammo in one attempt does not ruin the
  next one; the player only needs to go back if the stock they arrived
  with is not enough.
- **Her form never changes.** If the fight has phases, they are phases of
  the move set only. At most, her body keeps the marks of the damage taken.
- **Vulnerable everywhere:** there are no weak points; any hit on her body
  counts.
- **Attacks:** almost all physical, classic giant-boss attacks. Each one has
  a **visible tell and a delay** before it lands.
- **A 200-damage hit:** kills Merry in a single blow, since she has 100
  health.
- **The game's test of mastery:** the player learns her move set and strikes
  in the openings between attacks. One mistake is enough to lose.
- **Adrenaline locked at 100%** for the whole fight: there are no creatures
  to kill to sustain it, and a full bar (top speed, fastest reload) helps
  the player dodge and punish.
- **Arena:** a closed space, like a temple. The camera shows the whole
  arena at once.
- **Store note:** sexual content must be declared on stores such as Steam
  and itch.io, and depending on the level declared, the page may be hidden
  by default for part of the users. Decide early how much the art shows.

### Observer (partly in the code)

Code: `src/entities/characters/observer.py`

**Concept:** after the game is finished once, a small white figure starts
following Merry. It is the Observer from Humanity Simulator, but the game
never says so or explains where it comes from. It does not fight, give
resources, open paths or offer any mechanical advantage (pillar 2). It is
just there.

- **The inversion:** in Humanity Simulator it watched people who never
  noticed it. Here it follows someone who sees it and questions its
  existence.
- **Merry tries to understand it:** she brings her face close, waves in
  front of its eyes, asks where it came from, tries to find out whether it
  understands her, waits for it to blink. No answer: it has nothing but
  eyes, and it does not blink.
- **Over time** she may get used to its company, precisely because it
  does not seem to want anything from her.
- **Merry talks to it, with subtitles,** while the level goes on. Its
  only answer is silence: "...", in the box. Each line has its own trigger and is said once per
  playthrough: dying or Continue does not repeat it, New game does. A
  line only counts as said once the box has shown it in full; if dying
  or leaving cuts it off, its trigger brings it again. The
  box at the bottom of the screen shows who speaks above the text, has
  room for at least two lines of text and never pauses the game. The
  text is typed in, 40 letters per second, with short pauses after
  punctuation, so "..." comes one dot at a time; a line's time on screen
  starts only once it is fully typed, so typing never cuts into reading.
- **First line:** the first time the player shoots at it. The bullet
  goes through, and right after it Merry says "..." and then "What are
  you?". It answers "...". In the box it is always "???", for now, so
  the player knows something answered without knowing what.
- **It never makes Merry stop.** The player may stop out of curiosity,
  and then the adrenaline drops like any other time she stops: the game
  does not ask for that pause, it only lets it cost something (pillar 1).
- **Brief cutscenes** may come later, as a future system.
- **No words of its own, no abilities, no official explanation.**
  Its name stays just Observer. Its true motivation belongs to the player.
- **Shooting it does nothing:** the bullet goes through it without
  hitting it, damaging it or changing how it behaves.
- **Look:** the same sprite as in Humanity Simulator
  (`assets/sprites/characters/observer.png` there): 4 frames of 16 × 16,
  one per direction, at a scale of 3 (48 × 48 on screen), one step above
  Merry's 2, so its eye reads at a glance. It floats with the same bob
  as there, a sine wave of 2 native pixels at `BOB_SPEED` 2.5 (about
  2.5 s per cycle), and ignores the terrain.
  It floats 40 px above its point on the ground, keeps 70 px from
  Merry's feet, closing the gap a little every frame so it trails behind
  when she runs, and always faces her.
- **Unlock:** finishing the last level writes `unlocks.json`, next to the
  save. Unlike the save, it is kept when the game ends and on New game.
  From then on the Observer is in every level. **It cannot be turned
  off, on purpose:** no setting or option removes it. It is independent;
  the Observer is not subject to Merry's will.
- **Lines in the code:** the box is `src/ui/dialogue_box.py`; the lines, by
  trigger, are in `src/dialogue/lines.py`, in English, ready for translations
  to be added with the same ids. Each line is (speaker, text, seconds on
  screen). Which lines were already said is kept in the save, with the
  playthrough.
- **Not in the code yet:** Merry's other attempts to understand it, her
  other lines and the cutscenes. They wait for her animations and the
  open points below.

## Level design

**Goal:** the player builds up momentum at the start of the level and runs
to keep the adrenaline bar full for the rest of it (pillar 3). Enemy
placement should sustain the pace worked out in the adrenaline section.

- **No level has checkpoints.** Dying restarts the level from the start.
- **The game saves at the start of each level** and at the start of the
  final boss fight. Dying brings Merry back with the state of the latest
  save, ammo included.
- **Every level ends at an exit, and the exit is always open.** Merry only
  has to get her feet on it (they touch it); she never has to clear the level first
  (pillar 3). The ammo she has when she reaches it carries over to the
  next level, and dying restarts the level with that same ammo. Code: `exit_area` in
  `src/maps/level.py`, `next_level` in `src/game.py`.
- **Level end screen:** in the death screen's style, the level dimmed
  behind centered text: a title, "You killed X creatures" and the keys
  (Enter continues, Esc goes to the menu). Only the total, never "X of Y", so nobody goes back
  to hunt the last creatures (pillar 3). A white bar along the bottom
  counts down 5 s (`LEVEL_END_COUNTDOWN`) and starts the next level when
  it runs out; nothing pauses it. After the last level the title is "TO
  BE CONTINUED", there is no countdown and R starts a new game. The save
  only changes when the next level starts, so going to the menu from
  here continues the level just finished. Code: `src/ui/level_end.py`.
- **Death screen:** the same style, with "LOVE WINS" and the keys (R tries
  again, Esc goes to the menu), and no countdown: the game waits for the
  player. It is the one moment the game really stops, and that is the
  price of dying.
- **Save file:** a single file, `save.json`, in the user's data folder
  (`%APPDATA%\Merry` on Windows, `~/Library/Application Support/Merry` on
  macOS, `~/.local/share/merry` on Linux), never in the game folder. It
  holds the level, Merry's ammo at its start and which lines were
  already said, and is written each time a level starts or a line is
  said; New game replaces it. The menu's Continue loads it; there is no level
  select. Finishing the last level deletes it. A missing, broken or
  older-version file counts as no save and starts a new game. Code:
  `src/utils/save.py`.
- **Menu:** black background, with the title and the options on the
  left. The selected option is white, like the title; the others are
  dimmed. Title and options form one block, centered vertically, 80 px
  from the left edge. Continue (only when there is a save), New game,
  Settings and Quit. Arrows or W/S and Enter, or the mouse. New game overwrites the save without asking. Esc during a
  level pauses it (see Pause); on the level end and death screens it
  goes to the menu. The empty space on the
  right is kept for an image of Merry, planned for the future; no game sprite appears
  in the menu, so the Observer is never shown there. On December 25, by
  the player's computer clock, the title reads "Merry Christmas"
  (`CHRISTMAS_TITLE`); nothing else changes, and the window title stays
  "Merry". Code: `src/ui/menu.py`.
- **Pause:** Esc during a level freezes it where it is and opens the
  pause menu over it, different from the main menu: the level shows
  through a translucent background, as on the level end screen, and the
  text is centered. Resume (or Esc again), Settings and Main menu.
  Resume goes back to the same moment, with the same health, ammo,
  creatures and bar: every timer in a level reads the game's clock
  (`src/utils/clock.py`), which stops while paused, so the adrenaline does
  not drain and no cooldown runs. The music stays as the level left it.
  Main menu ends the attempt; Continue then starts the level over, since
  the save holds the level start. The pause is the player leaving the
  game, not Merry stopping, so it does not go against pillar 3.
- **Settings:** a page of the menu, in the same style but centered, since
  it has no image beside it. It starts from Humanity Simulator's
  settings: Screen (Window or Fullscreen), Window size (800 × 600,
  1200 × 900 or 1600 × 1200, only the sizes that fit the player's
  screen, hidden in fullscreen), Volume (0 to 100%, in steps of 10,
  playing a shot so the player hears it) and Language. The left and right arrows (or
  A/D) change a value and stop at the ends; Enter or a click moves it
  forward and starts over past the last one. Esc or Back returns to the
  menu it was opened from, main or pause; from the pause it keeps the
  translucent background. The world is drawn 600 tall and enlarged, so its pixel art stays
  pixel art; the interface is drawn at the screen's real resolution, so
  text is sharp at any size. All text uses DejaVu Sans Bold, bundled in
  `assets/fonts/` under its own free license, so it looks the same on
  every computer. A window is 4:3 and shows the same 800 ×
  600 of the level at every size. Fullscreen uses the screen's own
  resolution with no bars: on a wider screen the view keeps its height
  and widens (about 1067 across on 16:9), so it shows more of the level
  to the sides, never less. There is one volume, for the effects and
  the music alike. Kept in
  `settings.json`, next to the save, and never reset.
- **Languages:** English, Portuguese and Spanish, each listed in its own
  name. The first launch uses the computer's language, if the game has
  it, and English otherwise. Every text is written in English in the
  code and translated through a catalog per language in `locales/`
  (`src/utils/i18n.py`, from Humanity Simulator's); a text a catalog lacks
  stays in English. Merry's lines are translated as she says them, and
  "LOVE WINS" too ("O AMOR VENCEU", "EL AMOR VENCIÓ"). The game's name,
  the Christmas title and Merry's name stay in English in every
  language. The two catalogs are a translated pair, so
  CI fails if only one changes.
- **Gates (planned, waiting for the pixel art):** a gate marks each exit
  and each entrance. Exits stay open; the entrance closes behind Merry,
  showing there is no way back. The boss arena entrance is the exception:
  it stays open, so the player can go back for ammo, and closes only when
  the fight starts. Until the art exists, the exit is drawn as a yellow
  rectangle and there is no entrance gate.

- **Level 1** (`src/maps/level_01.py`) is a **test arena**: with 3 butterflies
  and 1 angel, the bar never goes past about 25.
- **Level 2** (`src/maps/level_02.py`) is the first **momentum level**, and the
  one the game starts on (`START_LEVEL` in `src/settings.py`):
  1. A start room with 10 butterflies fills the bar.
  2. Corridors with small groups keep it up, with a fight every few
     hundred pixels.
  3. A plaza and a final arena, each with an angel and butterflies, and
     pillars for cover.
  - In total: 39 butterflies, 2 angels and 10 ammo boxes (60 rounds, plus
    the 12 Merry starts with).
  - **Simulated run:** the bar passes 80 at about 4 s and stays above 80
    until the end; the level takes about 35 s. The simulated player does
    not dodge, so damage was ignored. The real difficulty, mostly around
    the angels, still needs playtesting.

## Sound

- **Made in code.** Every sound is synthesized when the game starts
  (`src/audio/`), from the same waves and noise as Humanity Simulator's
  sounds.
- **Music:** a circus tune gone wrong (`src/audio/music.py`). A
  calliope plays a chromatic melody over an oom-pah bass (the bass on
  the beats, alternating root and fifth, the chord on the off-beats), in
  D minor at 172 beats a minute, while a frantic break beat stumbles
  under it: extra kicks, ghost snares, rolls, stutters that speed up and
  filtered sweeps, placed at random. The loop is two takes of 8 bars,
  about 22 s, with the same tune and different drums, so the chaos does
  not repeat exactly. It ends leading back into its start: the last bar
  turns to A7, the melody climbs chromatically into the first note, and
  what is still ringing at the end goes on at the start, so the loop has
  no seam. It is made aside while the menu opens and loops for the whole
  game, at 45% of the effects' loudness.
- **In a level, the music is as loud as Merry's adrenaline.** In the
  menu and Settings it plays in full. In a level an empty bar is
  silence, and only the shots are heard, which is what makes them heavy;
  a full bar is the music in full. The loudness follows the bar, never
  jumping: each kill swells it within a fraction of a second, and it
  dies down with the bar. It fades out when Merry dies and on the end
  screen of a level.
- **The shot is the loudest sound in the game.** It is built the way a
  real shot sounds: the hammer's click, the crack of air, the muzzle
  blast (noise across every frequency, gone in hundredths of a second),
  a low, muffled body, a few echoes off the walls and a long dark tail,
  then saturated so it hits as hard as possible without cracking. No
  tone slides in it: a sliding tone sounds like a laser.
- **No sound repeats exactly.** Each has 4 versions, each with its own
  noise and a slightly different pitch (within 4% for the shot, so it
  stays the same gun; up to 8% for Merry's voice), and each play is up
  to 10% quieter, at random. The same version never plays twice in a
  row.
- **The others stay well below it:** the empty click, the cylinder
  opening and closing on a reload, rounds picked up, a bullet hitting a
  creature or a sword blocking it, a creature dying, Merry being hurt
  and dying.
- **Merry's pain is not softened.** Being hurt is a blow into flesh, a
  spatter and a choked grunt; dying is a heavier blow, a cry cut short,
  blood hitting the floor, a gurgling last breath and her body falling.
  Merry's world is openly brutal, and her sounds say so. A beam's steady damage has no sound, so it does not play
  every frame.
- **Not in the code yet:** sounds of the enemies themselves (wings, the
  angels' beam).

## To be confirmed

Things mentioned but not yet defined or remembered:

- **Eye defense (form 2):** being designed. The one-shot kill is
  intentional; the defense is what will make it hard to land.
- **Aphrodite's move set:** the specific attacks, their tells and timing,
  and which one deals the 200-damage hit.
- **Whether Aphrodite's fight has move-set phases.**
- **Visual feedback for adrenaline** beyond the bar in the HUD.
- **Observer:** how her getting used to it shows (idea: her
  attempts grow rarer until she just stops beside it); Merry's other
  lines and what triggers each.

## Decision log

Oldest first. The commit shows where the decision was implemented. A row
added together with its change shows "—": the commit that adds the row is
the one that implements it (`git log -S` with the row's text finds it).

| Decision | Reason | Commit |
|---|---|---|
| Angel form 1 falls after 3 shots; form 2 dies from one shot to the eye; the beam deals damage per second | Planned progression for the angel | `686ef75` |
| The game is time-based (`dt`), not frame-based | Same speed at any FPS | `686ef75` |
| Form 2 uses the eye and orb sprites | Replace the placeholders drawn in code | `686ef75` |
| The angel keeps its distance; form 1 gets the stab; form 2 locks its aim while charging and the beam follows with a delay | Attacks that can hit but do not guarantee a hit | `686ef75` |
| Beam turn speed lowered from 40°/s to 25°/s | At 40°/s the beam caught Merry even while running | `686ef75` |
| The beam starts at Merry's distance and its tip follows her with a delay | Backing away is also a way to escape | `686ef75` |
| The beam is the stretched charge orb, as wide as the iris | Charge and beam as a single thing | `686ef75` |
| Character renamed from Harlequin to Merry | Name of the protagonist | `686ef75` |
| Adrenaline effects scale continuously, without 20-point steps; it speeds up reloading | A single kill should be felt | `0e9b9eb` |
| Adrenaline does not increase damage | The magnum is already lethal (pillar 2) | `a656aed` |
| The beam only deals damage at its tip, within a radius equal to Merry's height | The angel flies; the beam comes down at an angle and only touches the ground at its tip | `68cd216` |
| Final boss: Cupid falls after three shots and Aphrodite comes out of his body | Contrast between innocence and lust; love as the real enemy | not implemented |
| Cupid scene is semi-automatic: two automatic shots, a required third one, then the prompt stays and every press fires | The player pulls the trigger without controlling the outcome | not implemented |
| Aphrodite: giant, health bar, vulnerable everywhere, telegraphed physical attacks, 200-damage hit | A test of mastery: learn the move set and strike in the openings | not implemented |
| Adrenaline locked at 100% during the final boss fight | No creatures to sustain it; a full bar helps dodging and punishing | not implemented |
| Aphrodite's form never changes; phases, if any, only change the move set; her body keeps damage marks | Keep the fight about learning attacks, not about transformations | not implemented |
| Final boss arena is closed, like a temple, and the camera shows all of it | A giant boss needs the whole space visible to read her tells | not implemented |
| Up close the angel is weak, because the beam only hits at its tip | Explains why both forms keep their distance | `68cd216` |
| Enemies sleep until Merry comes within 500 px or shoots them | In a long level every creature would chase her from the start | `25f39e9` |
| Level 2: a start room that fills the bar, then corridors with small groups, a plaza and a final arena | Build momentum early and run to keep it (pillar 3) | `25f39e9` |
| Aphrodite has 2500 health; dying restarts the fight; no ammo in the arena, the level before it is full of ammo | A long fight that demands mastery; preparing for it is part of the challenge | not implemented |
| No checkpoints in any level; saves at the start of each level and of the boss fight restore Merry's state, ammo included; the player can only go back to the level before the boss, from its start | Fast, lethal levels end in a mastery fight; a failed attempt never leaves the next one without ammo | not implemented |
| Every level ends at an always-open exit; the ammo Merry has there carries over and is restored when she dies | Leaving never requires stopping to clear the level (pillar 3); a failed attempt never costs ammo | `7a64f75` |
| Level end screen in the death screen's style, with the kill total; a 5 s countdown that nothing pauses starts the next level | A pause to see what Merry did without breaking momentum; no "X of Y", so the exit never turns into clearing the level | `2784207` |
| A single save file in the user's data folder, written at the start of each level; the game continues from where the player stopped, with no level select | Simple to keep and to reason about; a broken file only costs the save, never a crash | `6b63179` |
| Gates mark exits and entrances; the entrance closes behind Merry, except at the boss arena, which closes when the fight starts | Show there is no way back, while still allowing the trip back for ammo before the boss | not implemented |
| After the game is finished, the Observer from Humanity Simulator follows Merry, with no mechanical advantage, no dialogue and no explanation | The only being that follows Merry for no apparent reason; its motivation belongs to the player | `52be852` |
| Bullets go through the Observer without hitting it, damaging it or changing its behavior | The same lack of answer as to everything else Merry tries, violence included | `52be852` |
| The Observer uses Humanity Simulator's sprite and bob | Recognizable to those who played the other game, without explaining its origin | `52be852` |
| The Observer never makes Merry stop; she talks to it with subtitles during the first levels where it appears; the player may stop out of curiosity, paying for it in adrenaline | Curiosity is the player's own, never required; the game only lets the pause cost something | not implemented |
| The menu's empty space is kept for future art; no game sprite appears in the menu | Leaves room for the art and keeps the Observer a surprise for those who have not finished the game | not implemented |
| On December 25 the menu title reads "Merry Christmas", with nothing else changed | A joke the name already asks for; ironic next to the game's tone, and kept to one day so it stays a surprise | `e66b245` |
| Each of Merry's lines to the Observer has its own trigger and is said once per playthrough, in a box that names who speaks, fits at least two lines and never pauses the game; the first is triggered by shooting at it: "..." then "What are you?" | The first thing she tries is what she always does; only when the bullet goes through does she speak | `f96431f` |
| Sounds are synthesized in code and there is no music; the shot is the loudest sound, in layers and saturated | The same approach as Humanity Simulator; the silence gives the magnum its weight | `9858002` |
| The menu gets a Settings page, centered, starting from Humanity Simulator's: screen, window size and a single volume; the game is drawn at 800 × 600 and scaled | The same settings players of the other game know, minus music, which this game does not have; the main menu stays on the left for Merry's image | `61e0ca4` |
| The game is in English, Portuguese and Spanish, chosen in Settings and first taken from the computer; the name and the Christmas title stay in English, "LOVE WINS" is translated | The languages Humanity Simulator already has; the name and the Christmas title work like names, while "LOVE WINS" is a line the player must read | `d95c10a` |
| Every sound has 4 versions with their own noise and pitch, never the same one twice in a row | A shot heard dozens of times per level must not sound like a loop | `5370163` |
| A line counts as said only once the box has shown it in full | The player must have seen it; one cut off by dying comes again | `7c31dcc` |
| Fullscreen fills the screen: the view keeps its height and widens on wider screens; text is drawn at the screen's real resolution | Bars wasted the screen and enlarged text looked pixelated; widening shows more instead of cutting or stretching the pixel art | `882b0fb` |
| The Observer answers "..." right after "What are you?"; in the box it is always "???", for now | Its silence becomes an answer; "???" says something answered without saying what | `bd9ecea` |
| All text uses DejaVu Sans Bold, bundled with the game | pygame's own font looked pixelated even at the screen's resolution; DejaVu stays clean at small sizes, like the HUD | `e62f3f2` |
| The Observer cannot be turned off; no setting removes it | It is independent: the Observer is not subject to Merry's will | `da3c61a` |
| The game has music: a circus tune over a frantic, chaotic beat, in full in the menu | It sets the tone before the first shot | `53713bb` |
| In a level, the music is as loud as Merry's adrenaline | A calm Merry hears only the shots, which keeps them heavy; a killing spree brings the spectacle up | `53713bb` |
| The music counts as art: `src/audio/music.py` is all rights reserved, not MIT | Its melody, chords and arrangement are a composition, even written as code; the synthesizer stays MIT | `39b741e` |
| Each kill in a streak (within 1.5 s of the last) gives 25% more adrenaline, up to double | It rewards going straight to the next kill, never stopping to decide | `e1e3d58` |
| Reloading is never a gamble: no active reload or timing | Merry kills so she does not have to think about what she feels; stopping should be empty, not another task | `e1e3d58` |
| The view does not widen with adrenaline | Tried, and it felt worse | `e1e3d58` |
| The streak bonus is the count shown: "x3" gives 30% more adrenaline, up to double at "x10" | The number on screen says exactly what the kill gives | `2d9c5ad` |
| Esc pauses the level, under its own translucent, centered menu, and Resume returns to the same moment | Leaving a level should not throw the attempt away; the pause is the player leaving the game, not Merry stopping | `ec7f88f` |
| The streak drains like the bar: 1 s, then one count every 0.5 s; the next kill goes on from what is left | It slows down like the bar instead of vanishing, with the same rhythm | — |
| A dropped sword hurts only Merry's feet on its blade | Stepping on a blade is what cuts; walking past the hilt or over it should not; her feet are the same as for the scenery | — |
| Reaching the exit uses the same feet as the scenery and the dropped swords | One definition of Merry's feet for everything she steps on | — |
| Each published release gets the game built for Windows, macOS and Linux, a single executable zipped for each | Download and play, with no Python to install | `9b549f0` |
| pygame-ce 2.5.9 and ruff pinned with their hashes | The same packages on every machine, safe from one swapped on the way | `3bbd7e6` |
| The code is formatted by ruff, and every public class and function says what it does | A machine keeps the style, so a review doesn't have to | `811b246` |
| The game advances by a fixed step of 1/60 s, still in seconds; a frame catches up with at most 0.05 s | The same steps give the same game on any computer. Cooldowns, adrenaline and the angel's timings still read the clock | `9148865` |
| CI runs the tests and ruff on every change, with the actions pinned by commit | Following [conventions](https://github.com/felipe-coletti/conventions); there are only tests of the loop so far | `4c1c84d` |
| The code lives in `src/`, and the game finds its files from one root, `src/resources.py`, also inside a built executable | The layout of the conventions' game template; `main.py`, the tests and the scripts stay at the top | `a9d1099` |
| Deaths are dry: no screen shake, freeze or bodies flying | The point of reality in Merry's distorted view: anything can be killed, even in paradise; the reward is what a kill does to her, not the death | — |
| The countdown only runs between levels; after a death the game waits for the player | Stopping is the price of dying; a countdown would make death just another transition | — |
| The streak falls one by one, each count lasting 1 s | A steady, readable fall, one count per second | — |

## Translations

This document exists in English (`README.md`) and Portuguese
(`README.pt-BR.md`). Translated file pairs are listed in
`scripts/translation_pairs.txt`, and the `Translations` GitHub Actions
workflow fails when a push or pull request changes only one side of a pair.

For a change that really does not need translating (a typo in one language
only), include `[skip translation]` in the title (first line) of any commit
in the push or pull request.
