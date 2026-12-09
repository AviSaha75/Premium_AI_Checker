@echo off
REM Build script for Premium AI Checker desktop executable using PyInstaller
REM Run this from the project root directory: G:\PremiumAIChecker

setlocal

echo Installing PyInstaller...
python -m pip install pyinstaller

echo Building Premium AI Checker desktop app...
python -m PyInstaller ^
    --name "Premium AI Checker" ^
    --onefile ^
    --windowed ^
    --add-data "src\premium_ai_checker\desktop\static;premium_ai_checker\desktop\static" ^
    --hidden-import premium_ai_checker.desktop ^
    --hidden-import premium_ai_checker.core.engine ^
    --hidden-import premium_ai_checker.signals.statistical ^
    --hidden-import premium_ai_checker.signals.artifact ^
    --hidden-import premium_ai_checker.signals.llm_judge ^
    --collect-all webview ^
    --icon=NONE ^
    run_desktop.py

echo.
echo Build complete! Executable is at: dist\Premium AI Checker.exe
echo.
pause