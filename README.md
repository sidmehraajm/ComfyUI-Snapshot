# ComfyUI Pipeline Snapshot Tool v2.0

A lightweight GUI utility for capturing a reproducible snapshot of your ComfyUI environment and generating a one-click installer to deploy it on any Windows machine.

---

## What It Does

This tool captures two things from your working ComfyUI setup:

1. **A frozen pip dependency list** — every Python package and its exact version.
2. **A zipped archive of your custom nodes** — everything inside your `custom_nodes/` folder.

It then generates a **`Deploy_Snapshot.bat`** script that can fully reconstruct your pipeline from scratch on a clean Windows machine — including downloading ComfyUI, setting up embedded Python 3.12, installing PyTorch (with automatic CUDA version detection), restoring all packages, and injecting your custom nodes.

---

## Requirements

- **Python 3.x** with Tkinter (standard in most Python installs)
- **Git** — must be available on `PATH` on the target deployment machine
- **curl** and **tar** — built into Windows 10/11
- **NVIDIA GPU** (recommended) — the deploy script auto-detects your driver version and selects CUDA 12.8 or 13.0 accordingly

---

## How to Use

### Step 1 — Run the Tool

```bash
python pipeline_snapshot_tool.py
```

### Step 2 — Select Your ComfyUI Folder

Click **Browse** next to *"Select Working ComfyUI Folder"* and navigate to the root of your ComfyUI installation (the folder containing `main.py`).

### Step 3 — Choose a Destination

The snapshot will be saved here. It defaults to the folder where the script lives. Change it if needed.

### Step 4 — Capture

Click **"Capture Snapshot & Generate Installer"**. The tool will:

- Run `pip freeze` and filter out any local file references
- Archive your `custom_nodes/` folder into a `.zip`
- Generate the `Deploy_Snapshot.bat` deploy script
- Open the output folder automatically when done

---

## Output Structure

```
Comfy_Snapshot_YYYYMMDD_HHMMSS/
├── requirements_snapshot.txt     # Frozen pip environment
├── custom_nodes_archive.zip      # All your custom nodes
└── Deploy_Snapshot.bat           # One-click installer for target machine
```

---

## Deploying on a New Machine

Copy the entire snapshot folder to the target machine, then run:

```
Deploy_Snapshot.bat
```

The script will automatically:

| Step | Action |
|------|--------|
| 1 | Clone ComfyUI from GitHub |
| 2 | Download and extract embedded Python 3.12 |
| 3 | Install `pip` and `uv` (fast package manager) |
| 4 | Detect GPU driver and install the correct PyTorch (CUDA 12.8 or 13.0) |
| 5 | Restore all packages from `requirements_snapshot.txt` |
| 6 | Extract custom nodes into `ComfyUI/custom_nodes/` |

A **`Start_ComfyUI.bat`** launcher is generated automatically at the end.

---

## Notes & Limitations

- **Windows only** — the deploy script is a `.bat` file and uses Windows-native tools.
- **NVIDIA GPUs only** — the deploy script uses PyTorch CUDA builds. CPU-only or AMD setups would need a manual adjustment to the `pip install torch` command in the `.bat`.
- **Models are not included** — checkpoints, LoRAs, VAEs, and other model files are not captured. You'll need to move those separately.
- **Internet required on deployment** — the deploy script downloads Python, ComfyUI, and all packages from the internet.
- The tool uses your current environment's Python (`sys.executable`) unless it detects an embedded Python at `<comfy_path>/python_embeded/python.exe`, in which case it uses that for `pip freeze`.

---

## License

This project is provided as-is for personal and community use.