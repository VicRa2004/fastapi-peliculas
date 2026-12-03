# API de películas con FastAPI

API REST (CRUD de películas con autenticación JWT y SQLite) desarrollada con [FastAPI](https://fastapi.tiangolo.com/), más un frontend en HTML/CSS/JavaScript (`public/`) que la consume.

- **App desplegada:** https://fastapi-peliculas.vercel.app
- **Documentación:** https://fastapi-peliculas.vercel.app/docs
- **Credenciales de prueba:** `admin@peliculas.com` / `123`

> En Vercel la base SQLite se guarda en `/tmp`, así que se reinicia (con dos películas de ejemplo) en cada arranque en frío.

---

## Requisitos previos

- **Python 3.9** o superior instalado en tu sistema.
- **Git** instalado.

---

## Instrucciones para levantar el proyecto

### 1. Clonar el repositorio (si aún no lo tienes localmente)

```bash
git clone https://github.com/VicRa2004/fastapi-peliculas.git
cd fastapi-peliculas
```

---

### 2. Crear y activar el entorno virtual

#### En macOS / Linux:

```bash
# Crear entorno virtual
python3 -m venv venv

# Activar entorno virtual
source venv/bin/activate
```

#### En Windows:

- **Usando PowerShell:**
  ```powershell
  # Crear entorno virtual
  python -m venv venv

  # Activar entorno virtual
  venv\Scripts\Activate.ps1
  ```
  > *Nota: Si PowerShell arroja un error de ejecución de scripts, ejecuta primero en tu terminal: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`*

- **Usando Símbolo del sistema (CMD):**
  ```cmd
  # Crear entorno virtual
  python -m venv venv

  # Activar entorno virtual
  venv\Scripts\activate.bat
  ```

---

### 3. Instalar dependencias

Una vez activado el entorno virtual, instala las librerías necesarias con:

```bash
pip install -r requirements.txt
```

---

### 4. Ejecutar el servidor de desarrollo

Inicia el servidor local con recarga automática:

```bash
uvicorn main:app --reload
```

El servidor estará corriendo en: **`http://127.0.0.1:8000`** (el frontend se sirve en la raíz).

---

## Documentación interactiva de la API

FastAPI genera documentación interactiva automáticamente. Con el servidor corriendo, puedes acceder a:

- **Swagger UI:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## Despliegue en Vercel

Vercel detecta FastAPI automáticamente (`main.py` con `app`) e instala `requirements.txt`; la carpeta `public/` se sirve como contenido estático.

```bash
npx vercel --prod
```
