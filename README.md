# 💰 Mi Primer Proyecto: Rastreador de Finanzas Personales

¡Felicidades! Ya tienes una **aplicación completa y profesional** hecha por ti.

---

## ✨ Lo que ya puedes hacer

- Registrar **ingresos y gastos** fácilmente
- Llevar control de **inversiones**
- Definir **presupuestos mensuales** por categoría y ver si los cumples
- Crear **Metas de Ahorro** (casa, viaje, emergencia, etc.) y seguir tu progreso
- Ver **proyecciones inteligentes** que usan tus datos reales de ahorro (se ajustan según cuánto estás cumpliendo tu presupuesto)
- **Exportar todo a Excel** con un solo clic
- Gráficos bonitos de tu comportamiento financiero

---

## 🚀 Cómo abrir la aplicación (la forma más fácil)

### Opción 1: Doble clic (recomendada)
Haz doble clic en el archivo **`iniciar.bat`**

### Opción 2: Desde PowerShell
```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

---

## 📦 Crear tu propio .exe (para usarlo sin instalar nada)

Cuando quieras tener una versión que se sienta como un programa normal:

1. Haz doble clic en **`build_exe.bat`**
2. Espera 4-10 minutos (solo la primera vez)
3. Dentro de la carpeta `dist\MisFinanzas\` encontrarás todo lo que necesitas

Copia esa carpeta a tu escritorio o a un USB y listo. Ya no necesitas Python instalado para usarla.

**Nota:** La primera vez que abras el .exe puede tardar 30-60 segundos. Después abre mucho más rápido.

---

## 📋 Secciones de la App

| Sección              | Qué puedes hacer                                      |
|----------------------|-------------------------------------------------------|
| **📊 Dashboard**     | Resumen + muchos gráficos de tu situación real        |
| **💵 Ingresos**      | Registra de dónde viene tu dinero                     |
| **🧾 Gastos**        | Registra todo lo que gastas                           |
| **📈 Inversiones**   | Registra cada aportación                              |
| **🎯 Presupuesto**   | Pon límites mensuales y ve si los estás cumpliendo    |
| **🏆 Metas**         | Crea objetivos (casa, viaje, retiro...) y sigue avance|
| **🔮 Proyecciones**  | Calcula tu futuro usando **tus números reales**       |
| **⚙️ Configuración** | Exporta a Excel + respaldo + borrar datos             |

---

## 💾 Tus datos

Todo queda guardado en `data/finanzas.db`.  
Para respaldo: copia la carpeta `data`.

También puedes exportar a Excel desde Configuración (muy recomendado para respaldos bonitos).

---

¡Disfruta tu aplicación! Cada vez que la uses estás practicando programación real.

Si quieres agregar algo más (reportes, recordatorios, versión móvil, etc.), solo dime.

---

## 🌐 Acceder a la App desde la Web (Tiempo Real)

Actualmente la aplicación corre **solo en tu computadora**.

Como ya te registraste en Turso, vamos a configurar la versión web.

### Ruta elegida: Streamlit Community Cloud + Turso

Esta combinación permite:
- Acceder a tu app desde cualquier lugar (celular, trabajo, etc.)
- Datos persistentes y seguros en la nube
- Actualizaciones en tiempo real

---

## 🚀 Pasos para poner tu app en la web con Turso

### Paso 1: Crea tu base de datos en Turso

1. Entra a tu cuenta en [Turso](https://turso.tech)
2. Haz clic en **"Create Database"**
3. Ponle un nombre (ej: `mis-finanzas`)
4. Elige la región más cercana a ti (ej: `mad` para Madrid, `gru` para São Paulo, etc.)
5. Crea la base de datos

### Paso 2: Obtén tus credenciales

Después de crear la base de datos verás dos valores importantes:

- **Database URL** → algo como `libsql://mis-finanzas-tuusuario.turso.io`
- **Auth Token** → una cadena larga que empieza con `ey...`

Cópialos. Los vas a necesitar.

### Paso 3: Configura las variables de entorno (localmente)

Para probar primero en tu computadora:

Crea un archivo llamado `.env` en la raíz del proyecto con este contenido:

```env
DB_MODE=turso
TURSO_DATABASE_URL=libsql://tu-base.turso.io
TURSO_AUTH_TOKEN=eyJhbGciOi...
```

**Nunca subas este archivo a GitHub.**

### Paso 4: Instala la dependencia

Ejecuta en PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install libsql
```

### Paso 5: Probar localmente en modo nube

Cambia temporalmente en `database.py` la línea:

```python
DB_MODE = os.getenv("DB_MODE", "local").lower()
```

por:

```python
DB_MODE = "turso"
```

Luego ejecuta la app normalmente. Si todo funciona, ¡estás conectado a Turso!

---

---

## 🚀 Despliegue en Streamlit Community Cloud (Opción B)

Ahora que elegiste la **Opción B**, vamos a poner la aplicación completa en internet.

### Requisitos previos

- Ya tienes cuenta en Turso y tu base de datos creada (mis-finanzas).
- Tienes las dos credenciales:
  - `TURSO_DATABASE_URL`
  - `TURSO_AUTH_TOKEN`

### Pasos para desplegar

#### 1. Inicializar Git (si no lo tienes)

Ejecuta estos comandos en PowerShell dentro de la carpeta:

```powershell
git init
git add .
git commit -m "Primera versión lista para web"
```

#### 2. Crear un repositorio en GitHub

1. Ve a [github.com](https://github.com) e inicia sesión.
2. Haz clic en **"New"** → crea un repositorio nuevo.
3. Nombre sugerido: `mis-finanzas-web`
4. **NO** marques "Add a README file" (porque ya tienes archivos locales).
5. Crea el repositorio.

#### 3. Subir tu código a GitHub

Después de crear el repo, GitHub te mostrará comandos. Ejecuta algo similar a esto:

```powershell
git remote add origin https://github.com/TU-USUARIO/mis-finanzas-web.git
git branch -M main
git push -u origin main
```

#### 4. Desplegar en Streamlit Community Cloud

1. Ve a [share.streamlit.io](https://share.streamlit.io)
2. Inicia sesión con tu cuenta de GitHub.
3. Haz clic en **"New app"**.
4. Selecciona tu repositorio `mis-finanzas-web`.
5. Main file path: `app.py`
6. Haz clic en **"Advanced settings"** (muy importante).

#### 5. Configurar Secrets (lo más importante)

En **Advanced settings** → **Secrets**, pega lo siguiente:

```toml
DB_MODE = "turso"
TURSO_DATABASE_URL = "libsql://mis-finanzas-piperdzh.aws-us-east-1.turso.io"
TURSO_AUTH_TOKEN = "tu-token-completo-aqui"
```

Guarda y haz clic en **Deploy**.

---

Una vez desplegada, tendrás una URL pública (tipo `https://tu-usuario-mis-finanzas-web.streamlit.app`).

Cada vez que hagas cambios locales y hagas `git push`, la versión web se actualizará automáticamente.

---

¿Quieres que te guíe ahora mismo con los comandos de Git y la creación del repositorio en GitHub?

Dime cuando estés listo y seguimos paso a paso.

---

Creado como tu primer gran proyecto de programación ❤️