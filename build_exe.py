import subprocess
import sys
import os

def build_exe():
    print("Building executable with PyInstaller...")
    
    # Check if pyinstaller is installed
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "show", "pyinstaller"])
    except subprocess.CalledProcessError:
        print("PyInstaller not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    # Run PyInstaller
    # --onefile: Create a single exe
    # --noconsole: No terminal window (windowed mode)
    # --name: Name of the exe
    # --clean: Clean cache
    
    cmd = [
        "pyinstaller",
        "--onefile",
        "--noconsole",
        "--name", "AmmarWPTranslatorApp_v2",
        "--clean",
        "main.py"
    ]
    
    print(f"Running command: {' '.join(cmd)}")
    subprocess.check_call(cmd)
    
    print("\nBuild complete!")
    print(f"Executable found at: {os.path.abspath('dist/AmmarWPTranslatorApp.exe')}")

if __name__ == "__main__":
    build_exe()
