# Crucible Seltzer and the Toast

Status: ready-for-agent

## Problem Statement

Mertie's Mixology has six Drinks, and all of them are everyday refreshments: craft one, drink it, get the buffs. There is nothing for a special occasion, and nothing a group of players can do with a Drink together. A player at a celebration can only stand there holding a glass or drink it.

## Solution

Add a seventh Drink, the Crucible Seltzer, served in a champagne flute and crafted at the Mixology Bar from one Fire Essence and one Life Essence. It is a special-occasion Drink: Rare, and never sold by the Bartender.

Add the Toast: while holding a Drink that supports it, the player holds left-click to raise the Drink high, and lowers it on release. The Toast is a gesture only. The Crucible Seltzer and Berry Punch support it in this release.

## User Stories

1. As a player, I want to craft a Crucible Seltzer at the Mixology Bar, so that I have a Drink for special occasions.
2. As a player, I want the Crucible Seltzer to appear in the Mixology Bar's Drinks category, so that I find it where the other Drinks are.
3. As a player, I want the recipe to cost one Fire Essence and one Life Essence, so that the Drink's fiery name matches what goes into it.
4. As a player, I want the Crucible Seltzer to look like a champagne flute in my hand, so that it reads as a celebration Drink at a glance.
5. As a player, I want the Crucible Seltzer to look like a champagne flute when placed in the world, so that I can set a table with it.
6. As a player, I want the item to be named "Crucible Seltzer", so that I can recognise it in my inventory.
7. As a player, I want the tooltip to read "This dazzles with the embers of a dream from yesteryear. Raise it high before the sparks fizzle out.", so that the Drink has character and hints at the Toast.
8. As a player, I want the Crucible Seltzer to show as Rare, so that it stands apart from the Uncommon everyday Drinks.
9. As a player, I want Crucible Seltzers to stack to 16, so that I can carry enough for a party.
10. As a player, I want an inventory icon for the Crucible Seltzer, so that it is not a blank slot.
11. As a player, I want to drink the Crucible Seltzer by holding right-click, so that it works like every other Drink.
12. As a player, I want drinking it to heal me instantly, so that it is worth drinking.
13. As a player, I want drinking it to make me Stimulated, so that it restores stamina like the other Drinks.
14. As a player, I want drinking it to make me Intoxicated, so that it carries the same cost as the other Drinks.
15. As a player, I want the tooltip to list those three effects, so that I know what drinking it does.
16. As a player, I want the buffs not to stack when I drink a Seltzer after another Drink, so that it follows the existing rule.
17. As a player, I want to carry the Crucible Seltzer with the stemmed-glass carrying pose, so that it sits naturally in my hand while I walk, run and crouch.
18. As a player, I want to hold left-click to Toast with a Crucible Seltzer, so that I can raise my glass at a celebration.
19. As a player, I want the Toast to last as long as I hold the button, so that I control how long my glass is raised.
20. As a player, I want the Drink to lower when I release the button, so that the Toast ends cleanly.
21. As a player, I want the Toast to end if I switch to another hotbar item, so that I am never stuck in the pose.
22. As a player, I want the Toast to raise the Drink forward and up to a little above head height, so that it looks like a real toast and not like handing something over.
23. As a player, I want other players to see my Toast, so that we can raise our glasses together.
24. As a player, I want to see my own raised arm in first person, so that I know the Toast is happening.
25. As a player, I want the Toast to keep my Drink, so that I can Toast as often as I like and still drink it afterwards.
26. As a player, I want the Toast to give no buff, sound or particles, so that it is a pure gesture.
27. As a player, I want to Toast with a Berry Punch as well, so that solo-cup parties get the same gesture.
28. As a player, I want the same Toast pose with the solo cup as with the flute, so that mixed groups look consistent.
29. As a player, I want Berry Punch to still be drunk with right-click, so that nothing I already know changes.
30. As a player, I want the other five Drinks to behave exactly as before, so that this release does not disturb them.
31. As a player, I accept that I cannot punch while holding a Crucible Seltzer or Berry Punch, so that left-click can be the Toast.
32. As a server owner, I want the Bartender's stock and prices unchanged, so that the Crucible Seltzer stays a crafted, special-occasion Drink.
33. As a server owner, I want the mod to stay JSON-driven with no new plugin code, so that it keeps surviving game updates cheaply.
34. As a server owner, I want this released as 0.6.0 with a changelog entry, so that I can tell which build has the Toast.

## Implementation Decisions

- **New Drink item.** The Crucible Seltzer is a new item with the id `Crucible_Seltzer`, built the same way as the existing Drinks: the food template as parent, the shared drink interactions, and the three shared effects (instant heal, Stimulated, Intoxicated) with their existing tooltip keys.
- **Recipe.** One `Ingredient_Fire_Essence` and one `Ingredient_Life_Essence`, with a bench requirement on the Mixology Bar's Drinks category. Both ingredients are base-game items, confirmed present in game version 0.8.0.
- **Model.** The champagne flute model and its 32×32 texture are copied from the shared models folder into the mod's own assets. The texture is partly see-through, so the item uses the same transparency settings as Berry Punch.
- **Item properties.** Rare quality, max stack 16, consumable, in the foods category.
- **Carrying pose.** The Crucible Seltzer uses the existing stemmed-glass player animation set; Berry Punch keeps its solo-cup set.
- **The Toast is a held interaction.** It follows the holiday popper's offer: a wielding-type interaction that plays a looping item animation while held, clears the animation on finish, and finishes if the held item changes. It is bound to the item's primary (left-click) interaction. Drinking stays on the secondary interaction inherited from the food template.
- **One shared Toast.** A single Toast interaction is defined once and referenced by both the Crucible Seltzer and Berry Punch.
- **Toast animation.** A new looping pose, in third person (standing and moving) and first person, with the arm extended forward and up and the Drink a little above head height. It is added as a `Toast` entry to both player animation sets that need it (stemmed glass and solo cup). The existing drink-animation build script is the place to generate it if the pose is derived from an existing one.
- **Icon.** The item points at a generated-icon path and carries icon framing copied from the Aethereal Rosé as a starting point. The icon image itself is produced by Mertie in the asset editor, not by the implementer.
- **Bartender untouched.** No entry in the shop stock or price lists.
- **No plugin code.** Everything is assets.
- **Release.** Version becomes 0.6.0, with a changelog entry covering the new Drink and the Toast. Work happens on the `dev` branch.
- **Open risk, to be settled in-game first.** The popper proves the held interaction on the secondary button only. Whether it behaves the same on the primary button, and whether it suppresses the default punch, is unverified. If it does not work, stop and return to Mertie; do not swap the buttons or add plugin code without asking.

## Testing Decisions

- A good test here checks what a player sees and can do, not how the assets are arranged.
- The mod has no automated tests and none are added. The two seams are the Gradle build, which must pass, and an in-game checklist run on the dev server, as was done for earlier Drinks.
- In-game checklist:
  1. The Mixology Bar's Drinks category lists the Crucible Seltzer with the correct name, description, Rare colour and the three effect lines.
  2. Crafting it consumes one Fire Essence and one Life Essence and yields one Crucible Seltzer.
  3. In hand and placed in the world it shows the champagne flute, with see-through parts rendering correctly.
  4. Holding right-click drinks it and applies heal, Stimulated and Intoxicated; a second Drink does not stack the buffs.
  5. Holding left-click raises the Toast; releasing lowers it; switching hotbar slot ends it; the Drink is not used up.
  6. The Toast looks right in first person and in third person, standing and walking.
  7. Steps 5 and 6 repeated with a Berry Punch, and Berry Punch still drinks on right-click.
  8. One of the other five Drinks still drinks normally and still punches on left-click.
  9. The Bartender's shop does not offer the Crucible Seltzer.
- The Toast's height is a judgement call for Mertie in step 6; expect a round of adjustment.

## Out of Scope

- The Toast on the other five Drinks. They get it when they are remodelled.
- Remodelling any existing Drink.
- Any sound, particle, buff or clinking-glasses behaviour on the Toast.
- A fire-themed effect for the Crucible Seltzer.
- Selling the Crucible Seltzer through the Bartender.
- An automated asset check.

## Further Notes

- The model was first referred to as `mm_wine_flute`; the actual file is `mm_champagne_flute`.
- Vocabulary is in the repo's `GLOSSARY.md`: Drink, Mixology Bar, Toast.
- The Aethereal Rosé currently has an empty bench requirement, so it cannot be crafted at the Mixology Bar. That looks unintended but is not part of this spec.
