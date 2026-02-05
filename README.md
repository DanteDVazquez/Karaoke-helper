# Karaoke Helper 

Aplicación de escritorio desarrollada en **Python** para buscar, descargar y gestionar archivos de audio de manera simple e intuitiva, pensada para prácticas de **karaoke, canto y edición de audio**.

El proyecto integra búsqueda en YouTube, descarga y conversión de audio, gestión de archivos locales y apertura directa en **Audacity**, todo desde una interfaz gráfica amigable.

---

## Funcionalidades

- Búsqueda de canciones en YouTube
- Descarga de audio en formato **MP3**
- Barra de progreso en tiempo real
- Vista previa del video en el navegador
- Integración con **Audacity**
- Detección de proceso activo
- Apertura directa de archivos descargados
- Gestión de canciones descargadas
- Listar
- Abrir
- Eliminar
- Descargas en segundo plano usando **threading**
- Manejo de errores y confirmaciones de usuario

---

## Tecnologías utilizadas

- **Python 3**
- **Tkinter** (interfaz gráfica)
- **yt-dlp** (descarga y conversión de audio)
- **pytube** (búsqueda en YouTube)
- **ffmpeg** (postprocesado de audio)
- **psutil** (gestión de procesos)
- **threading / subprocess**

---

## Estructura del proyecto

```
karaoke-helper/
│
├── main.py
├── README.md
├── requirements.txt
└── .gitignore
```

---

## Instalación y ejecución

### 1_ Clonar el repositorio
```bash
git clone https://github.com/tu-usuario/karaoke-helper.git
cd karaoke-helper
```

### 2_ Crear entorno virtual (opcional)
```bash
python -m venv venv
source venv/bin/activate   # Linux / Mac
venv\Scripts\activate      # Windows
```

### 3_ Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4_ Requisitos externos
- **Audacity** instalado
- **FFmpeg** instalado y agregado al PATH

### 5_ Ejecutar la aplicación
```bash
python main.py
```

---

##  Objetivo del proyecto

Proyecto personal orientado a:
- Aplicar Python en un entorno real
- Integrar herramientas externas
- Manejar procesos del sistema operativo
- Implementar concurrencia sin bloquear la UI
- Mejorar experiencia de usuario en apps de escritorio

---

## Notas

- Proyecto con fines educativos.
- El uso del software queda bajo responsabilidad del usuario.

---

## Autor

**Dante Vazquez**  


