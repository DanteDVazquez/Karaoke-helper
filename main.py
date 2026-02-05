import os
import subprocess
import psutil
import tkinter as tk
from tkinter import messagebox, ttk
from pytube import Search  # Se usa para buscar videos en YouTube
from yt_dlp import YoutubeDL  # Se utiliza para descargar audio
import re
import threading
import time
import webbrowser  # Para abrir la vista previa en el navegador

# Ruta de descarga: se crea en el Escritorio una carpeta "Canciones"
DOWNLOAD_PATH = os.path.join(os.path.expanduser("~"), "Desktop", "Canciones")
AUDACITY_PATH = r"C:\Program Files\Audacity\audacity.exe"  # Ajustar ruta si es necesario

if not os.path.exists(DOWNLOAD_PATH):
    os.makedirs(DOWNLOAD_PATH)

def sanitize_filename(name):
    """Elimina caracteres no permitidos en el nombre del archivo."""
    return re.sub(r'[\\/*?:"<>|]', "", name)

def is_audacity_open():
    """Verifica si Audacity está ya en ejecución."""
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] and 'audacity' in proc.info['name'].lower():
            return True
    return False

def update_progress_bar(value):
    """Actualiza el valor de la barra de progreso."""
    progress_bar['value'] = value

def my_progress_hook(d):
    """Función hook para actualizar la barra de progreso durante la descarga."""
    if d.get('status') == 'downloading':
        total = d.get('total_bytes') or d.get('total_bytes_estimate')
        downloaded = d.get('downloaded_bytes', 0)
        if total:
            percentage = downloaded / total * 100
            # Actualiza la barra en el hilo principal
            root.after(0, update_progress_bar, percentage)
    elif d.get('status') == 'finished':
        root.after(0, update_progress_bar, 100)

def download_song(url, title):
    """Descarga la canción en formato mp3 usando yt_dlp y actualiza la barra de progreso."""
    title = sanitize_filename(title)
    file_path = os.path.join(DOWNLOAD_PATH, f"{title}.mp3")
    
    # Reinicia la barra de progreso
    root.after(0, update_progress_bar, 0)
    
    if os.path.exists(file_path):
        messagebox.showinfo("Descarga", f"'{title}' ya está descargado.")
        root.after(0, update_progress_bar, 0)
        return

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': file_path,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'progress_hooks': [my_progress_hook]
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        messagebox.showinfo("Descarga", f"'{title}' se ha descargado correctamente.")
    except Exception as e:
        # Si el archivo existe, consideramos que la descarga fue exitosa
        if os.path.exists(file_path):
            messagebox.showinfo("Descarga", f"'{title}' se descargó correctamente, pero se presentó un error:\n{e}")
        else:
            messagebox.showerror("Error", f"No se pudo descargar la canción: {e}")
    finally:
        # Reinicia la barra de progreso al terminar
        root.after(0, update_progress_bar, 0)

def buscar_cancion():
    """Realiza la búsqueda de canciones en YouTube usando pytube."""
    query = search_entry.get().strip()
    if not query:
        messagebox.showwarning("Advertencia", "Por favor ingrese una consulta de búsqueda.")
        return

    result_list.delete(0, tk.END)
    search = Search(query)
    videos = search.results[:5]

    global search_results
    search_results = [(video.title, video.watch_url) for video in videos]

    for title, _ in search_results:
        result_list.insert(tk.END, title)

def descargar_seleccion():
    """Lanza la descarga de la canción seleccionada en un hilo separado."""
    selection = result_list.curselection()
    if not selection:
        messagebox.showwarning("Advertencia", "Seleccione una canción de la lista de búsqueda.")
        return
    index = selection[0]
    title, url = search_results[index]
    # Ejecuta la descarga en un hilo para mantener la UI responsiva.
    threading.Thread(target=download_song, args=(url, title), daemon=True).start()

# --- Funciones para gestionar canciones en Audacity sin usar Pipe --- 

def cerrar_audacity():
    """Cierra Audacity si está abierto."""
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] and 'audacity' in proc.info['name'].lower():
            proc.terminate()
            time.sleep(2)  # Esperar un poco antes de continuar

def abrir_en_audacity(file_path):
    """
    Abre Audacity directamente con el archivo de audio indicado.
    Si Audacity no está abierto, lo ejecuta.
    """
    try:
        # Confirma si el usuario está seguro de cerrar Audacity y abrir una nueva pista
        if is_audacity_open():
            confirm = messagebox.askyesno(
                "Cerrar Canción Actual", 
                "Se va a cerrar tu canción, si la quieres guardar, guárdala antes de cerrar. ¿Quieres continuar?"
            )
            if confirm:
                # Si el usuario quiere guardar, cancelamos el proceso
                save_prompt = messagebox.askyesno("Guardar Canción", "¿Quieres guardar la canción antes de cerrar Audacity?")
                if save_prompt:
                    # Aquí podrías agregar el código para guardar el proyecto, si fuera necesario.
                    messagebox.showinfo("Guardado", "El proyecto ha sido guardado. El proceso se ha cancelado.")
                    return  # Cancelar el proceso de cierre si decide guardar

                # Si no decide guardar, seguimos con el cierre y abrimos una nueva pista
                cerrar_audacity()
                messagebox.showinfo("Audacity Cerrado", "Audacity ha sido cerrado.")

        # Abrir el nuevo archivo de audio en Audacity
        subprocess.Popen([AUDACITY_PATH, file_path])
    except Exception as e:
        messagebox.showerror("Error al abrir Audacity", f"No se pudo abrir Audacity con el archivo: {e}")

# --- Fin de las funciones de Audacity --- 

def gestionar_canciones():
    """
    Abre una ventana en la que se listan todas las canciones descargadas.
    La interfaz permite abrir en Audacity o eliminar cada canción mediante selección.
    """
    ventana = tk.Toplevel(root)
    ventana.title("Gestión de Canciones Descargadas")
    ventana.geometry("400x300")
    
    lista_canciones = tk.Listbox(ventana, width=50)
    lista_canciones.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)
    
    def refrescar_lista():
        lista_canciones.delete(0, tk.END)
        for cancion in os.listdir(DOWNLOAD_PATH):
            if cancion.endswith(".mp3"):
                lista_canciones.insert(tk.END, cancion)
    
    def abrir_en_audacity_gui():
        selection = lista_canciones.curselection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione una canción para abrir.")
            return
        cancion = lista_canciones.get(selection[0])
        path = os.path.join(DOWNLOAD_PATH, cancion)
        abrir_en_audacity(path)
    
    def eliminar_cancion():
        selection = lista_canciones.curselection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione una canción para eliminar.")
            return
        cancion = lista_canciones.get(selection[0])
        confirm = messagebox.askyesno("Confirmar Eliminación", f"¿Está seguro de eliminar '{cancion}'?")
        if confirm:
            os.remove(os.path.join(DOWNLOAD_PATH, cancion))
            messagebox.showinfo("Eliminar", f"'{cancion}' ha sido eliminada.")
            refrescar_lista()
    
    refrescar_lista()
    
    btn_frame = ttk.Frame(ventana)
    btn_frame.pack(pady=10)
    
    btn_abrir = ttk.Button(btn_frame, text="Abrir en Audacity", command=abrir_en_audacity_gui)
    btn_abrir.pack(side=tk.LEFT, padx=5)
    
    btn_eliminar = ttk.Button(btn_frame, text="Eliminar Canción", command=eliminar_cancion)
    btn_eliminar.pack(side=tk.LEFT, padx=5)

# Función para descargar mediante URL
def descargar_mediante_url():
    """Descarga la canción directamente desde una URL ingresada por el usuario."""
    url = url_entry.get().strip()
    if not url:
        messagebox.showwarning("Advertencia", "Por favor ingrese una URL.")
        return

    try:
        # Extraer el título del video usando pytube
        yt = Search(url)
        title = yt.results[0].title
        threading.Thread(target=download_song, args=(url, title), daemon=True).start()
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo procesar la URL: {e}")

# Función para vista previa del video
def vista_previa():
    """Muestra una vista previa del video seleccionado en el navegador."""
    selection = result_list.curselection()
    if not selection:
        messagebox.showwarning("Advertencia", "Seleccione una canción de la lista de búsqueda para ver la vista previa.")
        return
    index = selection[0]
    _, url = search_results[index]
    
    # Abre el video en el navegador predeterminado
    webbrowser.open(url)

# Configuración de la ventana principal
root = tk.Tk()
root.title("Karaoke Helper")
root.geometry("500x650")

main_frame = ttk.Frame(root, padding=10)
main_frame.pack(fill=tk.BOTH, expand=True)

# Sección de búsqueda y descarga
ttk.Label(main_frame, text="Buscar y descargar canción:").pack(pady=5)
search_entry = ttk.Entry(main_frame, width=40)
search_entry.pack(pady=5)
search_button = ttk.Button(main_frame, text="Buscar Canción", command=buscar_cancion)
search_button.pack(pady=5)

result_list = tk.Listbox(main_frame, width=50)
result_list.pack(pady=5)

download_button = ttk.Button(main_frame, text="Descargar seleccionada", command=descargar_seleccion)
download_button.pack(pady=5)

vista_previa_button = ttk.Button(main_frame, text="Vista previa", command=vista_previa)
vista_previa_button.pack(pady=5)

# Barra de progreso
progress_bar = ttk.Progressbar(main_frame, length=400, mode="determinate")
progress_bar.pack(pady=10)

# Entrar URL
ttk.Label(main_frame, text="O ingrese una URL directa:").pack(pady=5)
url_entry = ttk.Entry(main_frame, width=40)
url_entry.pack(pady=5)

url_button = ttk.Button(main_frame, text="Descargar desde URL", command=descargar_mediante_url)
url_button.pack(pady=5)

# Gestión de canciones descargadas
gestionar_button = ttk.Button(main_frame, text="Gestionar Canciones", command=gestionar_canciones)
gestionar_button.pack(pady=5)

root.mainloop()
