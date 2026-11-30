
import os
from pathlib import Path

# Find the DLL directory in the extracted dependencies.
project_dir = Path(__file__).resolve().parent
deps_root = project_dir / "windows_deps"

matches = list(deps_root.rglob("SDL2.dll"))

if not matches:
    raise FileNotFoundError(
        "SDL2.dll was not found in windows_deps. "
        "Check that the dependencies ZIP was extracted."
    )

dll_dir = matches[0].parent
print("Using DLL directory:", dll_dir)

# Keep the directory handle alive while pystk2 is loaded.
dll_handle = os.add_dll_directory(str(dll_dir))

# Test the native Python extension.
import pystk2

print("PySuperTuxKart2 imported successfully!")
