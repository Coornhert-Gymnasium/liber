@echo off
setlocal
rem Zet LIVE (coornhert-gymnasium.github.io/liber) precies wat nu op de testsite (tomkooij.nl/liber) staat.
rem Commit niets en pusht niets naar test: alleen de stand van test gaat naar live.
cd /d "%USERPROFILE%\github\liber" || (echo Map github\liber niet gevonden; niets gedaan. & pause & exit /b 1)

echo Stand van test en live ophalen...
git fetch -q origin main || goto :fout
git fetch -q coornhert main || goto :fout

for /f %%c in ('git rev-parse origin/main') do set "TEST=%%c"
for /f %%c in ('git rev-parse coornhert/main') do set "LIVE=%%c"
if "%TEST%"=="%LIVE%" (
  echo.
  echo Live is al gelijk aan test. Er is niets om live te zetten.
  pause
  exit /b 0
)

git merge-base --is-ancestor coornhert/main origin/main
if errorlevel 1 (
  echo.
  echo Live bevat wijzigingen die niet op test staan. Niets gedaan; los dit eerst op.
  pause
  exit /b 1
)

echo.
echo Deze wijzigingen staan op test en gaan nu naar LIVE:
git --no-pager log --oneline coornhert/main..origin/main
echo.
set "OK="
set /p "OK=Typ JA om dit live te zetten: "
if /i not "%OK%"=="JA" (
  echo Niets gedaan.
  pause
  exit /b 0
)

git push coornhert origin/main:main || goto :fout
echo.
echo Klaar: live staat nu gelijk aan test  https://coornhert-gymnasium.github.io/liber/
echo GitHub Pages werkt de pagina binnen een paar minuten bij.
pause
exit /b 0

:fout
echo.
echo Er ging iets mis; live is niet gewijzigd.
pause
exit /b 1
