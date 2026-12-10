<template>
  <div class="app-layout">
    <!-- Left Sidebar: Controls -->
    <aside class="sidebar">
      <h2>BIM Component Builder</h2>
      <p class="subtitle">Geometry-First Revit 2025–2027 Generator</p>

      <div class="field">
        <label>AI Provider / Model (LiteLLM)</label>
        <input v-model="model" placeholder="e.g. deepseek/deepseek-chat or gemini/gemini-2.5-pro" />
      </div>

      <div class="field">
        <label>API Key</label>
        <input v-model="apiKey" type="password" placeholder="sk-... or AIza..." />
      </div>

      <div class="field">
        <label>Custom Base URL (Optional - Ollama / OpenCode)</label>
        <input v-model="baseUrl" placeholder="http://localhost:11434/v1" />
      </div>

      <hr />

      <div class="field">
        <label>Component Name</label>
        <input v-model="componentName" placeholder="Wall_Booster_Pump" />
      </div>

      <div class="field">
        <label>Revit Family Category</label>
        <select v-model="category">
          <option>Mechanical Equipment</option>
          <option>Electrical Equipment</option>
          <option>Plumbing Fixtures</option>
          <option>Lighting Fixtures</option>
          <option>Pipe Accessories</option>
          <option>Duct Accessories</option>
          <option>Generic Models</option>
        </select>
      </div>

      <div class="field">
        <label>Upload CAD Sketch / Image (Optional)</label>
        <input type="file" accept="image/*" @change="onFileChange" />
      </div>

      <div class="field">
        <label>Dimensions & Geometry Prompt (mm)</label>
        <textarea
          v-model="prompt"
          rows="4"
          placeholder="e.g. Indoor wall mounted water booster pump, 450mm W x 380mm H x 260mm D, back mounting plate on Y=0, 25mm suction and discharge flanges..."
        ></textarea>
      </div>

      <button class="btn-primary" :disabled="loading" @click="generate">
        {{ loading ? 'Compiling CAD Geometry...' : 'Generate 3D Geometry' }}
      </button>

      <p v-if="errorMsg" class="error">{{ errorMsg }}</p>

      <!-- Export Buttons -->
      <div v-if="exportedFiles" class="exports">
        <label>Export Geometry (Revit 2025–2027 Ready)</label>
        <div class="export-grid">
          <a :href="downloadUrl(exportedFiles.ifc)" download>IFC4 (.ifc)</a>
          <a :href="downloadUrl(exportedFiles.step)" download>STEP (.step)</a>
          <a :href="downloadUrl(exportedFiles.glb)" download>GLB (.glb)</a>
          <a :href="downloadUrl(exportedFiles.stl)" download>STL (.stl)</a>
        </div>
      </div>
    </aside>

    <!-- Right Area: 3D Viewport -->
    <main class="viewport-area">
      <Viewport3D :glb-url="glbUrl" />
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import Viewport3D from './components/Viewport3D.vue';

const BACKEND_URL = 'http://127.0.0.1:8765';

const model = ref('deepseek/deepseek-chat');
const apiKey = ref('');
const baseUrl = ref('');
const componentName = ref('Water_Booster_Pump');
const category = ref('Mechanical Equipment');
const prompt = ref('Indoor wall mounted water booster pump, 450mm width, 380mm height, 260mm depth, flat back mounting plate at Y=0, cylindrical motor and pump housing, 25mm top discharge and bottom suction pipe stubs.');
const imageFile = ref<File | null>(null);

const loading = ref(false);
const errorMsg = ref('');
const glbUrl = ref<string | null>(null);
const exportedFiles = ref<Record<string, string> | null>(null);

function onFileChange(e: Event) {
  const target = e.target as HTMLInputElement;
  imageFile.value = target.files?.[0] || null;
}

function downloadUrl(filePath: string) {
  return `${BACKEND_URL}/download?path=${encodeURIComponent(filePath)}`;
}

async function generate() {
  loading.value = true;
  errorMsg.value = '';
  try {
    const form = new FormData();
    form.append('model', model.value);
    form.append('api_key', apiKey.value);
    form.append('base_url', baseUrl.value);
    form.append('category', category.value);
    form.append('prompt', prompt.value);
    form.append('name', componentName.value);
    if (imageFile.value) {
      form.append('image', imageFile.value);
    }

    const res = await fetch(`${BACKEND_URL}/generate`, {
      method: 'POST',
      body: form,
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Generation failed');

    exportedFiles.value = data.files;
    glbUrl.value = downloadUrl(data.files.glb);
  } catch (err: any) {
    errorMsg.value = err.message;
  } finally {
    loading.value = false;
  }
}
</script>

<style>
* { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, sans-serif; }
body { background: #090d16; color: #f8fafc; overflow: hidden; }
.app-layout { display: flex; height: 100vh; width: 100vw; }
.sidebar {
  width: 380px;
  background: #111827;
  padding: 20px;
  border-right: 1px solid #1f2937;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
h2 { font-size: 1.2rem; color: #38bdf8; }
.subtitle { font-size: 0.8rem; color: #94a3b8; margin-bottom: 6px; }
hr { border: 0; border-top: 1px solid #1f2937; margin: 4px 0; }
.field { display: flex; flex-direction: column; gap: 5px; }
label { font-size: 0.78rem; font-weight: 600; color: #cbd5e1; }
input, select, textarea {
  background: #1e293b;
  border: 1px solid #334155;
  color: #f8fafc;
  padding: 8px 10px;
  border-radius: 6px;
  font-size: 0.85rem;
}
.btn-primary {
  background: #0284c7;
  color: white;
  border: none;
  padding: 11px;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
  margin-top: 4px;
}
.btn-primary:hover { background: #0369a1; }
.btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }
.error { color: #f87171; font-size: 0.8rem; }
.exports { margin-top: 8px; display: flex; flex-direction: column; gap: 8px; }
.export-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.export-grid a {
  background: #1e293b;
  border: 1px solid #38bdf8;
  color: #38bdf8;
  text-align: center;
  padding: 8px;
  border-radius: 6px;
  text-decoration: none;
  font-size: 0.82rem;
  font-weight: 600;
}
.export-grid a:hover { background: #0284c7; color: white; }
.viewport-area { flex: 1; height: 100%; }
</style>