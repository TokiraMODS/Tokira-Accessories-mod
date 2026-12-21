# Tokira Accessories — Fabric 26.3

A small Fabric mod that adds four wearable neck accessories with real low-poly 3D meshes:

- Midnight Choker
- Rose Choker
- Obsidian Spiked Collar
- Celestial Collar

Right-click an accessory in your hand to wear it. Right-click the same one to take it off, or right-click a different one to swap; in survival the previous accessory is returned to your inventory (or dropped if it is full). The worn item is saved on the player and synchronized to tracking clients, so it renders on other players too. The client render layer draws the OBJ mesh around the neck and remains visible in third-person/F5.

## Try the models without launching Minecraft

Run `npm install` then `npm run dev` from the repository root. The interactive browser viewer is a separate Three.js preview at the Vite URL; it shows a blocky player head, visible neck and shoulders, lets you orbit the model, switch accessories and skin tone, and download the currently selected OBJ/MTL pair.

## Build / install

- Minecraft Java Edition **26.3**
- Fabric Loader **0.20.1 or newer**
- Fabric API **0.170.0+26.3 or a compatible 26.3 build**
- Java **25 or newer**

Build with `./gradlew build`. Install the remapped (non-`-dev`, non-`-sources`) JAR from `build/libs/` together with Fabric API in the instance's `mods` folder. The GitHub Actions artifact contains the JAR outputs from that folder.

Items are in the Tokira Accessories creative tab and have shapeless crafting recipes. The OBJ meshes and their matching MTL material files live in `src/main/resources/assets/tokira_accessories/models/neckwear/`; both the in-game renderer and the browser preview read those same model assets.

## Development note

The mod targets Minecraft 26.3's unobfuscated Mojang class names and Java 25 toolchain. This sandbox has no local Java/Gradle runtime, so the Gradle build is wired to GitHub Actions; compile and runtime integration still need validation in a 26.3 Fabric client.
