@echo off
cd /d "%~dp0"
where py >nul 2>&1
if %errorlevel%==0 (
  set "PY=py -3"
) else (
  set "PY=python"
)
%PY% --version
if errorlevel 1 (
  echo Python nao encontrado. Instale Python 3.10 ou mais recente e tente novamente.
  pause
  exit /b 1
)
%PY% -c "from PIL import Image, ImageTk; import tkinter" >nul 2>&1
if errorlevel 1 (
  echo Instalando a dependencia Pillow. E necessario acesso a internet.
  %PY% -m pip install -r requirements.txt
  if errorlevel 1 (
    echo Falha na instalacao. Consulte LEIA-ME.txt.
    pause
    exit /b 1
  )
)
%PY% jogo.py
if errorlevel 1 pause
