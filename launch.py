"""
Lanzador simple para la aplicación Mis Finanzas
Abre el navegador automáticamente y ejecuta Streamlit.
"""

import subprocess
import webbrowser
import time
import sys
from pathlib import Path

def main():
    print("Iniciando Mis Finanzas Personales...")
    
    # Puerto
    port = 8501
    
    # Ejecutar streamlit en segundo plano
    process = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "app.py", 
         "--server.port", str(port),
         "--server.headless", "true",
         "--browser.gatherUsageStats", "false"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    # Esperar un poco a que inicie
    time.sleep(3)
    
    # Abrir navegador
    url = f"http://localhost:{port}"
    print(f"Abriendo navegador en: {url}")
    webbrowser.open(url)
    
    print("\nLa aplicación está corriendo.")
    print("Cierra esta ventana para detener la aplicación.")
    
    # Mantener vivo el proceso
    try:
        process.wait()
    except KeyboardInterrupt:
        process.terminate()

if __name__ == "__main__":
    main()