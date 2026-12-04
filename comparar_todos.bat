@echo off
cd /d "%~dp0"
for %%d in (01-dino 02-galinha 03-flappy 04-pong 05-pendulo 06-2048) do (
  echo.
  echo ===== %%d =====
  python %%d\comparar.py
)
python docs\montar.py
pause
