# Merry: design document

**English** | [Português](README.pt-BR.md)

A living document. It records **what the game wants the player to feel** and
**why** each mechanic works the way it does. The numbers are a reference and
may change; the code is always the source of truth (each section says where).

When a decision changes, update the matching section and add a row to the
[decision log](#decision-log). Update the Portuguese version too: CI fails
if a commit changes only one of them (see [Translations](#translations)).

## Pillars

Every new mechanic should serve at least one of them and contradict none.

1. **Feel like Merry.** She kills creatures so she does not have to stop and
   reflect. The game rewards pushing forward and killing, not stopping.
2. **One woman, one gun.** She invades paradise with nothing but a magnum.
   The gun is already lethal on its own: nothing in the game increases its
   damage.
3. **Momentum.** The player builds up speed at the start of the level and
   runs to keep adrenaline full until the end.

## Merry

Code: `entities/characters/player.py`, `entities/characters/merry.py`

| | Value |
|---|---|
| Health | 100 |
| Base speed | 300 px/s |
| Invulnerability after a hit | 0.5 s (does not apply to continuous damage, such as the beam) |

- 8-direction movement, at the same speed diagonally.
- Collision with the scenery uses the bottom half of the sprite (the feet).
- **The current sprite is a placeholder.** The final version is in production
  and should be saved to `assets/images/characters/merry/merry.png`. The
  expected sheet layout (frame size, one row per direction) is in
  `graphics/skin/character_skin.py`; if it changes, `CharacterSkin` must be
  adjusted.

## Magnum

Code: `entities/weapons/magnum.py`, `entities/weapons/weapon.py`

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

Code: `entities/characters/player.py`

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

**Required pace:** one butterfly (10 points) covers 6 s of the bar (1 s of
delay plus 5 s of decay). To keep the bar steady, the player must kill at
least one butterfly every 6 s. Filling it from zero takes about 10
butterflies in quick succession.

## Enemies

### Cyan butterfly

Code: `entities/enemies/butterflies/`

| | Value |
|---|---|
| Health | 1 (any shot kills) |
| Contact damage | 10 |
| Speed | 120 px/s, always toward Merry |
| Adrenaline on death | 10 |

It is the "fuel" for adrenaline: weak, numerous, comes to the player.

### Angel

Code: `entities/enemies/angel/`

An enemy with two forms. Gives 25 adrenaline on death. It flies: it passes
over obstacles, but does not leave the floor area.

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
  the ground and hurt whoever moves over them.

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

### Final boss (planned, not in the code yet)

- A 200-damage hit: kills Merry in a single blow, since she has 100 health.

## Level design

**Goal:** the player builds up momentum at the start of the level and runs
to keep the adrenaline bar full for the rest of it (pillar 3). Enemy
placement should sustain the pace worked out in the adrenaline section.

- The current level 1 (`maps/level_01.py`) is a **test arena**: with 3
  butterflies and 1 angel, the bar never goes past about 25. It does not
  represent the intended pace yet.

## To be confirmed

Things mentioned but not yet defined or remembered:

- **Angel vulnerability up close.** Form 1 avoids getting close to Merry
  because "that would leave the angel vulnerable". The reason still needs
  to be recalled.
- **Eye defense (form 2):** being designed. The one-shot kill is
  intentional; the defense is what will make it hard to land.
- **Final boss:** who it is, other attacks, phases.
- **Visual feedback for adrenaline** beyond the bar in the HUD.

## Decision log

Oldest first. The commit shows where the decision was implemented.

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

## Translations

This document exists in English (`README.md`) and Portuguese
(`README.pt-BR.md`). Translated file pairs are listed in
`scripts/translation_pairs.txt`, and the `Translations` GitHub Actions
workflow fails when a push or pull request changes only one side of a pair.

For a change that really does not need translating (a typo in one language
only), include `[skip translation]` in the title (first line) of any commit
in the push or pull request.
