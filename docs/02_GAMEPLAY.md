# The Long Autumn: gameplay design

## Pillars

1. **Combat that sings.** Two weapons, spells, launchers, juggles, parries, no loading the fun behind level twenty.
2. **A world stopped mid-breath.** Every region is one frozen moment, and freeing it visibly changes it.
3. **Endings are a kindness.** Killing, digging, burying and saying goodbye are all mechanics, and all mean something.
4. **Every corner pays.** If you go and look, there is something there.

## Controls (keyboard and mouse first)

| Action | Keyboard and mouse | Controller |
|---|---|---|
| Move / camera | WASD / mouse | Left / right stick |
| Primary weapon (hold to charge) | Left mouse | X |
| Secondary weapon (hold to charge or aim) | Right mouse | Y |
| Dodge (tap), sprint (hold) | Left Shift | B |
| Jump | Space | A |
| Guard (tap in time to parry) | Left Ctrl or Mouse 4 | LB |
| Abilities 1 to 4 | 1 2 3 4 | RB + face buttons |
| Reaping Hour | R | LT + RT |
| Interact | E | A (context) |
| Healing draught / breath draught | Q / X | D-pad up / down |
| Gravesight | V | D-pad left |
| Lock on / switch target | Middle mouse or Tab / wheel | R3 / right stick |
| Inventory, skills, journal, map, codex | I K J M L | View button |

Everything is rebindable. Prompts switch automatically with the last device used.

## Combat

**Weapons.** Six families. Any two can be equipped and swapped mid-combo by pressing the other button.

| Family | Path | Feel | Hold attack |
|---|---|---|---|
| Longsword | Might | Balanced four-hit chain | Rising launcher |
| Gravespade and greatblades | Might | Slow, huge, breaks guard | Ground-splitting slam |
| Sickles | Finesse | Fast five-hit chain, bleeds | Spinning flurry |
| Bow | Finesse | Quick three-shot volley | Piercing shot |
| Staff | Sorcery | Sweeping elemental arcs | Burst around you |
| Harvest rings | Sorcery | Thrown rings that curve and return | Orbiting storm |

**Shared rules**

* Every attack has a wind-up, an active window, a recovery and a cancel point. Dodges cancel recovery. Abilities cancel attacks.
* Attacks magnetise softly towards the target you are facing, so free aim feels generous.
* **Launch and juggle.** Launched enemies stay up while you keep hitting them, with diminishing height.
* **Parry.** Guard within a short window before impact: the attacker staggers, time dips, and your next hit is a guaranteed critical.
* **Perfect dodge.** Evade at the last instant for a brief slow and a burst of Toll.
* **Poise.** Bigger enemies ignore flinches until their poise breaks, then they are open for an execution.
* **Hit-stop, camera kick, directional blood-leaves and layered impact sound** on every connect.

**Statuses:** Burning (damage over time, panics beasts), Chilled then Frozen (shatter bonus), Shocked (chains, interrupts), Rot (saps healing and armour), Bleeding (stacks, moves faster when they move), Staggered.

**The Reaping Hour.** Kills, parries and long combos fill the **Toll**. Spend a full bar and the world slows, the scythe comes out, and everything near you becomes mortal in a hurry. End on a weakened enemy to perform a **Final Rite**, a close-up finisher whose timing presses multiply the experience of everything reaped.

**Companion.** Wren shoots, marks weak points, throws smoke when you are in trouble, picks you up once per fight, and never blocks a doorway.

## Growth

Level cap 30, or 50 in New Game Plus. Each level: three ability points. Every second level: one trade point.

**How fast a hero grows.** `tools/balance/levels.py` counts every encounter, chest, stone, rite and errand in the finished world. Somebody who only follows the tale meets the Queen at about level 18, a curious player at 23, somebody who leaves no stone unturned at 29. Steps of the main tale teach by the level the place expects, so those who are behind catch up. A foe is never more than two levels above the hero (four for optional great foes; the three endgame foes keep their full strength).

**How long fights last.** `tests/duel.gd` lets a test player of ordinary skill (it dodges 55% of what is coming) fight anything at any level. It never rests between blows, so a person takes about half as long again.

| | Test player | Blows taken |
|---|---|---|
| Three or four ordinary foes | 8 to 16 s | 3 to 8 |
| Ogres, trolls, giants | 8 to 12 s | 1 to 5 |
| Lords of an Hour | 45 to 65 s | 1 to 2 lives, 0 to 3 draughts |
| The Queen | 55 to 80 s | 1 to 3 lives |
| Endgame foes | 60 to 85 s | 2 to 4 lives |

The six weapon families lie within a quarter of each other. Great foes lose their balance only every twenty seconds or so of steady blows, and each time it takes more. Trained soldiers take three or four blows in a row before they set their teeth and answer; a launch or a heavy blow still gets through.

### Three paths, freely mixed

| Might | Finesse | Sorcery |
|---|---|---|
| **Harrow**: a splitting shockwave that throws enemies up | **Leafstep**: dash through enemies, leaving cutting leaves | **Emberbrand**: brand a target, then detonate it |
| **Sexton's Hook**: chain an enemy and haul it to you | **Fan of Thorns**: a cone of thrown blades | **Rimeshard**: a line of ice that freezes |
| **Ironwake**: a shoulder charge that ploughs a crowd | **Snare**: a root trap that detonates | **Stormcall**: lightning that leaps between foes |
| **Bellow**: stagger all nearby, harden yourself | **Rain of Quills**: a volley from above | **Mourning Ward**: a shell that absorbs, then bursts |
| **Cairnfall**: leap and land like a tomb | **Thousand Cuts**: vanish and strike everything | **Last Light**: call down a star |

Each path also has eight passives, for example *Unburied* (once every two minutes, refuse to die), *Momentum* (long combos hit harder) and *Echo* (spells may cast twice).

### Callings (classes)

Your mix of points unlocks **Callings**, each with three ranks. Switch whenever you qualify. Reset points at the chapel.

| Calling | Mix | Signature |
|---|---|---|
| **Warden** | Might | Parries heal, heavy hits quake |
| **Nightjar** | Finesse | Criticals refund dodges, the first hit from behind is lethal |
| **Magus** | Sorcery | Every fourth spell is free and doubled |
| **Reaver** | Might + Finesse | Bleeding enemies feed your health |
| **Spellblade** | Might + Sorcery | Weapon hits carry the last element you cast |
| **Shadowmage** | Finesse + Sorcery | Dodge becomes a blink that leaves a detonating shade |
| **Sexton** | All three | The Reaping Hour lasts longer and fills faster |

### Trades

Smithing, Stillcraft (potions), Gemcraft, Gravecraft (finds dig spots and secrets, better rites) and Persuasion. Five ranks each.

## Gear

* **Ten slots:** two weapons, head, chest, hands, legs, feet, two rings, amulet.
* **Rarity:** Common, Fine, Rare, **Storied** (hand-written uniques with a line of history) and **Regalia** (sets).
* **Affixes** roll from over twenty kinds, scaled to level.
* **Five sets:** the Gravedigger's Due, the Huntsman, the Winter Court, the Everbloom, the Noon. Two, three and five piece bonuses that change how you play.
* Armour is visible on Hollis in play, in menus and in cutscenes.

## Crafting

* **Smithing.** Salvage gear into scrap, hardwood, leather, filigree, court-gold and soul amber. Forge by choosing a head, a grip and a charm. Temper finished items up to +5.
* **Gemcraft.** Ten gem kinds in four tiers. Fuse three into one better. Sockets on any piece of gear, each gem doing something different in weapons, armour and jewellery.
* **Stillcraft.** Ten reagents gathered in the world, twelve potions, discovered by recipe or by experiment.

## Ashgrove, the sanctuary

Your family's burial ground, ruined in the prologue. Eight restorations, each needing materials and often a person you rescued. Every one changes the place you can walk around in.

| Restoration | Gives |
|---|---|
| **Lychgate** | Travel to every discovered waystone |
| **Forge** (Brannoc) | Smithing and tempering |
| **Chapel** (Odile) | Resets, blessings, Death's conversation |
| **Stillroom** (Nettle) | Potions |
| **Library** (Finch) | Gemcraft, codex rewards |
| **Garden** | Reagents that grow while you travel |
| **Trophy hall** | A relic from each great foe, each a permanent bonus |
| **Toll Ring** (Isaura) | The arena |

**The graveyard fills up.** Each Last Rite adds a headstone with the epitaph you chose, and that choice is a small permanent boon.

**His own stone fills up too.** Hollis cut the first three lines of his gravestone himself. Thirty-nine more are waiting to be earned, in a hand nobody has ever seen at work: for the kings he let go, the times he died and got up again, the hens he frightened. It is the game's list of deeds, and the credits end by reading it out.

## Things to find and fight

**Foes**

* *Everywhere:* Lingerers (husks, soldiers, archers, brutes), wisps
* *Amberwold:* husklings and their shamans, russet hounds, rootboars, bark ogres, the Gilded (sentinel, duellist, archer, enchanter)
* *The Waiting:* rimebound courtiers, frost hounds, ice wraiths, glacier trolls
* *The Overbloom:* sporelings, mawflowers, loomspiders, rot brutes
* *The Glassnoon:* noon legionaries, glass scarabs, sand wyrms, sun acolytes
* *Beyond:* the Unsent, cairn golems, the Gilded elite

**Great foes:** Ser Lucan, Hern, Orrin, Maelis, Halcyon, Ysmere, plus a guardian in every region and three superbosses: *the Unpaid Toll*, *Grandmother Moth* and *the First Grave*.

## After the credits

* **The Toll Ring:** fifteen waves with rule-changing omens, then endless.
* **Four difficulties:** Storybook, Wayfarer, Harrowed, Unburied. Change any time.
* **New Game Plus:** keep your build and gear, meet remixed foes, higher level cap.

## Teaching the player

The prologue teaches by doing, one idea at a time, in the world and in character. Prompts appear when first relevant, in whichever input device is in use, and never again once performed. A **Lessons** page in the codex keeps every one of them.

The codex is a living document: entries on people, places and the year gain new paragraphs as their stories move on (39 of them), an unread one carries a small gold dot, and each of the three endings adds a page of its own. The line under a country's name changes once its Hour has come home.

## Comfort

Subtitles with speaker names and size options, colour-vision filters, camera shake and hit-stop sliders, hold-or-toggle choices, full rebinding, and a frame limiter with 30, 40, 45, 60 and uncapped options.
