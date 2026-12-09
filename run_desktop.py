"""
Standalone entry point for the Premium AI Checker desktop app.

This is the script PyInstaller builds the executable from. Double-clicking
the resulting .exe runs this file, which opens the native pywebview window.
"""
import sys

from premium_ai_checker.desktop import launch_desktop

if __name__ == "__main__":
    launch_desktop()
    sys.exit(0)
