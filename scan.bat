@echo off
setlocal
cd /d "%USERPROFILE%\github\liber"

rem Nieuwste liber-nieuw*.txt in Downloads (de browser maakt soms "liber-nieuw (1).txt").
set "SCAN="
for /f "usebackq delims=" %%f in (`powershell -NoProfile -Command "$d=(New-Object -ComObject Shell.Application).NameSpace('shell:Downloads').Self.Path; Get-ChildItem -LiteralPath $d -Filter 'liber-nieuw*.txt' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1 -ExpandProperty FullName"`) do set "SCAN=%%f"

if not defined SCAN (
  echo Geen liber-nieuw.txt gevonden in je Downloads-map.
  echo Draai eerst de bladwijzer "Liber-scan" op coornhert.sharepoint.com/sites/liber ^(zie scan.html^).
  pause
  exit /b 1
)

echo Scanbestand: %SCAN%
echo.
set "PY=python"
where python >nul 2>nul || set "PY=py"
%PY% liber.py add-all "%SCAN%"
if errorlevel 1 (
  echo.
  echo Er ging iets mis; index.html is mogelijk niet bijgewerkt.
  pause
  exit /b 1
)

echo.
git --no-pager diff --stat -- index.html
echo.
echo Controleer de lijst hierboven. Publiceren: dubbelklik op bijwerken.bat.
echo Wil je het terugdraaien: git checkout -- index.html
pause
