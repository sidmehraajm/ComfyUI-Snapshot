import os
import sys
import shutil
import subprocess
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime

class PipelineSnapshotTool:
    def __init__(self, root):
        self.root = root
        self.root.title("ComfyUI Pipeline Snapshot v2.0")
        self.root.geometry("600x280")
        self.root.resizable(False, False)
        
        # Apply a cleaner theme
        style = ttk.Style()
        style.theme_use('clam')
        
        # Variables
        self.source_dir = tk.StringVar()
        # Default destination is the folder where this python script is located
        self.dest_dir = tk.StringVar(value=os.path.abspath(os.path.dirname(__file__)))

        # Main Container
        main_frame = ttk.Frame(root, padding="20 20 20 20")
        main_frame.pack(fill="both", expand=True)

        # --- Source Section ---
        ttk.Label(main_frame, text="1. Select Working ComfyUI Folder:", font=("Arial", 10, "bold")).pack(anchor="w")
        
        src_frame = ttk.Frame(main_frame)
        src_frame.pack(fill="x", pady=(5, 15))
        
        ttk.Entry(src_frame, textvariable=self.source_dir, width=65).pack(side="left", padx=(0, 10))
        ttk.Button(src_frame, text="Browse", command=self.browse_source).pack(side="left")

        # --- Destination Section ---
        ttk.Label(main_frame, text="2. Save Snapshot To (Destination):", font=("Arial", 10, "bold")).pack(anchor="w")
        
        dest_frame = ttk.Frame(main_frame)
        dest_frame.pack(fill="x", pady=(5, 20))
        
        ttk.Entry(dest_frame, textvariable=self.dest_dir, width=65).pack(side="left", padx=(0, 10))
        ttk.Button(dest_frame, text="Browse", command=self.browse_dest).pack(side="left")

        # --- Action Section ---
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill="x")
        
        self.status_var = tk.StringVar(value="Ready to capture...")
        ttk.Label(action_frame, textvariable=self.status_var, foreground="gray").pack(side="left")
        
        self.capture_btn = tk.Button(action_frame, text="Capture Snapshot & Generate Installer", 
                                     command=self.run_backup, bg="#2E8B57", fg="white", 
                                     font=("Arial", 10, "bold"), padx=15, pady=8, cursor="hand2")
        self.capture_btn.pack(side="right")

    def browse_source(self):
        folder = filedialog.askdirectory(title="Select ComfyUI Root Folder")
        if folder:
            self.source_dir.set(folder)

    def browse_dest(self):
        folder = filedialog.askdirectory(title="Select Destination Folder")
        if folder:
            self.dest_dir.set(folder)

    def find_python_exe(self, comfy_path):
        embedded = os.path.join(comfy_path, "python_embeded", "python.exe")
        if os.path.exists(embedded): return embedded
        return sys.executable

    def run_backup(self):
        comfy_path = self.source_dir.get()
        dest_path = self.dest_dir.get()
        
        if not os.path.exists(os.path.join(comfy_path, "main.py")):
            messagebox.showerror("Error", "Invalid ComfyUI directory. Could not find main.py.")
            return
            
        if not os.path.exists(dest_path):
            messagebox.showerror("Error", "Invalid Destination directory.")
            return

        self.status_var.set("Capturing snapshot... Please wait.")
        self.root.update()

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        # Save directly into the chosen destination
        backup_dir = os.path.join(dest_path, f"Comfy_Snapshot_{timestamp}")
        os.makedirs(backup_dir, exist_ok=True)

        try:
            # 1. Export Environment via pip freeze
            python_exe = self.find_python_exe(comfy_path)
            req_file = os.path.join(backup_dir, "requirements_snapshot.txt")
            
            raw_freeze = subprocess.check_output([python_exe, "-m", "pip", "freeze"], text=True)
            clean_freeze = "\n".join([line for line in raw_freeze.split("\n") if "@ file://" not in line])
            
            with open(req_file, "w", encoding="utf-8") as f:
                f.write(clean_freeze)

            # 2. Archive Custom Nodes
            nodes_src = os.path.join(comfy_path, "custom_nodes")
            nodes_dest = os.path.join(backup_dir, "custom_nodes_archive")
            shutil.make_archive(nodes_dest, 'zip', nodes_src)

            # 3. Generate the robust deploy script
            self.create_deploy_script(backup_dir)

            self.status_var.set("Complete!")
            messagebox.showinfo("Success", f"Snapshot packaged successfully at:\n{backup_dir}")
            os.startfile(backup_dir)

        except Exception as e:
            self.status_var.set("Failed.")
            messagebox.showerror("Snapshot Failed", str(e))

    def create_deploy_script(self, backup_dir):
        bat_path = os.path.join(backup_dir, "Deploy_Snapshot.bat")
        
        bat_content = r"""@echo off
Title Deploying Pipeline Snapshot
color 0A
cd /D "%~dp0"

echo ===================================================
echo ComfyUI Pipeline Standalone Deployer
echo ===================================================

:: 1. Clone Base ComfyUI
echo [1/6] Cloning ComfyUI from Github...
if not exist "ComfyUI" (
    git clone https://github.com/Comfy-Org/ComfyUI.git ComfyUI
)

:: 2. Download and Extract Portable Python 3.12
echo.
echo [2/6] Building Embedded Python 3.12...
md python_embeded
cd python_embeded
if not exist "python-3.12.10-embed-amd64.zip" (
    curl.exe -L --progress-bar -o "python-3.12.10-embed-amd64.zip" "https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip"
)
tar.exe -xf python-3.12.10-embed-amd64.zip

:: 3. Setup Pip and UV (The Fast Package Manager)
echo.
echo [3/6] Installing Package Managers...
curl.exe -L --progress-bar -o "get-pip.py" "https://bootstrap.pypa.io/get-pip.py"
echo ../ComfyUI> python312._pth
echo python312.zip>> python312._pth
echo .>> python312._pth
echo Lib/site-packages>> python312._pth
echo import site>> python312._pth

.\python.exe get-pip.py --no-warn-script-location
.\python.exe -m pip install uv==0.9.7 --no-warn-script-location

:: 4. Dynamic CUDA & PyTorch Installation
echo.
echo [4/6] Checking Hardware Architecture...
set "CURRENT_CUDA=13.0"
for /f "tokens=1 delims=." %%a in ('nvidia-smi --query-gpu=driver_version --format=csv^,noheader 2^>nul') do set "NV_MAJOR=%%a"

if defined NV_MAJOR (
    if %NV_MAJOR% LSS 580 (
        color 0E
        echo [WARNING] Old NVIDIA driver detected. Falling back to CUDA 12.8.
        set "CURRENT_CUDA=12.8"
    )
)

if "%CURRENT_CUDA%"=="12.8" (
    .\python.exe -m uv pip install torch==2.8.0 torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128
) else (
    .\python.exe -m uv pip install torch==2.9.1 torchvision torchaudio --index-url https://download.pytorch.org/whl/cu130
)

:: 5. Restore the Snapshot Requirements
echo.
echo [5/6] Restoring exact pipeline packages...
if exist "..\requirements_snapshot.txt" (
    .\python.exe -m uv pip install -r ..\requirements_snapshot.txt
)
cd ..

:: 6. Extract Custom Nodes
echo.
echo [6/6] Injecting Custom Nodes...
if exist "custom_nodes_archive.zip" (
    powershell.exe -nologo -noprofile -command "Expand-Archive -Path '.\custom_nodes_archive.zip' -DestinationPath '.\ComfyUI\custom_nodes' -Force"
)

:: Generate Launch Script
echo @echo off > Start_ComfyUI.bat
echo set PYTORCH_ALLOC_CONF=expandable_segments:True >> Start_ComfyUI.bat
echo .\python_embeded\python.exe ComfyUI\main.py --listen 0.0.0.0 --use-sage-attention >> Start_ComfyUI.bat
echo pause >> Start_ComfyUI.bat

echo.
echo ===================================================
color 0A
echo PIPELINE DEPLOYMENT COMPLETE! 
echo Use Start_ComfyUI.bat to launch.
echo ===================================================
pause
"""
        with open(bat_path, "w", encoding="utf-8") as f:
            f.write(bat_content)

if __name__ == "__main__":
    root = tk.Tk()
    app = PipelineSnapshotTool(root)
    root.mainloop()