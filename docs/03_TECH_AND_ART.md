# The Long Autumn: technical and art plan

## Target

Windows 11, RTX 3060 Ti (8 GB), 32 GB RAM, 1920x1080 at 30 to 45 fps with everything on. Presets run from Low to **Extreme**, which is the default on this class of card, with dynamic resolution as a safety net.

This is built on a machine with no graphics card. Frames are rendered there in software to check how the game *looks*. How *fast* it runs is budgeted from known costs, not measured, until it runs on the real card. The game therefore ships with a built-in benchmark and an automatic preset picker.

## Engine

**Godot 4.8, Forward+ renderer, Vulkan.** Chosen over a pure Rust engine because animation blending, interface, audio buses, navigation and cinematics all arrive mature, so effort goes into the game itself. Windows builds export directly from Linux and are smoke-tested under Wine before delivery.

### Rendering features in use

* SDFGI global illumination, screen-space reflections, SSAO and SSIL
* Volumetric fog with per-region fog volumes and light shafts
* Four-cascade sun shadows, contact shadows, soft area lights in interiors
* Temporal anti-aliasing with FSR 2 upscaling available
* AgX tone mapping, per-region colour grading, bloom, automatic exposure
* Depth of field in cutscenes and conversations, vignette, film grain, chromatic edge on heavy hits
* **Painterly post pass:** an edge-preserving brush filter at adjustable strength, so photographic materials and stylised kits read as one painting
* GPU particles, mesh trails, decals, heat distortion, god rays

### World rendering

* Terrain from eroded heightmaps drawn as shared grid patches displaced on the GPU, three detail levels, height-blended painterly materials, triplanar cliffs, wetness and snow as global controls
* Dense instanced grass and flowers that bend around characters and lie down in wind
* Tree canopies with spherical normals and translucency for the soft painted look
* Water with depth colour, refraction, foam and ripples
* Small life (`src/world/critters.gd`): hens, crows, a wren, butterflies, bees and geese. Each kind is one mesh drawn many times and posed by its shader; crows choose among perches measured on the real models, and what lives where changes with the season
* One global **season dial** per region drives sun, sky, fog, leaf fall, snow cover and grading, which is how freeing a region changes it live

## Art direction

**One sentence:** a gouache painting of a year that forgot to end.

* Silhouette first, then colour, then detail. Every region has one dominant hue and one accent.
* Amberwold: ochre and vermilion against slate. The Waiting: cobalt and silver against candle gold. The Overbloom: sick green and magenta. The Glassnoon: white gold and teal glass, then violet sunset. The Stillwater: ash and one lantern.
* Fae work is grown, not built: leaf-shaped plates, ribbed arches, gold that behaves like sap.

### Where the art comes from

| Need | Source |
|---|---|
| Villages, props, nature | Quaternius MegaKits (CC0), re-lit and re-shaded |
| Materials, some props and rocks | Poly Haven and ambientCG (CC0), run through a painterly filter |
| People | MakeHuman/MPFB bodies and faces with expression and lip-sync shapes, dressed in custom outfits modelled by script in Blender |
| Creatures, small animals and bosses | Original, sculpted by Python scripts (`tools/creatures`, `tools/models/life.py`) |
| Fae, ice, sun and grave architecture, weapons | Original, modelled by Python scripts (`tools/models`) |
| Movement | About 190 CC0 clips (Quaternius, KayKit) retargeted to one skeleton, plus original keyframed attacks |
| Storybook paintings | Generated locally with an open-weight image model |
| Voices | Generated locally with an open-weight speech model, one designed voice per character, checked line by line with speech recognition |
| Music and sound | CC0 and CC-BY libraries, plus sounds synthesised by script |

The repository is public, so **only assets whose licences allow redistribution go in**. Every one is listed in `docs/CREDITS.md` and in the in-game credits.

## Code layout

```
project.godot
src/core/       game state, saving, settings, events, data tables, audio director
src/actors/     shared actor body, hero, companion, enemies, bosses, townsfolk
src/combat/     damage, hitboxes, projectiles, weapons, abilities, statuses
src/world/      regions, terrain, scattering, water, weather, dungeons, interactables
src/story/      quests, dialogue, cutscene director, script data
src/ui/         HUD, menus, map, journal, crafting, theme
shaders/        terrain, foliage, water, sky, character, effects, post
data/           items, abilities, enemies, quests, dialogue, regions
assets/         game-ready models, textures, audio, fonts
tools/          Blender, Python and voice scripts that build the assets
tests/          headless logic tests and the automatic playthrough
docs/           this plan, story bible, credits
```

## How it is checked

* **Logic tests**, headless: damage, loot, skills, crafting, saving, every quest step.
* **Data tests**: every quest, line, item and region reference resolves, and every spoken line has a voice file.
* **Small tests** of single systems: side stories, the animals, cloth against legs, camera lenses, random input for minutes on end. `tests/pad.tscn` plays the menus, the map and photo mode with a controller only, `tests/stone.tscn` checks the gravestone, and `tests/ui.tscn` with `reach` in place of the output folder walks every page with the controller's cross and names each button it cannot get to.
* **The walkthrough bot** plays the main story from the first grave to each of the three endings.
* **Screenshots** of every region, character, creature and menu, reviewed by eye.
* **Voices** transcribed back to text and compared with the script.
* **The real Windows build** booted under Wine before it ships.

## Order of work

1. Core: project, hero, camera, terrain, light
2. Character, animation and creature pipelines
3. Combat, abilities, enemies, companion
4. Items, skills, crafting, saving, interface
5. Story: script, voices, dialogue, cutscenes, quests
6. All regions, dungeons and bosses
7. Sanctuary, secrets, endgame
8. Music, sound, polish, performance
9. Test, export, deliver

## Speed

The target is a steady 30 to 45 frames a second or better at 1920x1080 on an RTX 3060 Ti with every effect on. "Automatic" picture size watches the time per frame and trades drawing size (with FSR 2) for speed only when it has to.

`tests/bench.tscn` measures any region: `godot --path . tests/bench.tscn -- --test --region amberwold --mark harrowdene --do look,road,fight,still` prints the time per frame, the calls and the triangles; `--each 1` switches every part of the picture off in turn to show what it costs.

What keeps the work down:

* Grass is one shared field that follows the eye, planted in squares; only squares in view are drawn (`Region.Slabs`).
* Trees, bushes and rocks have three detail levels that dissolve into each other. Trees cast the shadow of a simpler level, one level at a time.
* Lamps use the cheap kind of shadow and fade out with distance.
* Everyone who may turn up in a region is drawn once behind the loading picture (`Main.rehearse`), and shaders are compiled into the build, so first appearances do not stutter.
