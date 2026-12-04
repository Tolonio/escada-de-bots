@echo off
cd /d "%~dp0"
echo === Dinossauro (neuroevolucao) ===
python 01-dino\ml.py
echo === Galinha (Q-learning) ===
python 02-galinha\ql.py
echo === Flappy (neuroevolucao) ===
python 03-flappy\ml.py
echo === Pong (neuroevolucao) ===
python 04-pong\ml.py
echo === Pendulo (neuroevolucao) ===
python 05-pendulo\ml.py
python docs\montar.py
pause
