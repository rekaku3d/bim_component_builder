# BIM Component Builder

**BIM Component Builder** is a cross-platform desktop application (Windows & Linux) that generates clean, manifold 3D BIM component geometry from natural language prompts, exact dimensions, or uploaded CAD sketches using multiple AI providers—ready for **Autodesk Revit 2025, 2026, and 2027**.

Instead of asking LLMs to hallucinate raw mesh triangles, BIM Component Builder prompts the AI to write parametric **`build123d`** Python CAD scripts, compiles them locally into watertight B-Rep solids, renders an interactive 3D preview, and exports directly to **IFC4, STEP, GLB, and STL**.

---

## Final Folder Structure

By the end of the setup steps below, your project folder (`bim_component_builder/`) will look like this:

```text
bim_component_builder/
├── README.md
├── backend/                         # Python Geometry & AI Engine
│   ├── .venv/                       # Python virtual environment
│   ├── main.py                      # FastAPI local server
│   ├── ai_router.py                 # LiteLLM AI router (DeepSeek, Gemini, Claude, etc.)
│   ├── cad_compiler.py              # build123d compiler & GLB/STEP/STL exporter
│   ├── ifc_exporter.py              # IfcOpenShell IFC4 wrapper
│   └── requirements.txt
└── app/                             # Tauri v2 + Vue 3 Desktop App
    ├── package.json
    ├── src/
    │   ├── components/
    │   │   └── Viewport3D.vue       # Three.js 3D viewer
    │   └── App.vue
    └── src-tauri/
        ├── binaries/                # Compiled Python sidecar executables go here
        └── tauri.conf.json
```

---

## Prerequisites (Install These First)

Before running any project commands, install these four tools on your machine:

1. **Node.js (v20 LTS or newer):** [https://nodejs.org](https://nodejs.org)
   - _Verify:_ Open a terminal and run `node -v` and `npm -v`.
2. **Python (3.11 or 3.12):** [https://www.python.org](https://www.python.org)
   - _Verify:_ Run `python --version` (or `python3 --version` on Linux).
3. **Rust (`rustup`):** [https://rustup.rs](https://rustup.rs)
   - _Windows:_ Run `winget install Rustlang.Rustup` in PowerShell, then **restart your terminal**. Also install **Visual Studio Build Tools 2022** with the _"Desktop development with C++"_ workload checked.
   - _Linux:_ Run `curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh` and restart your terminal.
   - _Verify:_ Run `cargo --version`.
4. **Linux Only — System Libraries (Ubuntu / Linux Mint):**
   ```bash
   sudo apt update && sudo apt install -y libwebkit2gtk-4.1-dev build-essential curl wget file libxdo-dev libssl-dev libayatana-appindicator3-dev librsvg2-dev libgl1
   ```

---

## Step-by-Step Setup & Installation

Follow these steps **in exact order** from inside your main `bim_component_builder` folder.

### Step 1: Create and Set Up the Python Backend (`backend/`)

1. Create the `backend` folder and move into it:
   - **Windows (PowerShell):**

```powershell
mkdir backend
cd backend
```

- **Linux (Bash):**

```bash
mkdir -p backend && cd backend
```

2. Create `requirements.txt`, `ai_router.py`, `ifc_exporter.py`, `cad_compiler.py`, and `main.py` inside `backend/` using the source files for this project.
3. Create a Python virtual environment, activate it, and install all Python libraries plus PyInstaller:
   - **Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt pyinstaller
```

- **Linux (Bash):**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt pyinstaller
```

- _Verify:_ Your terminal prompt now shows `(.venv)` at the beginning, and `python -c "import build123d, ifcopenshell, litellm; print('OK')"` prints `OK`.

---

### Step 2: Scaffold the Tauri Desktop App (`app/`)

> **Rule:** `create-tauri-app` requires a completely empty directory. Do **not** create `src-tauri` or `binaries` inside `app/` before running `npm create tauri-app`.

1. Go back to the root `bim_component_builder` folder and create a brand-new empty `app` folder:
   - **Windows (PowerShell):**

```powershell
cd D:\Document-D\github\bim_component_builder
mkdir app
cd app
```

- **Linux (Bash):**

```bash
cd ..
mkdir app && cd app
```

2. Scaffold the Tauri v2 + Vue + TypeScript template inside `app/`:
   ```bash
   npm create tauri-app@latest . -- --template vue-ts --manager npm --yes
   ```

   - _Verify:_ Run `ls` (or `dir`). You should now see `package.json`, `src/`, and `src-tauri/` inside `app/`.
3. Install Node dependencies and Three.js:
   ```bash
   npm install
   npm install three @types/three
   ```

   - _Verify:_ `package.json` contains `"tauri": "tauri"` under `"scripts"`, and `node_modules/` exists.
4. Copy `Viewport3D.vue` into `app/src/components/` and update `app/src/App.vue`.

---

### Step 3: Run in Development Mode (Testing)

To test the app while developing, run the Python backend and Tauri frontend in **two separate terminals**:

- **Terminal 1 (Python Backend):**

  ```bash
  cd bim_component_builder/backend
  # Activate .venv first:
  # Windows: .\.venv\Scripts\Activate.ps1  |  Linux: source .venv/bin/activate
  python main.py
  ```

  - _Verify:_ Terminal prints `Uvicorn running on http://127.0.0.1:8765`.

- **Terminal 2 (Tauri Desktop Window):**
  ```bash
  cd bim_component_builder/app
  npm run tauri dev
  ```

  - _Verify:_ A desktop window titled **BIM Component Builder** opens automatically.

---

## Step-by-Step Build Instructions (Standalone Installers)

To package **BIM Component Builder** into a standalone installer (`.exe`/`.msi` on Windows, `.deb`/`.AppImage` on Linux) so users don't need Python or Node.js installed, bundle the Python backend as a Tauri sidecar.

> **Important:** Tauri v2 cannot cross-compile across operating systems. Run the **Windows** steps on a Windows PC, and the **Linux** steps on a Linux PC.

### Step 4: Configure `app/src-tauri/tauri.conf.json` (One-Time Setup)

Open `app/src-tauri/tauri.conf.json` and make two edits:

1. Change `"identifier"` from `"com.tauri.dev"` to `"com.rekaku.bimcomponentbuilder"`.
2. Add `"externalBin": ["binaries/bim-engine"]` inside `"bundle"`:
   ```json
   "bundle": {
     "active": true,
     "targets": "all",
     "externalBin": [
       "binaries/bim-engine"
     ]
   }
   ```

---

### Step 5A: Build for Windows (Run in Windows PowerShell)

1. **Compile the Python backend into a Windows `.exe` sidecar:**
   ```powershell
   cd D:\Document-D\github\bim_component_builder\backend
   .\.venv\Scripts\Activate.ps1
   pyinstaller --onefile --name bim-engine-x86_64-pc-windows-msvc.exe main.py
   ```

   - _Verify:_ `backend\dist\bim-engine-x86_64-pc-windows-msvc.exe` exists.
2. **Copy the binary into `app\src-tauri\binaries\`:**
   ```powershell
   New-Item -ItemType Directory -Force -Path ..\app\src-tauri\binaries
   Copy-Item dist\bim-engine-x86_64-pc-windows-msvc.exe ..\app\src-tauri\binaries\
   ```
3. **Build the Windows installer (must be run from the `app\` folder):**
   ```powershell
   cd D:\Document-D\github\bim_component_builder\app
   npm run tauri build
   ```

   - _Verify:_ Your finished installers are created at:
     - **Setup Executable:** `app\src-tauri\target\release\bundle\nsis\BIM Component Builder_0.1.0_x64-setup.exe`
     - **MSI Installer:** `app\src-tauri\target\release\bundle\msi\BIM Component Builder_0.1.0_x64_en-US.msi`

---

### Step 5B: Build for Linux (Run in Linux Terminal)

1. **Compile the Python backend into a Linux binary sidecar:**
   ```bash
   cd ~/bim_component_builder/backend
   source .venv/bin/activate
   pyinstaller --onefile --name bim-engine-x86_64-unknown-linux-gnu main.py
   ```

   - _Verify:_ `backend/dist/bim-engine-x86_64-unknown-linux-gnu` exists.
2. **Copy the binary into `app/src-tauri/binaries/` and make it executable:**
   ```bash
   mkdir -p ../app/src-tauri/binaries
   cp dist/bim-engine-x86_64-unknown-linux-gnu ../app/src-tauri/binaries/
   chmod +x ../app/src-tauri/binaries/bim-engine-x86_64-unknown-linux-gnu
   ```
3. **Build the Linux packages (must be run from the `app/` folder):**
   ```bash
   cd ~/bim_component_builder/app
   npm run tauri build
   ```

   - _Verify:_ Your finished packages are created at:
     - **Debian / Ubuntu / Linux Mint:** `app/src-tauri/target/release/bundle/deb/bim-component-builder_0.1.0_amd64.deb`
     - **Universal Linux AppImage:** `app/src-tauri/target/release/bundle/appimage/bim-component-builder_0.1.0_amd64.AppImage`

---

## Revit 2025 / 2026 / 2027 Workflow (Geometry-First)

> **Version Compatibility Note:** Autodesk Revit upgrades files forward automatically (`2025 → 2026 → 2027`), but never saves backward. Build your master `.rfa` family in **Revit 2025** so a single file works across all three versions.

1. **Generate Geometry:** Open **BIM Component Builder**, select your category (e.g., _Mechanical Equipment_), specify dimensions or upload a CAD image (e.g., _"Indoor wall-mounted water booster pump, 450mm W × 380mm H × 260mm D, 25mm suction/discharge flanges"_), and inspect the 3D viewport.
2. **Export:** Click **Export IFC4** (or **STEP**).
3. **Create Family in Revit 2025:**
   - Go to **File > New > Family** and choose the appropriate host template (e.g., `Metric Mechanical Equipment wall based.rft`).
   - Navigate to **Insert > Import CAD** (or **Link IFC**), select the exported file, set **Import Units** to `Millimeter`, and **Positioning** to `Origin to Internal Origin`.
   - Verify the back mounting plate (`Y = 0`) sits flush against the template's wall reference plane.
4. **Add BIM Data & Connectors:** Manually define your project/shared parameters under **Family Types** and attach **Pipe**, **Duct**, or **Electrical Connectors** onto the geometry faces.
5. **Save:** Save as `.rfa` in Revit 2025. The family will load cleanly into Revit 2025, 2026, and 2027 projects.

---

## Supported AI Model Strings (`LiteLLM` Format)

| Provider                       | Model String Example                     | Notes                                              |
| :----------------------------- | :--------------------------------------- | :------------------------------------------------- |
| **DeepSeek**                   | `deepseek/deepseek-chat`                 | Best for fast, low-cost parametric Python code     |
| **Google Gemini**              | `gemini/gemini-2.5-pro`                  | Recommended for CAD image/sketch interpretation    |
| **Anthropic Claude**           | `anthropic/claude-3-7-sonnet-latest`     | Strong complex boolean & multi-part assembly logic |
| **OpenRouter**                 | `openrouter/anthropic/claude-3.7-sonnet` | Single key access to all frontier models           |
| **Local (Ollama / llama.cpp)** | `openai/qwen2.5-coder:14b`               | Set Base URL to `http://localhost:11434/v1`        |

---

## License

MIT License
