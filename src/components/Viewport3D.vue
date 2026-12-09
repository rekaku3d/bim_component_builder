<template>
  <div ref="container" class="w-full h-full relative bg-slate-950 rounded-lg overflow-hidden"></div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

const props = defineProps<{ glbUrl: string | null }>();
const container = ref<HTMLElement | null>(null);

let scene: THREE.Scene;
let camera: THREE.PerspectiveCamera;
let renderer: THREE.WebGLRenderer;
let currentModel: THREE.Object3D | null = null;

onMounted(() => {
  if (!container.value) return;
  scene = new THREE.Scene();
  scene.background = new THREE.Color(0x090d16);

  camera = new THREE.PerspectiveCamera(45, container.value.clientWidth / container.value.clientHeight, 1, 10000);
  camera.position.set(600, 500, 600);

  renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(container.value.clientWidth, container.value.clientHeight);
  container.value.appendChild(renderer.domElement);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;

  scene.add(new THREE.GridHelper(1000, 20, 0x334155, 0x1e293b));
  scene.add(new THREE.AxesHelper(200));

  const dirLight = new THREE.DirectionalLight(0xffffff, 2.2);
  dirLight.position.set(500, 1000, 750);
  scene.add(dirLight, new THREE.AmbientLight(0xffffff, 0.7));

  const animate = () => {
    requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
  };
  animate();
});

watch(() => props.glbUrl, (url) => {
  if (!url) return;
  const loader = new GLTFLoader();
  loader.load(url, (gltf) => {
    if (currentModel) scene.remove(currentModel);
    currentModel = gltf.scene;
    scene.add(currentModel);
  });
});
</script>