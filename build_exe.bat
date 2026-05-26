@echo off
echo =====================================================
echo   CREANDO VERSION EJECUTABLE - Mis Finanzas
echo =====================================================
echo.
echo Esto puede tardar 4-10 minutos (depende de tu computadora).
echo Por favor no cierres esta ventana.
echo.

echo [1/3] Instalando PyInstaller...
.\.venv\Scripts\python.exe -m pip install pyinstaller --quiet

echo.
echo [2/3] Generando ejecutable (esto tarda más)...
echo.

.\.venv\Scripts\pyinstaller.exe ^
  --name "MisFinanzas" ^
  --onedir ^
  --windowed ^
  --add-data "data;data" ^
  --hidden-import=streamlit ^
  --hidden-import=plotly ^
  --hidden-import=openpyxl ^
  --collect-all streamlit ^
  --collect-all plotly ^
  launch.py

echo.
echo [3/3] Organizando archivos...
echo.

REM Copiar app.py y archivos necesarios al dist
xcopy /E /I /Y "app.py" "dist\MisFinanzas\"
xcopy /E /I /Y "data" "dist\MisFinanzas\data\" >nul 2>&1

REM Crear un bat bonito dentro de la carpeta
echo @echo off > "dist\MisFinanzas\Iniciar Mis Finanzas.bat"
echo echo ======================================== >> "dist\MisFinanzas\Iniciar Mis Finanzas.bat"
echo echo   MIS FINANZAS PERSONALES >> "dist\MisFinanzas\Iniciar Mis Finanzas.bat"
echo echo ======================================== >> "dist\MisFinanzas\Iniciar Mis Finanzas.bat"
echo echo. >> "dist\MisFinanzas\Iniciar Mis Finanzas.bat"
echo MisFinanzas.exe >> "dist\MisFinanzas\Iniciar Mis Finanzas.bat"

echo.
echo =====================================================
echo   ¡LISTO!
echo =====================================================
echo.
echo Tu aplicacion empaquetada esta en:
echo    dist\MisFinanzas\
echo.
echo Para usarla:
echo   1. Copia la carpeta completa "MisFinanzas" a donde quieras
echo   2. Entra a la carpeta y haz doble clic en "Iniciar Mis Finanzas.bat"
echo.
echo NOTA: La primera vez que abras la app puede tardar 30-60 segundos.
echo       Las siguientes veces abrira mucho mas rapido.
echo.
pause
