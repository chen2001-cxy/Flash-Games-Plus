@echo off
for /d %%D in ("%~dp0*") do if exist "%%~fD\star1.swf" (
  start "" "%~dp0FlashPlayer34_SA.exe" "%%~fD\play.swf"
  exit /b
)
exit /b 1
