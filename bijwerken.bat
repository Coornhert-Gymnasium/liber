@echo off
rem Zet de bijgewerkte index op de TESTSITE (tomkooij.nl/liber). Live gaat apart met live-zetten.bat.
cd /d "%USERPROFILE%\github\liber" || (echo Map github\liber niet gevonden; niets gedaan. & pause & exit /b 1)
git add index.html
git commit -m "Noodindex bijgewerkt: pagina's toegevoegd"
git push origin main
if errorlevel 1 (
  echo.
  echo Pushen naar de testsite is mislukt.
  pause
  exit /b 1
)
echo.
echo Klaar: de index staat op de TESTSITE  https://tomkooij.nl/liber/
echo GitHub Pages werkt de pagina binnen een paar minuten bij.
echo.
echo Controleer de testsite. Klopt alles? Zet het dan live met live-zetten.bat.
pause
