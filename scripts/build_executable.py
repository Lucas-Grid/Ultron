#!/usr/bin/env python3
"""Build Ultron executable with PyInstaller"""

import subprocess
import sys
import os
from pathlib import Path


def build():
    project_root = Path(__file__).parent.parent
    spec_file = project_root / "packaging" / "pyinstaller.spec"
    dist_dir = project_root / "dist"
    
    # Clean previous builds
    for d in ["build", "dist"]:
        d_path = project_root / d
        if d_path.exists():
            import shutil
            shutil.rmtree(d_path)
    
    # Run PyInstaller
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean",
        "--noconfirm",
        str(spec_file),
    ]
    
    result = subprocess.run(cmd, cwd=project_root)
    
    if result.returncode == 0:
        exe_path = dist_dir / "ultron.exe"
        if exe_path.exists():
            print(f"\n✓ Build successful!")
            print(f"  Executable: {exe_path}")
            print(f"  Size: {exe_path.stat().st_size / 1024 / 1024:.1f} MB")
        else:
            print("✗ Build completed but executable not found")
            sys.exit(1)
    else:
        print("✗ Build failed")
        sys.exit(1)


if __name__ == "__main__":
    build()