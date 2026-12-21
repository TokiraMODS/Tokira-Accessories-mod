# Tokira Accessories — Fabric 26.3

Adds four original wearable neck accessories and four matching O-ring upgrades, all with low-poly 3D meshes:

- Midnight Choker, Rose Choker, Obsidian Spiked Collar, and Celestial Collar
- A wearable O-ring version of each collar
- A craftable O-Ring component

Craft an O-Ring from four iron nuggets, then combine it shapelessly with any of the four original collars to make that collar's O-ring version. Right-click a wearable neck accessory to equip it. Right-click the same one to remove it, or a different one to swap; in survival, the previous accessory returns to your inventory (or drops if full). The worn item is saved on the player and synchronized to tracking clients. The client render layer draws each matching OBJ mesh around the neck in third-person/F5.

## Try the models without launching Minecraft

Run `npm install` then `npm run dev` from the repository root. The separate Three.js preview has all eight wearable styles, with orbit controls, skin-tone swatches, and a download for the selected OBJ/MTL pair.

## Build / install

- Minecraft Java Edition **26.3**
- Fabric Loader **0.20.1 or newer**
- Fabric API **0.170.0+26.3 or a compatible 26.3 build**
- Java **25 or newer**

Build with `./gradlew build`. Install the remapped (non-`-dev`, non-`-sources`) JAR from `build/libs/` together with Fabric API in the instance's `mods` folder. The GitHub Actions artifact contains the JAR outputs from that folder.

Wearables and the O-Ring component are in the Tokira Accessories creative tab. Shapeless recipes craft the O-Ring and each of its four collar upgrades. The OBJ meshes and matching MTL materials live in `src/main/resources/assets/tokira_accessories/models/neckwear/`; the in-game renderer and browser preview use those same files.

## Development note

The mod targets Minecraft 26.3's Mojang class names and Java 25. GitHub Actions runs the Gradle build; this workspace cannot launch Minecraft, so in-game rendering still needs a client-side play test.
