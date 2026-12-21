import './style.css';
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { MTLLoader } from 'three/addons/loaders/MTLLoader.js';
import { OBJLoader } from 'three/addons/loaders/OBJLoader.js';
import JSZip from 'jszip';

import midnightObjUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/midnight_choker.obj?url';
import midnightMtlUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/midnight_choker.mtl?url';
import roseObjUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/rose_choker.obj?url';
import roseMtlUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/rose_choker.mtl?url';
import obsidianObjUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/obsidian_spiked_collar.obj?url';
import obsidianMtlUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/obsidian_spiked_collar.mtl?url';
import celestialObjUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/celestial_collar.obj?url';
import celestialMtlUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/celestial_collar.mtl?url';
import midnightORingObjUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/midnight_choker_o_ring.obj?url';
import midnightORingMtlUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/midnight_choker_o_ring.mtl?url';
import roseORingObjUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/rose_choker_o_ring.obj?url';
import roseORingMtlUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/rose_choker_o_ring.mtl?url';
import obsidianORingObjUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/obsidian_spiked_collar_o_ring.obj?url';
import obsidianORingMtlUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/obsidian_spiked_collar_o_ring.mtl?url';
import celestialORingObjUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/celestial_collar_o_ring.obj?url';
import celestialORingMtlUrl from '../../src/main/resources/assets/tokira_accessories/models/neckwear/celestial_collar_o_ring.mtl?url';

import midnightIcon from '../../src/main/resources/assets/tokira_accessories/textures/item/midnight_choker.png?url';
import roseIcon from '../../src/main/resources/assets/tokira_accessories/textures/item/rose_choker.png?url';
import obsidianIcon from '../../src/main/resources/assets/tokira_accessories/textures/item/obsidian_spiked_collar.png?url';
import celestialIcon from '../../src/main/resources/assets/tokira_accessories/textures/item/celestial_collar.png?url';
import midnightORingIcon from '../../src/main/resources/assets/tokira_accessories/textures/item/midnight_choker_o_ring.png?url';
import roseORingIcon from '../../src/main/resources/assets/tokira_accessories/textures/item/rose_choker_o_ring.png?url';
import obsidianORingIcon from '../../src/main/resources/assets/tokira_accessories/textures/item/obsidian_spiked_collar_o_ring.png?url';
import celestialORingIcon from '../../src/main/resources/assets/tokira_accessories/textures/item/celestial_collar_o_ring.png?url';
import fabricTextureUrl from '../../src/main/resources/assets/tokira_accessories/textures/models/neckwear/tokira_fabric.png?url';
import leatherTextureUrl from '../../src/main/resources/assets/tokira_accessories/textures/models/neckwear/tokira_leather.png?url';
import metalTextureUrl from '../../src/main/resources/assets/tokira_accessories/textures/models/neckwear/tokira_metal.png?url';
import gemTextureUrl from '../../src/main/resources/assets/tokira_accessories/textures/models/neckwear/tokira_gem.png?url';
import leafTextureUrl from '../../src/main/resources/assets/tokira_accessories/textures/models/neckwear/tokira_leaf.png?url';
import shadowTextureUrl from '../../src/main/resources/assets/tokira_accessories/textures/models/neckwear/tokira_shadow.png?url';

const surfaceTextureUrls = {
  'tokira_fabric.png': fabricTextureUrl,
  'tokira_leather.png': leatherTextureUrl,
  'tokira_metal.png': metalTextureUrl,
  'tokira_gem.png': gemTextureUrl,
  'tokira_leaf.png': leafTextureUrl,
  'tokira_shadow.png': shadowTextureUrl,
};

const accessories = [
  {
    id: 'midnight_choker',
    name: 'Midnight Choker',
    kind: 'VELVET CHOKER',
    formula: 'VELVET · GOLD TRIM · AMETHYST',
    detail: 'A close-fitting velvet band with a tiny dimensional gemstone.',
    objUrl: midnightObjUrl,
    mtlUrl: midnightMtlUrl,
    icon: midnightIcon,
    filename: 'midnight_choker',
  },
  {
    id: 'rose_choker',
    name: 'Rose Choker',
    kind: 'ROSE PETAL CHOKER',
    formula: 'WINE VELVET · ROSE · LEAF DETAIL',
    detail: 'A rose-toned velvet collar finished with sculpted petals and tiny leaves.',
    objUrl: roseObjUrl,
    mtlUrl: roseMtlUrl,
    icon: roseIcon,
    filename: 'rose_choker',
  },
  {
    id: 'obsidian_spiked_collar',
    name: 'Obsidian Spiked Collar',
    kind: 'STUDDED COLLAR',
    formula: 'OBSIDIAN LEATHER · SILVER SPIKES',
    detail: 'A wider dark leather collar with individual metal studs and radial spikes.',
    objUrl: obsidianObjUrl,
    mtlUrl: obsidianMtlUrl,
    icon: obsidianIcon,
    filename: 'obsidian_spiked_collar',
  },
  {
    id: 'celestial_collar',
    name: 'Celestial Collar',
    kind: 'STARLIGHT COLLAR',
    formula: 'MIDNIGHT BLUE · BRASS · STAR PENDANT',
    detail: 'A midnight-blue neckband with small stars and a raised celestial pendant.',
    objUrl: celestialObjUrl,
    mtlUrl: celestialMtlUrl,
    icon: celestialIcon,
    filename: 'celestial_collar',
  },
  {
    id: 'midnight_choker_o_ring',
    name: 'Midnight Choker with O-Ring',
    kind: 'VELVET · O-RING',
    formula: 'VELVET · GOLD TRIM · METAL O-RING',
    detail: 'The Midnight Choker finished with a hollow, dimensional metal O-ring.',
    objUrl: midnightORingObjUrl,
    mtlUrl: midnightORingMtlUrl,
    icon: midnightORingIcon,
    filename: 'midnight_choker_o_ring',
  },
  {
    id: 'rose_choker_o_ring',
    name: 'Rose Choker with O-Ring',
    kind: 'ROSE PETAL · O-RING',
    formula: 'WINE VELVET · ROSE · METAL O-RING',
    detail: 'The sculpted rose choker with a matching metal O-ring beneath the petals.',
    objUrl: roseORingObjUrl,
    mtlUrl: roseORingMtlUrl,
    icon: roseORingIcon,
    filename: 'rose_choker_o_ring',
  },
  {
    id: 'obsidian_spiked_collar_o_ring',
    name: 'Obsidian Spiked Collar with O-Ring',
    kind: 'SPIKED · O-RING',
    formula: 'OBSIDIAN LEATHER · SILVER SPIKES · O-RING',
    detail: 'The spiked obsidian collar with a hollow silver O-ring mounted at the front.',
    objUrl: obsidianORingObjUrl,
    mtlUrl: obsidianORingMtlUrl,
    icon: obsidianORingIcon,
    filename: 'obsidian_spiked_collar_o_ring',
  },
  {
    id: 'celestial_collar_o_ring',
    name: 'Celestial Collar with O-Ring',
    kind: 'STARLIGHT · O-RING',
    formula: 'MIDNIGHT BLUE · BRASS · METAL O-RING',
    detail: 'The celestial collar replaces its hanging star with a hollow, dimensional metal O-ring.',
    objUrl: celestialORingObjUrl,
    mtlUrl: celestialORingMtlUrl,
    icon: celestialORingIcon,
    filename: 'celestial_collar_o_ring',
  },
];

const totalAccessories = String(accessories.length).padStart(2, '0');
const canvas = document.querySelector('#viewer');
const list = document.querySelector('#accessory-list');
const captionName = document.querySelector('#caption-name');
const captionDetail = document.querySelector('#caption-detail');
const materialNote = document.querySelector('#material-note');
const downloadButton = document.querySelector('#download-model');
const toast = document.querySelector('#toast');
const stage = document.querySelector('.canvas-wrap');

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(stage.clientWidth, stage.clientHeight, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();
scene.background = null;
scene.fog = new THREE.FogExp2(0x171b1d, 0.085);

const camera = new THREE.PerspectiveCamera(33, stage.clientWidth / stage.clientHeight, 0.1, 50);
camera.position.set(2.05, 1.93, 3.7);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 1.03, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.enablePan = false;
controls.minDistance = 2.25;
controls.maxDistance = 5.8;
controls.minPolarAngle = 0.48;
controls.maxPolarAngle = 2.35;
controls.rotateSpeed = 0.65;
controls.zoomSpeed = 0.72;

scene.add(new THREE.HemisphereLight(0xe9e8df, 0x444b52, 2.0));
const keyLight = new THREE.DirectionalLight(0xffe5c3, 3.2);
keyLight.position.set(-2.7, 4.7, 3.4);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(1024, 1024);
keyLight.shadow.camera.left = -3;
keyLight.shadow.camera.right = 3;
keyLight.shadow.camera.top = 4;
keyLight.shadow.camera.bottom = -2;
scene.add(keyLight);
const rimLight = new THREE.DirectionalLight(0x91bbd2, 2.1);
rimLight.position.set(2.2, 2.5, -3.6);
scene.add(rimLight);
const fillLight = new THREE.PointLight(0xffd9b3, 0.8, 7);
fillLight.position.set(0.5, 1.8, 2.5);
scene.add(fillLight);

const floor = new THREE.Mesh(
  new THREE.PlaneGeometry(8, 8),
  new THREE.MeshStandardMaterial({ color: 0x171c1e, roughness: 0.96, metalness: 0.02 }),
);
floor.rotation.x = -Math.PI / 2;
floor.position.y = -0.015;
floor.receiveShadow = true;
scene.add(floor);
const grid = new THREE.GridHelper(8, 28, 0x586064, 0x343a3d);
grid.position.y = 0.003;
grid.material.transparent = true;
grid.material.opacity = 0.28;
scene.add(grid);

const player = new THREE.Group();
scene.add(player);
const playerMaterials = {};
const accessoryRoot = new THREE.Group();
player.add(accessoryRoot);
let selectedAccessory = accessories[0];
let currentAccessoryMesh = null;
let facingBack = false;
let activeSkin = '#d19a76';
let toastTimer;
const loadedMeshes = new Map();

function makeMaterial(color, roughness = 0.82, metalness = 0.0) {
  return new THREE.MeshStandardMaterial({ color, roughness, metalness, flatShading: true });
}

function addBox(parent, name, size, position, material, castShadow = true) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(...size), material);
  mesh.name = name;
  mesh.position.set(...position);
  mesh.castShadow = castShadow;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}

function buildPlayer() {
  player.clear();
  playerMaterials.skin = makeMaterial(activeSkin, 0.9);
  playerMaterials.skinDark = makeMaterial(new THREE.Color(activeSkin).multiplyScalar(0.76), 0.94);
  playerMaterials.shirt = makeMaterial('#496c6a', 0.9);
  playerMaterials.shirtLight = makeMaterial('#648786', 0.88);
  playerMaterials.hair = makeMaterial('#342a27', 0.94);
  playerMaterials.hairLight = makeMaterial('#4b3b35', 0.92);
  playerMaterials.eye = makeMaterial('#252120', 0.82);
  playerMaterials.eyeLight = makeMaterial('#f2e9db', 0.65);
  playerMaterials.boot = makeMaterial('#292f35', 0.96);

  // A subtle base keeps the preview recognizably Minecraft-like without distracting from the neck.
  const boots = makeMaterial('#353b3e', 0.94);
  addBox(player, 'upper torso', [0.56, 0.66, 0.31], [0, 0.66, 0], playerMaterials.shirt);
  addBox(player, 'shirt collar', [0.25, 0.12, 0.30], [0, 0.995, 0], playerMaterials.shirtLight);
  addBox(player, 'left shoulder', [0.23, 0.20, 0.31], [-0.235, 0.89, 0], playerMaterials.shirtLight);
  addBox(player, 'right shoulder', [0.23, 0.20, 0.31], [0.235, 0.89, 0], playerMaterials.shirtLight);
  addBox(player, 'left sleeve', [0.17, 0.64, 0.25], [-0.365, 0.65, 0], playerMaterials.shirt);
  addBox(player, 'right sleeve', [0.17, 0.64, 0.25], [0.365, 0.65, 0], playerMaterials.shirt);
  addBox(player, 'left cuff', [0.18, 0.10, 0.26], [-0.365, 0.315, 0], playerMaterials.shirtLight);
  addBox(player, 'right cuff', [0.18, 0.10, 0.26], [0.365, 0.315, 0], playerMaterials.shirtLight);
  addBox(player, 'waist', [0.55, 0.12, 0.32], [0, 0.305, 0], boots);

  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.105, 0.115, 0.28, 8, 1), playerMaterials.skin);
  neck.name = 'visible player neck';
  neck.position.set(0, 1.125, 0);
  neck.castShadow = true;
  neck.receiveShadow = true;
  player.add(neck);
  addBox(player, 'neck shadow', [0.15, 0.10, 0.18], [0, 1.235, 0], playerMaterials.skinDark, false);

  // Minecraft player head: cube, low-poly hair cap, ears, squared nose and pixel eyes.
  addBox(player, 'player head', [0.50, 0.50, 0.50], [0, 1.55, 0], playerMaterials.skin);
  addBox(player, 'hair cap', [0.51, 0.11, 0.51], [0, 1.795, 0], playerMaterials.hair);
  addBox(player, 'hair fringe', [0.36, 0.10, 0.07], [0, 1.675, 0.257], playerMaterials.hairLight);
  addBox(player, 'left side hair', [0.06, 0.25, 0.46], [-0.252, 1.60, 0], playerMaterials.hair);
  addBox(player, 'right side hair', [0.06, 0.25, 0.46], [0.252, 1.60, 0], playerMaterials.hair);
  addBox(player, 'nose', [0.075, 0.10, 0.07], [0, 1.505, 0.282], playerMaterials.skinDark, false);
  addBox(player, 'left eye white', [0.075, 0.05, 0.012], [-0.105, 1.56, 0.255], playerMaterials.eyeLight, false);
  addBox(player, 'right eye white', [0.075, 0.05, 0.012], [0.105, 1.56, 0.255], playerMaterials.eyeLight, false);
  addBox(player, 'left pupil', [0.034, 0.044, 0.014], [-0.095, 1.56, 0.264], playerMaterials.eye, false);
  addBox(player, 'right pupil', [0.034, 0.044, 0.014], [0.115, 1.56, 0.264], playerMaterials.eye, false);
  addBox(player, 'left ear', [0.06, 0.12, 0.12], [-0.275, 1.54, 0.01], playerMaterials.skin);
  addBox(player, 'right ear', [0.06, 0.12, 0.12], [0.275, 1.54, 0.01], playerMaterials.skin);
  player.add(accessoryRoot);
  accessoryRoot.position.set(0, 1.185, 0);
  accessoryRoot.rotation.set(0, 0, 0);
}

function showToast(message) {
  toast.textContent = message;
  toast.classList.add('is-visible');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('is-visible'), 2500);
}

async function loadAccessory(definition) {
  if (loadedMeshes.has(definition.id)) return loadedMeshes.get(definition.id).clone(true);
  const [objText, mtlText] = await Promise.all([
    fetch(definition.objUrl).then((response) => {
      if (!response.ok) throw new Error(`Could not load ${definition.filename}.obj`);
      return response.text();
    }),
    fetch(definition.mtlUrl).then((response) => {
      if (!response.ok) throw new Error(`Could not load ${definition.filename}.mtl`);
      return response.text();
    }),
  ]);
  const resolvedMtlText = mtlText.replace(/^map_Kd\s+(.+)$/gm, (_match, texturePath) => {
    const fileName = texturePath.trim().split(/[\\/]/).pop();
    return `map_Kd ${surfaceTextureUrls[fileName] ?? texturePath.trim()}`;
  });
  const materialCreator = new MTLLoader().parse(resolvedMtlText, '');
  materialCreator.preload();
  for (const material of Object.values(materialCreator.materials)) {
    material.side = THREE.DoubleSide;
    material.shininess = material.name?.includes('metal') || material.name?.includes('trim') ? 75 : 28;
    material.needsUpdate = true;
  }
  const object = new OBJLoader(materialCreator).parse(objText);
  object.name = definition.id;
  object.traverse((child) => {
    if (child.isMesh) {
      child.castShadow = true;
      child.receiveShadow = true;
      if (Array.isArray(child.material)) child.material.forEach((m) => { m.side = THREE.DoubleSide; });
      else child.material.side = THREE.DoubleSide;
    }
  });
  loadedMeshes.set(definition.id, object);
  return object.clone(true);
}

async function setAccessory(definition) {
  selectedAccessory = definition;
  document.querySelectorAll('.accessory-card').forEach((card) => {
    const active = card.dataset.id === definition.id;
    card.classList.toggle('is-active', active);
    card.setAttribute('aria-pressed', String(active));
  });
  captionName.textContent = definition.name;
  captionDetail.textContent = definition.formula;
  materialNote.textContent = definition.detail;
  const index = accessories.indexOf(definition) + 1;
  document.querySelector('.corner-top-right').innerHTML = `0${index} <span>/</span> ${totalAccessories}`;
  downloadButton.disabled = true;
  try {
    const object = await loadAccessory(definition);
    if (selectedAccessory !== definition) return;
    accessoryRoot.clear();
    object.position.set(0, 0, 0);
    object.rotation.set(0, 0, 0);
    object.scale.set(1, 1, 1); // OBJ source coordinates and the game use the same 3D mesh.
    accessoryRoot.add(object);
    currentAccessoryMesh = object;
    downloadButton.disabled = false;
  } catch (error) {
    console.error(error);
    showToast('Model did not load. Refresh the preview to try again.');
    downloadButton.disabled = false;
  }
}

function createAccessoryCards() {
  list.innerHTML = accessories.map((item, index) => `
    <button class="accessory-card${index === 0 ? ' is-active' : ''}" data-id="${item.id}" type="button" aria-pressed="${index === 0}">
      <span class="accessory-thumb"><img src="${item.icon}" alt="" /></span>
      <span class="accessory-info">
        <span class="accessory-title">${item.name}</span>
        <span class="accessory-kind">${item.kind}</span>
      </span>
      <span class="accessory-index">0${index + 1}</span>
    </button>`).join('');
  list.querySelectorAll('.accessory-card').forEach((card) => {
    card.addEventListener('click', () => {
      const item = accessories.find((entry) => entry.id === card.dataset.id);
      if (item) setAccessory(item);
    });
  });
}

async function downloadModelPair() {
  if (!selectedAccessory) return;
  downloadButton.disabled = true;
  const label = downloadButton.querySelector('span');
  label.textContent = 'PACKING MODEL…';
  try {
    const textureFiles = Object.entries(surfaceTextureUrls);
    const [objResponse, mtlResponse, ...textureResponses] = await Promise.all([
      fetch(selectedAccessory.objUrl),
      fetch(selectedAccessory.mtlUrl),
      ...textureFiles.map(([, url]) => fetch(url)),
    ]);
    if (!objResponse.ok || !mtlResponse.ok || textureResponses.some((response) => !response.ok)) {
      throw new Error(`Could not fetch all assets for ${selectedAccessory.filename}`);
    }
    const [obj, mtl, ...textureBlobs] = await Promise.all([
      objResponse.text(),
      mtlResponse.text(),
      ...textureResponses.map((response) => response.blob()),
    ]);
    const zip = new JSZip();
    zip.file(`models/neckwear/${selectedAccessory.filename}.obj`, obj);
    zip.file(`models/neckwear/${selectedAccessory.filename}.mtl`, mtl);
    textureFiles.forEach(([fileName], index) => {
      zip.file(`textures/models/neckwear/${fileName}`, textureBlobs[index]);
    });
    zip.file('MODEL_NOTES.txt', [
      `${selectedAccessory.name} — Tokira Accessories / Minecraft 26.3`,
      'Low-poly OBJ geometry in block-sized units. Local +Y points up; local +Z faces the player front.',
      'Keep the included models/ and textures/ folders intact so the OBJ material paths resolve.',
      'The mesh, material maps, and opacity handling match the files used by the Fabric renderer.',
    ].join('\n'));
    const blob = await zip.generateAsync({ type: 'blob' });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = `${selectedAccessory.filename}-model.zip`;
    anchor.click();
    URL.revokeObjectURL(url);
    showToast(`${selectedAccessory.name} model downloaded.`);
  } catch (error) {
    console.error(error);
    showToast('Could not package the model files.');
  } finally {
    label.textContent = 'DOWNLOAD MODEL';
    downloadButton.disabled = false;
  }
}

function resize() {
  const width = stage.clientWidth;
  const height = stage.clientHeight;
  if (!width || !height) return;
  renderer.setSize(width, height, false);
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
}

createAccessoryCards();
buildPlayer();
downloadButton.addEventListener('click', downloadModelPair);

document.querySelector('#reset-view').addEventListener('click', () => {
  camera.position.set(2.05, 1.93, 3.7);
  controls.target.set(0, 1.03, 0);
  controls.update();
  showToast('Camera reset. Drag to look around.');
});

document.querySelector('#flip-view').addEventListener('click', () => {
  facingBack = !facingBack;
  player.rotation.y = facingBack ? Math.PI : 0;
  document.querySelector('#flip-view').classList.toggle('is-active', facingBack);
  showToast(facingBack ? 'Showing the back of the player model.' : 'Showing the front of the player model.');
});

document.querySelectorAll('.skin-swatch').forEach((button) => {
  button.addEventListener('click', () => {
    activeSkin = button.dataset.skin;
    document.querySelectorAll('.skin-swatch').forEach((swatch) => swatch.classList.toggle('is-selected', swatch === button));
    document.querySelector('#skin-name').textContent = button.dataset.name;
    buildPlayer();
  });
});

const observer = new ResizeObserver(resize);
observer.observe(stage);
setAccessory(accessories[0]);

function animate() {
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}
animate();
