@echo off
for /d %%D in ("%~dp0*") do (
  if exist "%%~fD\game-save-fixed.swf" (
    pushd "%%~fD"
    start "" "%~dp0FlashPlayer34_SA.exe" "%%~fD\game-save-fixed.swf"
    popd
    exit /b
  )
)
echo Game file missing.
pause
