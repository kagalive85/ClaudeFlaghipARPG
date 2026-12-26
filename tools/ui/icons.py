"""Picks the icons the game uses out of the game-icons.net set (CC BY 3.0) and writes them as white SVG files.
usage: python3 -I tools/ui/icons.py <iconify game-icons icons.json> assets/ui/icons"""
import json, os, sys
D = json.load(open(sys.argv[1]))["icons"]; out = sys.argv[2]; os.makedirs(out, exist_ok=True)
W = {
 # abilities
 "harrow": "earth-crack", "hook": "meat-hook", "ironwake": "charging-bull", "bellow": "shouting sonic-shout", "cairnfall": "quake-stomp", "leafstep": "leaf-swirl", "thorns": "thrown-daggers", "snare": "tree-roots", "quills": "arrow-cluster", "cuts": "crossed-slashes", "ember": "burning-embers", "rime": "ice-spear", "storm": "chain-lightning", "ward": "magic-shield", "star": "falling-star",
 # passives
 "sturdy": "muscle-up strong heart-armor", "edge": "sharp-axe whetstone broadsword", "poise": "weight-crush weight anvil-impact", "bulwark": "shield-reflect roman-shield", "riposte": "shield-bash sword-clash", "momentum": "sword-spin spinning-sword", "quake": "ground-slam boot-stomp earth-spit", "unburied": "raise-zombie hasty-grave",
 "light": "feathered-wing wingfoot", "edge2": "daggers", "keen": "targeting bullseye", "open": "bleeding-wound ragged-wound", "patience": "hourglass sands-of-time", "behind": "backstab", "flurry": "saber-slash quick-slash", "last": "falling-leaf",
 "deep": "meditation lungs", "edge3": "candle-flame", "flow": "waves big-wave", "linger": "burning-dot", "conduct": "power-lightning", "siphon": "drop-weapon drain", "brittle": "shattered-glass cracked-glass", "echo": "echo-ripples",
 # callings
 "warden": "bordered-shield", "nightjar": "hooded-assassin", "magus": "spell-book", "reaver": "bloody-sword", "spellblade": "rune-sword", "shadowmage": "shadow-follower cloak-dagger", "sexton": "grim-reaper scythe",
 # trades
 "smith": "anvil", "still": "cauldron", "gem": "cut-diamond", "grave": "tombstone graveyard", "words": "conversation talk",
 # equipment
 "sword": "broadsword", "great": "two-handed-sword", "sickle": "sickle", "bow": "bow-arrow high-shot bow-string", "staff": "wizard-staff", "ring_w": "chakram", "head": "pilgrim-hat", "chest": "breastplate", "hands": "gauntlet", "legs": "armored-pants", "feet": "leather-boot", "ring": "ring", "amulet": "gem-pendant", "weapon": "crossed-swords", "helm": "crested-helmet",
 # materials, herbs, gems, draughts
 "scrap": "metal-bar ore", "hardwood": "wood-pile log", "leather": "animal-hide", "filigree": "linked-rings", "courtgold": "gold-bar", "soulamber": "amber-mosquito", "stone": "stone-block", "glass": "crystal-shine", "linen": "rolled-cloth", "tooth": "fangs tooth",
 "herb": "herbs-bundle", "emberbloom": "fire-flower", "mourncap": "mushroom-gills", "ironroot": "plant-roots", "honeydew": "honeycomb", "frostfern": "fern snowflake-1", "snowbell": "lotus-flower", "wailvine": "vine-leaf", "glowspore": "spotted-mushroom", "sunthistle": "sunflower", "glasswort": "aquatic-plant dandelion-flower",
 "potion": "round-bottom-flask", "potion_heal": "health-potion", "potion_breath": "water-flask", "gems": "gems",
 # menus and markers
 "bag": "knapsack", "skills": "family-tree", "journal": "quill-ink", "map": "treasure-map", "codex": "secret-book", "settings": "gears", "save": "save", "load": "open-folder", "quit": "exit-door", "coin": "two-coins", "xp": "round-star", "key": "key", "lock": "padlock", "lore": "scroll-unfurled", "letter": "love-letter", "whisper": "standing-stone stone-tower menhir", "dig": "spade", "chestbox": "chest", "waystone": "stone-tower menhir", "shrine": "lantern-flame", "gate": "stone-bridge doorway", "door": "dungeon-gate", "quest": "maple-leaf", "talk": "chat-bubble", "npc": "person", "home": "graveyard", "fire": "campfire", "skull": "skull-crossed-bones death-skull", "death": "death-skull", "crown": "imperial-crown", "trophy": "deer-head trophy", "eye": "eye-target", "heart": "hearts", "breath": "wind-slap", "toll": "ringing-bell", "scythe": "scythe", "lantern": "old-lantern", "wren": "bird-twitter sparrow", "wheel": "ship-wheel", "leaf": "oak-leaf", "snow": "snowflake-1", "flower": "vine-flower", "sun": "sun", "trap": "wolf-trap", "bell": "ringing-bell", "tea": "coffee-pot teapot", "bread": "bread", "knife": "bowie-knife", "hat": "pilgrim-hat", "arena": "arena crossed-swords", "shop": "shop", "dagger": "plain-dagger", "seal": "wax-seal", "hour": "hourglass", "horse": "horse-head", "notes": "musical-notes",
 "rite": "candles", "sight": "third-eye", "book": "open-book", "mouse": "mouse", "check": "check-mark", "star_full": "round-star", "photo": "photo-camera", "sound": "speaker", "screen": "tv", "hand": "hand", "people": "backup three-friends", "place": "castle", "year": "sundial", "page": "papers", "beast": "wolf-head", "lesson": "graduate-cap teacher", "comfort": "heart-beats eye-target", "back": "return-arrow",
 # Ashgrove and the settings pages
 "forge": "anvil-impact anvil", "hammer": "flat-hammer claw-hammer", "chapel": "church", "library": "bookshelf", "garden": "greenhouse", "hall": "trophy-cup trophy", "learn": "book-aura", "skullmark": "horned-skull", "keyboard": "keyboard", "brush": "paint-brush",
 # states
 "burn": "flame", "chill": "frozen-body", "shock": "lightning-trio", "rot": "poison-gas", "bleed": "bleeding-wound droplets", "stagger": "knocked-out-stars", "stoneskin": "stone-block", "swift": "wingfoot", "buff": "upgrade", "guard": "roman-shield", "dodge": "dodging", "reap": "scythe", "up": "upgrade", "parry": "shield-reflect"}
miss = []
for k, names in W.items():
    n = next((x for x in names.split() if x in D), None)
    if n is None: miss.append((k, names)); continue
    open(f"{out}/{k}.svg", "w").write('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 512 512">%s</svg>\n' % D[n]["body"].replace("currentColor", "#fff"))
print(len(W), "icons,", "missing:", miss)
