# The Long Autumn

*Nothing has died in three hundred years. And then, of all people, you.*

A single-player, third-person fantasy action RPG for Windows 11. You are Hollis Ashgrove, tenth and last of a line of gravediggers, in a realm where the seasons have stopped and nothing is allowed to end. Then you die, Death turns out to be rather overworked, and you are sent back to finish the job.

| | |
|---|---|
| ![The square of Harrowdene in the Amberwold](docs/pictures/amberwold.jpg) | ![The way to the Cradle in the Overbloom](docs/pictures/overbloom.jpg) |
| ![The gate of the Waiting](docs/pictures/waiting.jpg) | ![The palace of the Glassnoon](docs/pictures/glassnoon.jpg) |
| ![Hern, the Hollow Hart](docs/pictures/hern.jpg) | ![Ysmere, the Queen of Autumn](docs/pictures/ysmere.jpg) |

* **Combat** with six weapon families, any two at once, mixed with abilities from three freely combinable paths. Launch, juggle, parry, dodge, and end a fight with the Reaping Hour and a Last Rite.
* **Five regions**, each frozen in one moment of the year, six dungeons, and seasons that visibly start again when you free them.
* **A fully voiced story** with cutscenes, a companion with a mind of her own, eleven side stories and three endings.
* **Gear, gems, crafting and brewing**, twelve callings (classes), a ruined home that you rebuild, three hidden bosses, a wave arena and New Game Plus.

## Play it

You need Windows 10 or 11 (64-bit) and a graphics card with Vulkan support. It was designed around an RTX 3060 Ti with 32 GB of memory at 1920x1080. Nothing has to be installed or compiled.

### With git

```bash
git clone --depth 1 --branch claude/eager-gates-886c5w https://github.com/kagalive85/ClaudeFlaghipARPG.git
```

That is about 2 GB, because everything the game is made of comes with it. If you only want to play, these three commands fetch half of that:

```bash
git clone --depth 1 --filter=blob:none --sparse --branch claude/eager-gates-886c5w https://github.com/kagalive85/ClaudeFlaghipARPG.git
```

```bash
cd ClaudeFlaghipARPG
```

```bash
git sparse-checkout set game
```

Either way, open the folder that appears and double-click **`Play The Long Autumn.bat`**. The first time, it unpacks the game from the `game` folder into `TheLongAutumn` next to it (about a minute), checks every file and starts it. After that it simply starts the game.

### Without git

On the repository page choose the branch `claude/eager-gates-886c5w`, then **Code → Download ZIP**, unpack it, and double-click **`Play The Long Autumn.bat`**.

### By hand

Select all the zip files in the `game` folder and extract them into one empty folder. Start `TheLongAutumn.exe`. The `content` folder has to stay beside it.

### If Windows objects

The program is not signed with a paid certificate, so Windows may show "Windows protected your PC". Choose **More info → Run anyway**.

## First steps

The first launch prepares graphics for your card, which can take a minute. The game starts on **Extreme** and adapts its own render size so that it stays above about 30 frames a second, so there is nothing you have to set. If you would rather have fixed settings, open **Settings → Picture** in a running game and press **Measure this machine and choose for me**: it tries each level for a few seconds and keeps the best one above 40 frames a second. The game was built on a machine without a graphics card, so its real speed on yours has not been measured.

| Action | Keyboard and mouse | Controller |
|---|---|---|
| Move, look | WASD, mouse | Sticks |
| First weapon (hold to charge) | Left button | X |
| Second weapon (hold to charge or aim) | Right button | Y |
| Dodge (tap), sprint (hold) | Shift | B |
| Jump | Space | A |
| Guard, parry if timed well | Ctrl or mouse 4 | LB |
| Abilities | 1 2 3 4 | RB + X Y B A |
| The Reaping Hour, when the Toll is full | R | LT + RT |
| Interact | E | A |
| Healing draught, breath draught | Q, X | D-pad up, down |
| Gravesight (hidden things, weak points) | V | D-pad left |
| Lantern | F | D-pad right |
| Lock on, next target | Middle button, Tab | R3, right stick |
| Satchel, paths, journal, map, codex | I K J M L | View |
| Photo mode | P | Start, then *Take a picture* |
| Pause; in a scene: tap to pause, hold to skip | Esc | Start |
| Full screen or window | Alt+Enter or F11 | |

Every key can be changed in the settings. Saves are in `%APPDATA%\TheLongAutumn`.

## If something is wrong

* **It does not start, or the screen stays black:** update the graphics driver first. If that does not help, start it once with `TheLongAutumn.exe --rendering-driver d3d12`.
* **It is slow:** Settings → Picture. Leave *Render size* on *Automatic*, set *Frame limit* to 30 or 40, and if that is not enough, lower *Quality* by one step.
* **It says files are missing:** run `Play The Long Autumn.bat` again; it repairs the folder.
* Logs are in `%APPDATA%\TheLongAutumn\logs`.

## How it is made

The game runs on [Godot 4.8](https://godotengine.org) and is written in GDScript with its own shaders. Characters were assembled in Blender; the creatures, buildings, weapons, landscapes and most props are generated by the Python tools in [`tools`](tools). Voices are synthetic (no real person was imitated), the paintings were made with an image model, and the score is by [Scott Buckley](https://www.scottbuckley.com.au).

* [Story bible](docs/01_STORY.md) (full spoilers)
* [Gameplay design](docs/02_GAMEPLAY.md)
* [Technical and art plan](docs/03_TECH_AND_ART.md)
* [Credits and licences](docs/CREDITS.md): everything in here is free to redistribute under the licences listed there

To open the project, install Godot 4.8, choose *Import* and select `project.godot`. The first import takes several minutes. `tools/build/build.sh` makes the Windows version.
