# The Fizz on the Crucible Seltzer

Status: wontfix

## Problem Statement

The Crucible Seltzer is the mod's sparkling, special-occasion Drink, served in a see-through champagne flute. Its fluid is a still block of colour. Nothing about it says "champagne", and it looks no livelier than a glass of juice.

## Solution

Give the Crucible Seltzer a Fizz: a slow, sparse stream of tiny pale-gold bubbles rising through the fluid in the flute. The Fizz shows whenever the flute is held or placed in the world. It is decoration only.

## User Stories

1. As a player, I want to see tiny bubbles rising in my Crucible Seltzer, so that it looks like a sparkling Drink.
2. As a player, I want the Fizz to be slow and sparse, so that it reads as champagne and not as something boiling.
3. As a player, I want only two or three bubbles visible at a time, so that the glass is not crowded.
4. As a player, I want each bubble to be about one texture pixel across, so that it fits the blocky look of the flute.
5. As a player, I want bubbles to start near the bottom of the fluid, so that they appear to form in the Drink.
6. As a player, I want bubbles to rise to the fluid's surface over about two seconds, so that the movement is gentle.
7. As a player, I want bubbles to fade out at the surface, so that they do not pop out of the top of the glass.
8. As a player, I want the bubbles tinted pale gold, so that they match the Drink's colour.
9. As a player, I want the Fizz to stay inside the fluid while I stand still, so that it looks like it belongs to the Drink.
10. As a player, I want the Fizz to stay inside the fluid while I walk, so that it does not trail behind me.
11. As a player, I want to see the Fizz in third person while holding the flute, so that I can see it on my own character.
12. As a player, I want other players to see the Fizz in my glass, so that the Drink looks special at a party.
13. As a player, I want to see the Fizz in first person, so that I can enjoy it while holding the Drink.
14. As a player, I want a Crucible Seltzer placed on a table to show the Fizz, so that a set table looks alive.
15. As a player, I want the Fizz to keep going while I Toast, so that the raised glass still sparkles.
16. As a player, I want the Fizz to run all the time with no action from me, so that I never have to switch it on.
17. As a player, I want the Fizz to have no effect on my health, stamina or buffs, so that it is purely for looks.
18. As a player, I want the Fizz to make no sound, so that a room full of Seltzers stays quiet.
19. As a player, I accept that a few bubbles may briefly show outside the glass when I drink, Toast or sprint, so that the feature can stay simple.
20. As a player, I want a Crucible Seltzer dropped on the ground as a loose item to have no Fizz, so that spinning items do not scatter bubbles.
21. As a player, I want the other six Drinks to stay still, so that the Fizz marks the Crucible Seltzer as the sparkling one.
22. As a player, I want the bubbles to be visible through the see-through glass, so that the effect is not hidden by the flute itself.
23. As a server owner, I want the Fizz built from assets with no plugin code, so that the mod keeps surviving game updates cheaply.
24. As a server owner, I want the Fizz to cost very little to draw, so that a party of players each holding a Seltzer does not hurt performance.
25. As a server owner, I want the Fizz included in 0.6.0, so that the Crucible Seltzer ships complete.
26. As Mertie, I want to be told when a new flute export has renamed or removed the fluid box, so that the Fizz does not silently disappear.

## Implementation Decisions

- **A new particle effect.** The Fizz is one particle system with one spawner, defined in the mod's own particle folder and named for the Fizz. The holiday popper's confetti is the prior art for a mod-defined particle system and spawner.
- **Spawner shape.** Bubbles are emitted from a small area matching the bottom of the fluid box, with a slow upward velocity, at most three alive at once, a lifespan of about two seconds, and an opacity that fades in at birth and out at the end. Nothing collides, and nothing is left behind as a trail when the spawner moves.
- **Bubble image.** The base game's round bubble image, scaled down to about one texture pixel of the flute and tinted `#d0b960`, the same pale gold as the Seltzer's break particles. No new art.
- **Attached to the fluid box.** The effect targets the fluid box of the flute's model by its node name, in the way the base game's temple lantern targets its light. The spawner's offset and area are sized from the fluid box as currently modelled (4 wide, 5 tall, 4 deep).
- **Two attachment points on the item.** The Crucible Seltzer item declares the Fizz twice: once as the held item's particles, targeting the primary held item, and once as the placed block's particles. This mirrors the temple lantern, which declares both.
- **First person.** Try the held-item declaration first and check in game. If the game does not show held-item particles in first person, try the item's first-person particle list. If neither works, stop and return to Mertie; do not add plugin code.
- **Only the Crucible Seltzer.** No other Drink, and no shared template, gains the Fizz.
- **The fluid box's name is a contract.** The box must keep its name. Each time a new flute export is imported, the importer checks the name and reports a change. The see-through face flags and double-sided setting are still reapplied on every import, as before.
- **No plugin code.** Everything is assets.
- **Release.** No version bump. The Fizz is added to the Crucible Seltzer's line in the 0.6.0 changelog entry, and to the Seltzer's README entry. Work happens on the `dev` branch.
- **Open risks, to be settled in-game.** Whether held-item particles show in first person; whether particles draw correctly behind the alpha-blended glass; whether the node name as exported is accepted as a target; whether bubbles stay inside the fluid at the chosen size, speed and lifespan.

## Testing Decisions

- A good test here checks what a player sees, not how the assets are arranged.
- The mod has no automated tests and none are added. The two seams are the Gradle build, which must pass, and an in-game checklist on the local game, the same approach used for the Crucible Seltzer and the Toast.
- In-game checklist:
  1. Holding a Crucible Seltzer in third person, standing still: two or three tiny pale-gold bubbles rise slowly inside the fluid and fade at its surface.
  2. Walking with it: the bubbles stay with the glass and do not trail behind.
  3. First person: the Fizz is visible in the held flute.
  4. Placed on a surface: the Fizz shows in the placed flute, inside the fluid.
  5. Toasting and drinking: the Fizz continues; a few stray bubbles are acceptable.
  6. Looking through the glass from each side: bubbles are not hidden by, or drawn wrongly against, the see-through faces.
  7. Dropped on the ground: no Fizz.
  8. Berry Punch and one stemmed Drink: no Fizz.
  9. The client log has no validation failures for the mod.
- Bubble size, count, speed and tint are judgement calls for Mertie in steps 1 to 4; expect a round of adjustment.

## Out of Scope

- The Fizz on any other Drink.
- A hand-drawn or square bubble image. It is a possible follow-up if the round bubble looks out of place.
- Keeping bubbles strictly inside the glass when it tips or moves fast.
- Bubbles that rise along the glass instead of toward the sky.
- Any sound, buff or gameplay effect.
- Fizz on loose items dropped on the ground.
- A popping or splashing effect at the fluid's surface.

## Further Notes

- Vocabulary is in the repo's `GLOSSARY.md`: Drink, Fizz, Mixology Bar, Toast.
- The flute's model and texture are edited by Mertie in Blockbench and re-imported from the shared models folder. A fresh export drops the see-through flags, and can change the fluid box's size, which would need the spawner's area resized to match.

## Comments

- 2026-12-30: In game, bubbles one texture pixel across were too small to read through the glass and fluid. Mertie asked for bigger; they are now about two pixels across. This replaces user story 4's "about one texture pixel".
- 2026-12-30: Built and tuned in game, then removed at Mertie's request: the bubbles did not add to the design. What was learned, in case it is tried again: a particle effect attaches at the centre of the targeted box; held-item particles need their colour set on the item or they draw black; and the fluid's texture is 80% opaque, which hides most of anything drawn inside it.
