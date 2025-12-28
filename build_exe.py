#!/usr/bin/env python3
"""
TASKSMITH Executable Builder

Builds standalone executables for Windows, macOS, and Linux using PyInstaller.
"""

import os
import sys
import platform
from pathlib import Path
from typing import Dict, Any

# PyInstaller imports
try:
    from PyInstaller.__main__ import run as pyinstaller_run
except ImportError:
    print("PyInstaller not found. Install with: pip install pyinstaller")
    sys.exit(1)


def get_platform_info() -> Dict[str, Any]:
    """Get platform-specific information."""
    system = platform.system().lower()

    if system == "windows":
        return {
            "name": "windows",
            "exe_suffix": ".exe",
            "icon": None,  # Add icon path if available
            "console": True
        }
    elif system == "darwin":  # macOS
        return {
            "name": "macos",
            "exe_suffix": "",
            "icon": None,  # Add .icns file path
            "console": False
        }
    else:  # Linux and others
        return {
            "name": "linux",
            "exe_suffix": "",
            "icon": None,
            "console": True
        }


def build_executable(output_dir: str = "dist", onefile: bool = True) -> None:
    """Build TASKSMITH executable."""

    platform_info = get_platform_info()
    project_root = Path(__file__).parent

    # PyInstaller arguments
    args = [
        # Main script
        str(project_root / "src" / "main.py"),

        # Output options
        "--distpath", output_dir,
        "--workpath", str(project_root / "build"),

        # Basic options
        "--clean",
        "--noconfirm",

        # Metadata
        "--name", "TASKSMITH",
        "--version-file", str(project_root / "version_info.txt") if (project_root / "version_info.txt").exists() else None,
    ]

    # Platform-specific options
    if onefile:
        args.append("--onefile")
    else:
        args.append("--onedir")

    if platform_info["console"]:
        args.append("--console")
    else:
        args.append("--windowed")

    if platform_info["icon"]:
        args.extend(["--icon", platform_info["icon"]])

    # Hidden imports (modules that PyInstaller might miss)
    hidden_imports = [
        "src.models",
        "src.storage",
        "src.engine",
        "src.integrations",
        "src.web",
        "flask",
        "werkzeug",
        "jinja2",
        "click",
        "itsdangerous",
        "email_validator"
    ]

    for hidden_import in hidden_imports:
        args.extend(["--hidden-import", hidden_import])

    # Exclude unnecessary modules to reduce size
    excludes = [
        "tkinter",  # Not needed for web interface
        "matplotlib",  # Not used
        "numpy",  # Not used
        "pandas",  # Not used
        "PIL",  # Not used
    ]

    for exclude in excludes:
        args.extend(["--exclude-module", exclude])

    # Data files and templates
    # Include templates and static files
    templates_dir = project_root / "src" / "templates"
    if templates_dir.exists():
        args.extend(["--add-data", f"{templates_dir}{os.pathsep}templates"])

    static_dir = project_root / "src" / "static"
    if static_dir.exists():
        args.extend(["--add-data", f"{static_dir}{os.pathsep}static"])

    # Runtime options
    args.extend([
        "--runtime-tmpdir", ".",  # Use current directory for temp files
    ])

    print("Building TASKSMITH executable...")
    print(f"Platform: {platform_info['name']}")
    print(f"One file: {onefile}")
    print(f"Output directory: {output_dir}")
    print(f"Command: pyinstaller {' '.join(args)}")
    print("-" * 50)

    # Run PyInstaller
    try:
        pyinstaller_run(args)
        print("✅ Build completed successfully!")

        # Show output location
        exe_name = f"TASKSMITH{platform_info['exe_suffix']}"
        exe_path = Path(output_dir) / exe_name
        print(f"Executable created: {exe_path.absolute()}")

        # Show file size
        if exe_path.exists():
            size_mb = exe_path.stat().st_size / (1024 * 1024)
            print(".2f")

    except Exception as e:
        print(f"❌ Build failed: {e}")
        sys.exit(1)


def create_version_info() -> None:
    """Create version info file for Windows executable."""
    version_info = """
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(0, 1, 0, 0),
    prodvers=(0, 1, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable(
        u'040904B0',
        [StringStruct(u'CompanyName', u'TASKSMITH Team'),
         StringStruct(u'FileDescription', u'Autonomous Personal Operations System'),
         StringStruct(u'FileVersion', u'0.1.0'),
         StringStruct(u'InternalName', u'TASKSMITH'),
         StringStruct(u'LegalCopyright', u'Copyright (C) 2025 TASKSMITH Team'),
         StringStruct(u'OriginalFilename', u'TASKSMITH.exe'),
         StringStruct(u'ProductName', u'TASKSMITH'),
         StringStruct(u'ProductVersion', u'0.1.0')])
    ]),
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
"""

    with open("version_info.txt", "w") as f:
        f.write(version_info.strip())


def main():
    """Main build function."""
    import argparse

    parser = argparse.ArgumentParser(description="Build TASKSMITH executable")
    parser.add_argument("--output-dir", "-o", default="dist", help="Output directory")
    parser.add_argument("--onedir", action="store_true", help="Create one directory instead of one file")
    parser.add_argument("--create-version-info", action="store_true", help="Create version info file")

    args = parser.parse_args()

    if args.create_version_info:
        create_version_info()
        print("Created version_info.txt")
        return

    onefile = not args.onedir
    build_executable(args.output_dir, onefile)


if __name__ == "__main__":
    main()
