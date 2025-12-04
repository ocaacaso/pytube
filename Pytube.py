import yt_dlp
import threading
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox
import platform
import customtkinter as ctk

# Variabile globale per passare la percentuale dal thread al grafico
current_progress = 0

# --- LOGICA (AGGIORNATA CON PROGRESS BAR) ---
def progress_hook(d):
    global current_progress
    if d['status'] == 'downloading':
        try:
            # Calcola la percentuale
            total = d.get('total_bytes') or d.get('total_bytes_estimate')
            downloaded = d.get('downloaded_bytes')
            if total:
                p = downloaded / total
                current_progress = p # Valore da 0.0 a 1.0
        except:
            pass
    elif d['status'] == 'finished':
        current_progress = 1.0

def scarica_media(url, save_dir, tipo):
    global current_progress
    current_progress = 0 
    
    if platform.system() == "Windows":
        ffmpeg_filename = 'ffmpeg.exe'
    else:
        ffmpeg_filename = 'ffmpeg'
    
    if getattr(sys, 'frozen', False):
        # Se siamo in un .exe compilato
        base_path = sys._MEIPASS
    else:
        # --- MODIFICA CRUCIALE ---
        # Usa il percorso fisico del file .py, non la cartella di lavoro corrente
        base_path = os.path.dirname(os.path.abspath(__file__))
        
    ffmpeg_path = os.path.join(base_path, ffmpeg_filename)

    save_path = os.path.join(save_dir, '%(title)s.%(ext)s')

    # Opzioni comuni
    common_opts = {
        'ffmpeg_location': ffmpeg_path,
        'ignoreerrors': True, 'quiet': False, 'no_warnings': True,
        'progress_hooks': [progress_hook], # Aggiungiamo l'hook qui
    }

    if tipo == "Audio":
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': save_path,
            'postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': 'mp3','preferredquality': '192'}],
            **common_opts
        }
    else:
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best', 
            'merge_output_format': 'mp4',
            'outtmpl': save_path,
            'postprocessors': [{'key': 'FFmpegMetadata', 'add_metadata': True}, {'key': 'FFmpegVideoConvertor', 'preferedformat': 'mp4'}],
            'postprocessor_args': {'merger': ['-c:a', 'aac']},
            **common_opts
        }

    def download_thread():
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            messagebox.showinfo("Completato", "Download terminato!")
        except Exception as e:
            messagebox.showerror("Errore", f"Errore: {e}")
        finally:
            # Ripristina GUI nel thread principale
            app.after(0, reset_gui)

    threading.Thread(target=download_thread).start()

# Funzione per aggiornare la barra (chiamata ciclicamente dalla GUI)
def update_progress_bar():
    progress_bar.set(current_progress)
    if btn_scarica.cget("state") == "disabled":
        # Se stiamo scaricando, controlla di nuovo tra 100ms
        app.after(100, update_progress_bar)

def reset_gui():
    btn_scarica.configure(state="normal", text="⬇ Scarica")
    progress_bar.set(0)

def scegli_cartella():
    folder = filedialog.askdirectory()
    if folder:
        entry_cartella.delete(0, tk.END)
        entry_cartella.insert(0, folder)

def avvia_download():
    url = entry_url.get().strip()
    save_dir = entry_cartella.get().strip()
    tipo = switch_tipo.get()

    if not url or not save_dir:
        messagebox.showwarning("Attenzione", "Campi mancanti!")
        return
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
    
    # Avvia download e aggiornamento GUI
    btn_scarica.configure(state="disabled", text="Scaricamento...")
    update_progress_bar() # Avvia il loop di aggiornamento barra
    scarica_media(url, save_dir, tipo)


# --- GUI DEFINITIVA (Compatta & Con Bordo) ---

ctk.set_appearance_mode("Light") 
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("PyTube")
app.geometry("600x400") # Altezza ridotta per compattezza
app.resizable(False, False)

COLORE_SFONDO = "#FDFCFE"
COLORE_BORDO_ESTETICO = "#D1C4E9" # Un grigio/viola chiaro per il bordo estetico
COLORE_HEADER = "#5E4B8B"
COLORE_INPUT_BG = "#F3E5F5"
COLORE_BTN_SCARICA = "#EDE7F6"
COLORE_TESTO_BTN = "#4527A0"

app.configure(fg_color=COLORE_SFONDO)

# 0. FRAME BORDO ESTETICO (Il "Rettangolo Smussato")
# Questo frame contiene TUTTO il resto e fa da bordo decorativo
main_border_frame = ctk.CTkFrame(app, width=580, height=380, corner_radius=30, 
                                 fg_color="transparent", # Sfondo trasparente (vede quello dell'app)
                                 border_width=3, border_color=COLORE_BORDO_ESTETICO)
main_border_frame.pack(fill="both", expand=True, padx=10, pady=10)
# pack_propagate(False) impedisce che si restringa sugli elementi
main_border_frame.pack_propagate(False) 

###########################################################################################################################

# 1. HEADER CARD
header_frame = ctk.CTkFrame(main_border_frame, width=520, height=110, corner_radius=25, fg_color=COLORE_HEADER)
header_frame.pack(pady=(20, 15)) 
header_frame.pack_propagate(False)

label_logo = ctk.CTkLabel(header_frame, text="PyTube", font=("Arial", 32, "bold"), text_color="white")
label_logo.place(x=25, y=60) 

label_shapes = ctk.CTkLabel(header_frame, text="☁ ● ■", font=("Arial", 30), text_color="#7E68A8")
label_shapes.place(x=220, y=35)

###########################################################################################################################

# 2. INPUT URL
frame_url = ctk.CTkFrame(main_border_frame, width=520, height=38, corner_radius=19, fg_color=COLORE_INPUT_BG)
frame_url.pack(pady=(0, 8))
frame_url.pack_propagate(False)

lbl_lock = ctk.CTkLabel(frame_url, text="🔒", text_color="#757575", font=("Arial", 12))
lbl_lock.pack(side="left", padx=(15, 5))

entry_url = ctk.CTkEntry(frame_url, placeholder_text="Incolla qui l'URL...", border_width=0, 
                         fg_color="transparent", text_color="#333", height=35, width=400)
entry_url.pack(side="left", fill="x", expand=True)

lbl_star = ctk.CTkLabel(frame_url, text="☆", text_color="#757575", font=("Arial", 14))
lbl_star.pack(side="right", padx=(5, 15))

###########################################################################################################################

# 3. RIGA CARTELLA + SFOGLIA
frame_row_2 = ctk.CTkFrame(main_border_frame, fg_color="transparent", width=520, height=38)
frame_row_2.pack(pady=(0, 12))

frame_search = ctk.CTkFrame(frame_row_2, width=400, height=38, corner_radius=19, fg_color=COLORE_INPUT_BG)
frame_search.pack(side="left", padx=(0, 10))
frame_search.pack_propagate(False)

lbl_menu = ctk.CTkLabel(frame_search, text="≡", text_color="#757575", font=("Arial", 16))
lbl_menu.pack(side="left", padx=(15, 5))

entry_cartella = ctk.CTkEntry(frame_search, placeholder_text="Cartella di destinazione...", border_width=0, 
                              fg_color="transparent", text_color="#333", height=35)
entry_cartella.pack(side="left", fill="x", expand=True)

lbl_lente = ctk.CTkLabel(frame_search, text="🔍", text_color="#757575", font=("Arial", 12))
lbl_lente.pack(side="right", padx=(5, 15))

btn_sfoglia = ctk.CTkButton(frame_row_2, text="Sfoglia", command=scegli_cartella,
                            width=100, height=38, corner_radius=19,
                            fg_color="#E0E0E0", text_color="#333", hover_color="#D6D6D6")
btn_sfoglia.pack(side="right") # Allineato a destra nel frame row

###########################################################################################################################

# 4. TOGGLE E DOWNLOAD
switch_tipo = ctk.CTkSegmentedButton(main_border_frame, values=["Video", "Audio"],
                                     width=200, height=30, corner_radius=15,
                                     selected_color="#5E4B8B", selected_hover_color="#4527A0",
                                     unselected_color="#EDE7F6", unselected_hover_color="#E1BEE7",
                                     text_color="white")
switch_tipo.set("Video")
switch_tipo.pack(pady=(0, 10))

btn_scarica = ctk.CTkButton(main_border_frame, text="Scarica", command=avvia_download,
                            width=180, height=40, corner_radius=20,
                            fg_color=COLORE_BTN_SCARICA, text_color=COLORE_TESTO_BTN, 
                            hover_color="#D1C4E9", font=("Arial", 14, "bold"))
btn_scarica.pack(pady=(0, 15))

###########################################################################################################################

# 5. PROGRESS BAR (Dentro al bordo, in fondo)
# La progress bar sostituisce la linea decorativa
progress_bar = ctk.CTkProgressBar(main_border_frame, width=500, height=6, corner_radius=3,
                                  progress_color="#7E57C2", fg_color="#EDE7F6")
progress_bar.set(0) # Inizia a 0
progress_bar.pack(side="bottom", pady=20)

app.mainloop()