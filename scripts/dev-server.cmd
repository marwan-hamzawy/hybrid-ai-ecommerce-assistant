@echo off
setlocal
cd /d "%~dp0.."
set "PATH=%CD%\.tools\node-v22.16.0-win-x64;%PATH%"
".tools\node-v22.16.0-win-x64\node.exe" "node_modules\next\dist\bin\next" dev -p 3000
pause
