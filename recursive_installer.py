#!/usr/bin/env python3
"""
Recursive Python installer with venv management.
Runs a Python script recursively and installs it in the venv.
"""

import os
import sys
import subprocess
import venv
from pathlib import Path


def create_venv_if_needed(venv_path):
    """Create a virtual environment if it doesn't exist."""
    venv_path = Path(venv_path)
    if not venv_path.exists():
        print(f"Creating virtual environment at {venv_path}...")
        venv.create(venv_path, with_pip=True)
        print(f"Virtual environment created successfully.")
    else:
        print(f"Virtual environment already exists at {venv_path}.")
    return venv_path


def get_python_executable(venv_path):
    """Get the path to the Python executable in the venv."""
    venv_path = Path(venv_path)
    python_exe = venv_path / "bin" / "python"
    return python_exe


def get_pip_executable(venv_path):
    """Get the path to the pip executable in the venv."""
    venv_path = Path(venv_path)
    pip_exe = venv_path / "bin" / "pip"
    return pip_exe


def install_requirements(venv_path, requirements_file=None):
    """Install requirements from a requirements.txt file."""
    if requirements_file is None:
        # Look for requirements.txt in the current directory
        requirements_file = Path("requirements.txt")
    else:
        requirements_file = Path(requirements_file)

    if requirements_file.exists():
        print(f"Installing requirements from {requirements_file}...")
        pip_exe = get_pip_executable(venv_path)
        try:
            subprocess.run(
                [str(pip_exe), "install", "-r", str(requirements_file)],
                check=True,
                capture_output=False,
            )
            print("Requirements installed successfully.")
        except subprocess.CalledProcessError as e:
            print(f"Error installing requirements: {e}")
            return False
    else:
        print(f"No {requirements_file} found, skipping requirement installation.")
    return True


def run_script_recursively(script_path, venv_path):
    """
    Run a Python script within the venv.
    
    Args:
        script_path: Path to the Python script to run
        venv_path: Path to the virtual environment
    """
    script_path = Path(script_path).resolve()
    if not script_path.exists():
        print(f"Script not found: {script_path}")
        return False

    print(f"\n{'='*60}")
    print(f"Running script: {script_path}")
    print(f"{'='*60}\n")

    python_exe = get_python_executable(venv_path)

    try:
        result = subprocess.run(
            [str(python_exe), str(script_path)],
            cwd=script_path.parent,
        )
        
        if result.returncode != 0:
            print(f"\nScript exited with code {result.returncode}.")
            return False
        else:
            print(f"\nScript completed successfully.")
    except Exception as e:
        print(f"Error running script: {e}")
        return False

    return True


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python recursive_installer.py <script_to_run> [venv_path] [requirements_file]")
        print("\nExample: python recursive_installer.py my_script.py ./venv ./requirements.txt")
        sys.exit(1)

    script_path = sys.argv[1]
    venv_path = sys.argv[2] if len(sys.argv) > 2 else "./venv"
    requirements_file = sys.argv[3] if len(sys.argv) > 3 else "./requirements.txt"

    # Resolve paths relative to the target script's directory
    script_dir = Path(script_path).resolve().parent
    venv_path = script_dir / venv_path
    requirements_file = script_dir / requirements_file

    # Create venv
    venv_path = create_venv_if_needed(venv_path)

    # Install requirements
    install_requirements(venv_path, requirements_file if requirements_file.exists() else None)

    # Run script
    success = run_script_recursively(script_path, venv_path)

    if success:
        print("\n" + "="*60)
        print("All operations completed successfully!")
        print("="*60)
    else:
        print("\n" + "="*60)
        print("Operations completed with errors.")
        print("="*60)
        sys.exit(1)


if __name__ == "__main__":
    main()
