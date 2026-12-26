"""Turns the finished game folder into zip files small enough for GitHub, plus the double-click starter.
Usage: dist.py GAMEDIR REPO [ONEZIP]   writes REPO/game/*.zip, REPO/game/files.txt, "REPO/Play The Long Autumn.bat" and, if asked, one zip with everything"""
import sys, os, zipfile, zlib, glob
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
    pushd "%~dp0game"
    for %%Z in (*.zip) do (
        echo   %%~nxZ
        call :unpack "%%~fZ"
    )
    popd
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
def pack(a):
    """One file, compressed once; the bytes are reused for both kinds of zip."""
    p, n = a; t = p + ".z"; z = zipfile.ZipFile(t, "w", zipfile.ZIP_DEFLATED, compresslevel=6); i = zipfile.ZipInfo(n, (2026, 1, 1, 12, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16
    with z.open(i, "w", force_zip64=False) as o, open(p, "rb") as f:
        while b := f.read(1 << 22): o.write(b)
    z.close(); s = os.path.getsize(t); os.remove(t); return n, s
if __name__ == "__main__":
    src, repo = sys.argv[1:3]; F = sorted(os.path.relpath(os.path.join(d, f), src).replace(os.sep, "/") for d, _, fs in os.walk(src) for f in fs if not f.endswith(".z")); F.sort(key=lambda n: (n.startswith("content/"), n))
    with ThreadPoolExecutor(3) as X: S = dict(X.map(pack, [(os.path.join(src, n), n) for n in F]))
    groups = []; cur = []; size = 0
    for n in F:
        if cur and size + S[n] > LIMIT: groups.append(cur); cur = []; size = 0
        cur.append(n); size += S[n]
    groups.append(cur); out = os.path.join(repo, "game"); os.makedirs(out, exist_ok=True)
    for f in glob.glob(out + "/TheLongAutumn_*.zip"): os.remove(f)
    def put(z, n): i = zipfile.ZipInfo(n, (2026, 1, 1, 12, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; z.writestr(i, open(os.path.join(src, n), "rb").read(), compresslevel=6)
    def make(a):
        k, g = a; p = "%s/TheLongAutumn_%02d.zip" % (out, k + 1)
        with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
            for n in g: put(z, n)
        return p, os.path.getsize(p), g
    with ThreadPoolExecutor(3) as X:
        for p, s, g in X.map(make, enumerate(groups)): print("%-28s %5.1f MB  %s" % (os.path.basename(p), s / 1e6, " ".join(os.path.basename(x) for x in g)))
    open(out + "/files.txt", "w", newline="\r\n").write("".join("%d %s\n" % (os.path.getsize(os.path.join(src, n)), n.replace("/", "\\")) for n in F)); open(os.path.join(repo, "Play The Long Autumn.bat"), "w", newline="\r\n").write(BAT)
    if len(sys.argv) > 3:
        with zipfile.ZipFile(sys.argv[3], "w", zipfile.ZIP_DEFLATED) as z:
            for n in F: i = zipfile.ZipInfo("TheLongAutumn/" + n, (2026, 1, 1, 12, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; z.writestr(i, open(os.path.join(src, n), "rb").read(), compresslevel=6)
        print("one zip: %.1f MB" % (os.path.getsize(sys.argv[3]) / 1e6))
