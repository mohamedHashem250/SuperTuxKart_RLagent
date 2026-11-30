

import os
import ctypes
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent

DLL_DIR = (
    PROJECT_DIR
    / "windows_deps"
    / "dependencies-win-x86_64"
    / "bin"
)

required_dlls = [
    "libzlib.dll",
    "libpng16.dll",
    "libcurl.dll",
    "libmbedcrypto.dll",
    "libjpeg-62.dll",
    "libfreetype.dll",
    "libharfbuzz.dll",
    "libastcenc.dll",
    "SDL2.dll",
    "libshaderc_shared.dll",
]

if not DLL_DIR.is_dir():
    raise FileNotFoundError(DLL_DIR)

# Register the directory for Windows DLL loading.
dll_handle = os.add_dll_directory(str(DLL_DIR))

print("Checking directory:", DLL_DIR)
print("-" * 60)

for dll_name in required_dlls:
    dll_path = DLL_DIR / dll_name

    if not dll_path.is_file():
        print(f"[MISSING] {dll_name}")
        continue

    try:
        ctypes.WinDLL(str(dll_path))
        print(f"[OK]      {dll_name}")

    except OSError as error:
        print(f"[FAILED]  {dll_name}")
        print(f"          {error}")

print("-" * 60)

try:
    import pystk2
    print("[SUCCESS] pystk2 imported!")

except ImportError as error:
    print("[FAILED] pystk2 import")
    print(error)
