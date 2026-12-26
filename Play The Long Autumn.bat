@echo off
setlocal EnableExtensions EnableDelayedExpansion
title The Long Autumn
cd /d "%~dp0"
set "GAME=%~dp0TheLongAutumn"
call :check
if defined BAD (
    echo.
    echo   The Long Autumn
    echo   Unpacking the game. This happens once and takes about a minute.
    echo.
    if not exist "%GAME%" mkdir "%GAME%"
    if exist "%GAME%\version.txt" del "%GAME%\version.txt"
    pushd "%~dp0game"
    for %%Z in (*.zip) do (
        echo   %%~nxZ
        call :unpack "%%~fZ"
    )
    popd
    copy /y "%~dp0game\version.txt" "%GAME%\version.txt" >nul
    call :check
)
if defined BAD (
    echo.
    echo   Some files are missing or damaged: !BAD!
    echo   Is there enough free space on this drive? Three gigabytes are needed.
    echo   Then start this file again, or extract all zip files from the "game" folder by hand into
    echo   "%GAME%"
    echo.
    pause
    exit /b 1
)
start "" /d "%GAME%" "%GAME%\TheLongAutumn.exe" %*
exit /b 0

:check
set "BAD="
set "HERE=none"
set "WANT="
for /f "usebackq delims=" %%A in ("%~dp0game\version.txt") do set "WANT=%%A"
if exist "%GAME%\version.txt" for /f "usebackq delims=" %%A in ("%GAME%\version.txt") do set "HERE=%%A"
if not "!HERE!"=="!WANT!" set "BAD=version.txt"
for /f "usebackq tokens=1,*" %%A in ("%~dp0game\files.txt") do (
    set "SIZE=x"
    if exist "%GAME%\%%B" for %%F in ("%GAME%\%%B") do set "SIZE=%%~zF"
    if not "!SIZE!"=="%%A" set "BAD=%%B"
)
exit /b 0

:unpack
if exist "%SystemRoot%\System32\tar.exe" (
    "%SystemRoot%\System32\tar.exe" -xf "%~1" -C "%GAME%"
    if not errorlevel 1 exit /b 0
)
powershell -NoProfile -ExecutionPolicy Bypass -Command "Expand-Archive -LiteralPath '%~1' -DestinationPath '%GAME%' -Force"
exit /b 0
