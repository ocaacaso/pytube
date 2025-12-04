import yt_dlp
import threading
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, font
import platform 

def scarica_media(url, save_dir, tipo):

    # Determina il nome del file ffmpeg in base al sistema operativo
    if platform.system() == "Windows":
        ffmpeg_filename = 'ffmpeg.exe'
    else:
        ffmpeg_filename = 'ffmpeg'
    
    if getattr(sys, 'frozen', False):
        ffmpeg_path = os.path.join(sys._MEIPASS, ffmpeg_filename) 
    else:
        ffmpeg_path = os.path.join(os.getcwd(), ffmpeg_filename)

    save_path = os.path.join(save_dir, '%(title)s.%(ext)s')

    if tipo == "audio":
        # --- CONFIGURAZIONE AUDIO (MP3) ---
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': save_path,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'ffmpeg_location': ffmpeg_path,
            'ignoreerrors': True,
            'quiet': False,
            'no_warnings': True,
        }
    else:
        # --- CONFIGURAZIONE VIDEO (MP4 + AAC) ---
        ydl_opts = {
            # 1. Cerca video MP4 e audio M4A (che è AAC) nativi
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            
            # 2. Se li scarica separati, uniscili in un MP4
            'merge_output_format': 'mp4',
            
            'outtmpl': save_path,
            'postprocessors': [
                {
                    'key': 'FFmpegMetadata', 
                    'add_metadata': True
                },
                # NOTA: Ho rimosso 'FFmpegExtractAudio' da qui perché cancellava il video!
                
                # Questo assicura che il contenitore finale sia MP4
                {
                    'key': 'FFmpegVideoConvertor',
                    'preferedformat': 'mp4',
                }
            ],
            # 3. Forziamo FFmpeg a convertire l'audio in AAC se per caso arriva in formato Opus o altro
            'postprocessor_args': {
                'merger': ['-c:a', 'aac'] 
            },
            'ffmpeg_location': ffmpeg_path,
            'ignoreerrors': True,
            'quiet': False,
            'no_warnings': True,
        }

    def download():
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            messagebox.showinfo("Completato", "Download terminato!")
        except Exception as e:
            messagebox.showerror("Errore", f"Errore durante il download: {e}")

    threading.Thread(target=download).start()

def scegli_cartella():
    folder = filedialog.askdirectory()
    if folder:
        cartella_var.set(folder)

def avvia_download():
    url = url_var.get().strip()
    save_dir = cartella_var.get().strip()
    tipo = tipo_var.get()

    if not url or not save_dir:
        messagebox.showwarning("Attenzione", "Inserisci URL e cartella di salvataggio!")
        return

    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    scarica_media(url, save_dir, tipo)

# GUI
root = tk.Tk()
root.title("Pytube")
root.geometry("600x460")
root.configure(bg="#2E7D32") 

available_fonts = font.families()
custom_font = ("Monocraft", 12) if "Monocraft" in available_fonts else ("Arial", 12)

url_var = tk.StringVar()
cartella_var = tk.StringVar()
tipo_var = tk.StringVar(value="audio")

tk.Label(root, text="Pytube", font=("Monocraft", 18) if "Monocraft" in available_fonts else ("Arial", 18),
         bg="#2E7D32", fg="white").pack(pady=10)

tk.Label(root, text="URL YouTube:", font=custom_font, bg="#2E7D32", fg="white").pack(pady=5)
tk.Entry(root, textvariable=url_var, width=50, font=custom_font).pack(pady=5)

tk.Label(root, text="Cartella di salvataggio:", font=custom_font, bg="#2E7D32", fg="white").pack(pady=5)
frame_cartella = tk.Frame(root, bg="#2E7D32")
frame_cartella.pack(pady=5)
tk.Entry(frame_cartella, textvariable=cartella_var, width=35, font=custom_font).pack(side=tk.LEFT, padx=5)
tk.Button(frame_cartella, text="Sfoglia", command=scegli_cartella, font=custom_font, bg="#66BB6A", fg="white").pack(side=tk.LEFT)

tk.Label(root, text="Tipo download:", font=custom_font, bg="#2E7D32", fg="white").pack(pady=10)
tk.Radiobutton(root, text="Audio (MP3)", variable=tipo_var, value="audio", font=custom_font, bg="#2E7D32", fg="white").pack()
tk.Radiobutton(root, text="Video (MP4)", variable=tipo_var, value="video", font=custom_font, bg="#2E7D32", fg="white").pack()

tk.Button(root, text="Scarica", command=avvia_download, font=("Monocraft", 14) if "Monocraft" in available_fonts else ("Arial", 14),
          bg="#388E3C", fg="white", width=20).pack(pady=20)

root.mainloop()