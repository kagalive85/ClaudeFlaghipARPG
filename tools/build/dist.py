"""Turns the finished game folder into zip files small enough for GitHub, plus the double-click starter.
Usage: dist.py GAMEDIR REPO [ONEZIP]   writes REPO/game/*.zip, REPO/game/files.txt, "REPO/Play The Long Autumn.bat" and, if asked, one zip with everything"""
import sys, os, zipfile, glob, hashlib
from concurrent.futures import ThreadPoolExecutor
LIMIT = 90 * 1000 * 1000
BAT = r'''@echo off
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
'''
def shelf(n):
    """Every content pack gets a zip of its own, so that a new build only replaces the zips whose content really changed."""
    if n.startswith("content/"): return os.path.splitext(os.path.basename(n))[0]
    return "game" if n.endswith(".pck") else "program"
if __name__ == "__main__":
    src, repo = sys.argv[1:3]; F = sorted(os.path.relpath(os.path.join(d, f), src).replace(os.sep, "/") for d, _, fs in os.walk(src) for f in fs if not f.endswith(".z")); F.sort(key=lambda n: (n.startswith("content/"), n))
    G = {}
    for n in F: G.setdefault(shelf(n), []).append(n)
    out = os.path.join(repo, "game"); os.makedirs(out, exist_ok=True); open(out + "/.gdignore", "w").close()
    for f in glob.glob(out + "/*.zip"):
        if os.path.splitext(os.path.basename(f))[0] not in G: os.remove(f)
    def entry(n): i = zipfile.ZipInfo(n, (2026, 1, 1, 12, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; return i
    def make(a):
        k, g = a; p = "%s/%s.zip" % (out, k)
        with zipfile.ZipFile(p + ".new", "w", zipfile.ZIP_DEFLATED) as z:
            for n in g: z.writestr(entry(n), open(os.path.join(src, n), "rb").read(), compresslevel=6)
        os.replace(p + ".new", p); return p, os.path.getsize(p), g
    big = []
    with ThreadPoolExecutor(3) as X:
        for p, s, g in X.map(make, G.items()):
            print("%-18s %5.1f MB  %s" % (os.path.basename(p), s / 1e6, " ".join(os.path.basename(x) for x in g)))
            if s > LIMIT: big.append(p)
    if big: sys.exit("too large for GitHub: " + " ".join(big))
    open(out + "/files.txt", "w", newline="\r\n").write("".join("%d %s\n" % (os.path.getsize(os.path.join(src, n)), n.replace("/", "\\")) for n in F)); open(os.path.join(repo, "Play The Long Autumn.bat"), "w", newline="\r\n").write(BAT)
    h = hashlib.sha1()
    for k in sorted(G):
        for i in zipfile.ZipFile("%s/%s.zip" % (out, k)).infolist(): h.update(("%s %d %d;" % (i.filename, i.CRC, i.file_size)).encode())
    open(out + "/version.txt", "w", newline="\r\n").write(h.hexdigest()[:12] + "\n"); print("version", h.hexdigest()[:12])
    if len(sys.argv) > 3:
        with zipfile.ZipFile(sys.argv[3], "w", zipfile.ZIP_DEFLATED) as z:
            for n in F: z.writestr(entry("TheLongAutumn/" + n), open(os.path.join(src, n), "rb").read(), compresslevel=6)
        print("one zip: %.1f MB" % (os.path.getsize(sys.argv[3]) / 1e6))
