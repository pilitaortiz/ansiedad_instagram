# POC — Instagram y ansiedad
**Universidad de Palermo · 2026**

## Archivos necesarios
- `app.py` — aplicación Streamlit
- `requirements.txt` — dependencias
- `modelo_ansiedad_instagram.pkl` — modelo entrenado (generado en el Colab)

## Cómo publicar en Streamlit Cloud (gratis, 5 minutos)

### Paso 1 — Crear repositorio en GitHub
1. Andá a github.com e iniciá sesión (o creá cuenta gratis)
2. Click en "New repository"
3. Nombre: `poc-instagram-ansiedad`
4. Público, sin README
5. Click "Create repository"

### Paso 2 — Subir los archivos
En la página del repo, click "uploading an existing file" y subí:
- `app.py`
- `requirements.txt`
- `modelo_ansiedad_instagram.pkl`

### Paso 3 — Publicar en Streamlit Cloud
1. Andá a share.streamlit.io
2. Iniciá sesión con tu cuenta de GitHub
3. Click "New app"
4. Seleccioná tu repo `poc-instagram-ansiedad`
5. Main file: `app.py`
6. Click "Deploy"

En 2-3 minutos tenés una URL pública para compartir.

## Configurar Google Sheets (opcional, para guardar respuestas)

### Crear la hoja
1. Creá una Google Sheet nueva
2. En la primera fila poné los encabezados:
   `timestamp | edad | genero | situacion | tiempo_uso | comparacion_social | busqueda_validacion | uso_sin_proposito | gad7_total | gad7_categoria | prediccion_modelo`
3. Copiá la URL de la hoja

### Crear cuenta de servicio
1. Andá a console.cloud.google.com
2. Creá un proyecto nuevo
3. Habilitá Google Sheets API y Google Drive API
4. En "Credenciales" → "Cuenta de servicio" → creá una
5. Descargá el JSON de credenciales

### Configurar Streamlit secrets
En Streamlit Cloud, en tu app → Settings → Secrets, pegá:

```toml
sheet_url = "https://docs.google.com/spreadsheets/d/TU_ID_AQUI/edit"

[gcp_service_account]
type = "service_account"
project_id = "tu-proyecto"
private_key_id = "..."
private_key = "-----BEGIN RSA PRIVATE KEY-----\n...\n-----END RSA PRIVATE KEY-----\n"
client_email = "tu-cuenta@tu-proyecto.iam.gserviceaccount.com"
client_id = "..."
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
```

### Compartir la hoja con la cuenta de servicio
En la Google Sheet, click "Compartir" y agregá el email de la cuenta de servicio con permisos de editor.
