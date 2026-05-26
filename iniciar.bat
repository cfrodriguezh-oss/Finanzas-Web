@echo off
setlocal

:: Cambia al directorio donde esta este archivo .bat (muy importante)
cd /d "%~dp0"

echo ========================================
echo   Mi Rastreador de Finanzas Personales
echo ========================================
echo.
echo Iniciando aplicacion...
echo Se abrira automaticamente en tu navegador.
echo.
echo (No cierres esta ventana mientras uses la app)
echo.

:: Ruta completa al python del entorno virtual
set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"

if not exist "%PYTHON_EXE%" (
    echo.
    echo [ERROR] No se encontro el entorno virtual.
    echo.
    echo Asegurate de que la carpeta ".venv" exista dentro de esta misma carpeta.
    echo Si la borraste o moviste archivos, avisa para ayudarte a recrearla.
    echo.
    pause
    exit /b
)

"%PYTHON_EXE%" -m streamlit run app.py

pause
