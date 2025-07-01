@echo off
REM YouTube Organizer — Windows Run Script
REM Usage: run-source-windows.bat [command]
REM Commands: auth, export, analyze, propose, execute, status
REM If no command given, shows status.

cd /d "%~dp0"

REM ── Environment check ──────────────────────────────────────────────────────
if "%YOUTUBE_CLIENT_ID%"=="" (
  echo.
  echo   ERROR: YOUTUBE_CLIENT_ID is not set.
  echo.
  echo   Set it first:
  echo     set YOUTUBE_CLIENT_ID=your-client-id.apps.googleusercontent.com
  echo     set YOUTUBE_CLIENT_SECRET=your-client-secret
  echo.
  exit /b 1
)

if "%YOUTUBE_CLIENT_SECRET%"=="" (
  echo.
  echo   ERROR: YOUTUBE_CLIENT_SECRET is not set.
  echo.
  exit /b 1
)

REM ── Virtualenv ─────────────────────────────────────────────────────────────
if exist "venv\Scripts\activate.bat" (
  call venv\Scripts\activate.bat
) else if exist ".venv\Scripts\activate.bat" (
  call .venv\Scripts\activate.bat
)

REM ── Run ────────────────────────────────────────────────────────────────────
set CMD=%1
if "%CMD%"=="" set CMD=status

echo.
echo   YouTube Organizer -- %CMD%
echo   ------------------------------------------
echo.
python yt_organizer.py %CMD%
echo.
