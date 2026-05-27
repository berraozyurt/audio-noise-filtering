import tkinter as tk
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from functools import partial
import threading
import pygame
import os
from pathlib import Path
import fft_analysis
import filter_apply

pygame.mixer.init()

BASE_DIR = Path(__file__).resolve().parent
DATA_NOISY = BASE_DIR / "data" / "noisy"
DATA_ORIGINAL = BASE_DIR / "data" / "original"

# Global veri
last_analysis_data = {}

def play_wav(path):
    def _play():
        try:
            pygame.mixer.music.load(str(path))
            pygame.mixer.music.play()
        except Exception as e:
            messagebox.showerror("Ses Hatası", str(e))
    threading.Thread(target=_play, daemon=True).start()

def process_and_display(filename, scrollable_frame, filename_label, show_compare_button):
    for widget in scrollable_frame.winfo_children():
        widget.destroy()

    filename_label.config(text=f"Seçilen Dosya: {filename}")

    data1 = fft_analysis.analyze_pair(filename)
    data2 = filter_apply.process_file(filename)

    if data1 is None or data2 is None:
        messagebox.showerror("Hata", "Veriler alınamadı.")
        return

    global last_analysis_data
    last_analysis_data = {
        "filename": filename,
        "original": data1["original"],
        "noisy": data1["noisy"],
        "filtered": data2["filtered"],
        "time": data2["time"],
        "original_fft": data1["fft_original"],
        "noisy_fft": data1["fft_noisy"],
        "filtered_fft": data2["fft_filtered"],
        "freqs": data2["freqs"],
        "path_filtered": data2["path"],
        "path_original": DATA_ORIGINAL / filename,
        "path_noisy": DATA_NOISY / filename
    }

    show_compare_button()

    signal_sets = [
        ("Original", data1["time"], data1["original"], data1["freqs"], data1["fft_original"], DATA_ORIGINAL / filename),
        ("Noisy", data1["time"], data1["noisy"], data1["freqs"], data1["fft_noisy"], DATA_NOISY / filename),
        ("Filtered", data2["time"], data2["filtered"], data2["freqs"], data2["fft_filtered"], data2["path"]),
    ]

    for label, time, signal, freqs, fft_vals, audio_path in signal_sets:
        row = tk.Frame(scrollable_frame, bg="#121212")
        row.pack(pady=10)

        fig, axs = plt.subplots(1, 2, figsize=(5.5, 2), facecolor="#1e1e1e")
        axs[0].plot(time, signal, color="cyan")
        axs[0].set_title(f"{label} - Time", color="white")
        axs[0].tick_params(colors="white")
        axs[0].set_facecolor("#1e1e1e")

        axs[1].plot(freqs, fft_vals, color="magenta")
        axs[1].set_title(f"{label} - Freq", color="white")
        axs[1].tick_params(colors="white")
        axs[1].set_facecolor("#1e1e1e")

        for ax in axs:
            ax.set_xlabel("Time / Freq", color="white")
            ax.set_ylabel("Amp / Mag", color="white")

        plt.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=row)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.LEFT)

        btn = tk.Button(row, text=f"🔊 {label} Dinle", command=partial(play_wav, audio_path),
                        bg="#333", fg="white", font=("Segoe UI", 10), width=18)
        btn.pack(side=tk.LEFT, padx=20)

def open_comparison_menu(root):
    win = tk.Toplevel(root)
    win.title("Karşılaştırma Seçimi")
    win.configure(bg="#121212")
    win.geometry("400x200")

    tk.Label(win, text="Karşılaştırmak istediğiniz sinyali seçin:",
             fg="white", bg="#121212", font=("Segoe UI", 11)).pack(pady=15)

    tk.Button(win, text="Original vs Filtered", width=30,
              command=lambda: [win.destroy(), show_comparison("Original", root)]).pack(pady=5)

    tk.Button(win, text="Noisy vs Filtered", width=30,
              command=lambda: [win.destroy(), show_comparison("Noisy", root)]).pack(pady=5)

def show_comparison(source, root):
    win = tk.Toplevel(root)
    win.title(f"{source} vs Filtered Karşılaştırma")
    win.configure(bg="#121212")
    win.geometry("1100x750")

    data = last_analysis_data
    time = data["time"]
    freqs = data["freqs"]

    s1 = data["original"] if source == "Original" else data["noisy"]
    fft1 = data["original_fft"] if source == "Original" else data["noisy_fft"]
    s2 = data["filtered"]
    fft2 = data["filtered_fft"]

    # Zaman
    fig1, ax1 = plt.subplots(figsize=(9, 2.5), facecolor="#1e1e1e")
    ax1.plot(time, s1, label=source, color="cyan", alpha=0.6)
    ax1.plot(time, s2, label="Filtered", color="orange", alpha=0.6)
    ax1.set_facecolor("#1e1e1e")
    ax1.tick_params(colors="white")
    ax1.set_title(f"{source} vs Filtered - Time Domain", color="white")
    ax1.set_xlabel("Time (s)", color="white")
    ax1.set_ylabel("Amplitude", color="white")
    ax1.legend()
    plt.tight_layout()
    canvas1 = FigureCanvasTkAgg(fig1, master=win)
    canvas1.draw()
    canvas1.get_tk_widget().pack(pady=10)

    # Frekans
    fig2, ax2 = plt.subplots(figsize=(9, 2.5), facecolor="#1e1e1e")
    ax2.plot(freqs, fft1, label=source, color="cyan", alpha=0.6)
    ax2.plot(freqs, fft2, label="Filtered", color="orange", alpha=0.6)
    ax2.set_facecolor("#1e1e1e")
    ax2.tick_params(colors="white")
    ax2.set_title(f"{source} vs Filtered - Frequency Domain", color="white")
    ax2.set_xlabel("Frequency (Hz)", color="white")
    ax2.set_ylabel("Magnitude", color="white")
    ax2.legend()
    plt.tight_layout()
    canvas2 = FigureCanvasTkAgg(fig2, master=win)
    canvas2.draw()
    canvas2.get_tk_widget().pack(pady=10)

    tk.Button(win, text="⬅️ Geri Dön", command=win.destroy,
              bg="#444", fg="white", font=("Segoe UI", 10), width=20).pack(pady=15)

def start_gui():
    root = tk.Tk()
    root.title("Ses Filtreleme Arayüzü (Karşılaştırmalı)")
    root.configure(bg="#121212")
    root.geometry("800x720")
    root.protocol("WM_DELETE_WINDOW", root.destroy)

    files = [f for f in os.listdir(DATA_NOISY) if f.endswith(".wav")]
    if not files:
        messagebox.showerror("Hata", "data/noisy klasöründe .wav dosyası yok.")
        return

    current_file = tk.StringVar(value=files[0])

    top = tk.Frame(root, bg="#121212")
    top.pack(pady=10)

    filename_label = tk.Label(root, text="", bg="#121212", fg="white", font=("Segoe UI", 12, "bold"))
    filename_label.pack()

    tk.Label(top, text="Dosya Seç:", fg="white", bg="#121212", font=("Segoe UI", 11)).pack(side=tk.LEFT, padx=5)
    menu = tk.OptionMenu(top, current_file, *files)
    menu.config(bg="#1e1e1e", fg="white")
    menu["menu"].config(bg="#1e1e1e", fg="white")
    menu.pack(side=tk.LEFT, padx=5)

    compare_btn = tk.Button(root, text="📊 Karşılaştır", state=tk.DISABLED,
                            bg="#444", fg="white", font=("Segoe UI", 10), width=20,
                            command=lambda: open_comparison_menu(root))
    compare_btn.pack(pady=5)

    def show_button():
        compare_btn.config(state=tk.NORMAL)

    tk.Button(top, text="🎛️ Filtrele ve Göster",
              command=lambda: process_and_display(current_file.get(), scrollable_frame, filename_label, show_button),
              bg="#444", fg="white", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT, padx=10)

    canvas_frame = tk.Frame(root, bg="#121212")
    canvas_frame.pack(fill=tk.BOTH, expand=True, pady=10)

    canvas = tk.Canvas(canvas_frame, bg="#121212", highlightthickness=0)
    scrollbar = tk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="#121212")

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(
            scrollregion=canvas.bbox("all")
        )
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    root.mainloop()

if __name__ == "__main__":
    start_gui()
