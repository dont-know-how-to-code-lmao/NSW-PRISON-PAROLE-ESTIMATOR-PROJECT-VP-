
from tkinter import *
from tkinter import ttk
import time
import threading
from PIL import Image, ImageTk
import subprocess
import sys
import os
import json
from Calculator_Calculations import calculate_all

# --- Main Window Setup ---
calculator = Tk()
# --- window setup ---------------------------------------------------------------------------------------------------------------------------------------------
calculator.title("PAROLE/PRISON SENTENCE TOOL")
calculator.geometry("600x730")
calculator.configure(bg="#D9D9D9")
calculator.resizable(True, True)  # allow resizing

current_dir = os.path.dirname(os.path.abspath(__file__))

# --- HEADER CONTAINER (holds logo + title + purple line) ----------------------------------------------------------------------------------------------------
header_container = Frame(calculator, bg="#D9D9D9")
header_container.pack(side=TOP, fill=X)

# Row 1: logo + (optional) title text
top_row = Frame(header_container, bg="#D9D9D9")
top_row.pack(side=TOP, fill=X, padx=12, pady=(10, 6))

# LOGO ONLY (top-left)
logo_path = os.path.join(current_dir, "logo.png")  # <- make a logo-only PNG
logo_img = Image.open(logo_path)

# optional: scale logo to a nice size (keep aspect)
logo_img = logo_img.resize((130, 130))  # adjust to taste
logo_photo = ImageTk.PhotoImage(logo_img)

logo_label = Label(top_row, image=logo_photo, bg="#D9D9D9", bd=0)
logo_label.image = logo_photo
logo_label.pack(side=LEFT, anchor="nw")

# OPTIONAL: Title text to the right of the logo (delete if you don't want it)
title_label = Label(
    top_row,
    text="NSW Parole Eligibility /\nPrison Sentence\nEstimator",
    bg="#D9D9D9",
    fg="#073472",
    font=("Arial", 28),
    justify="left"
)
title_label.pack(side=LEFT, anchor="nw", padx=(18, 0))

# Row 2: PURPLE LINE (stretches with window)
purple_line = Frame(header_container, bg="#073472", height=3)
purple_line.pack(side=TOP, fill=X, padx=12, pady=(6, 10))

# --- Loading UI (Progress Bar + % Label) ---
percent_label = Label(calculator,
                      text="0%",
                      font=("Arial", 14),
                      bg="#D9D9D9",
                      fg="#4CAF50")
percent_label.place(relx=0.5, y=160, anchor="n")

progress = ttk.Progressbar(calculator,
                           orient="horizontal",
                           length=300,
                           mode="determinate")
progress.place(relx=0.5, y=190, anchor="n")

# --- Function to Animate Progress ---
progress_value = 0

def update_progress():
    global progress_value
    progress_value += 1

    progress["value"] = progress_value
    percent_label.config(text=f"{progress_value}%")

    if progress_value < 100:
        calculator.after(30, update_progress)  # keep animating
    else:
        # Run calculations once loading completes
        try:
            run_calculations_and_save()
        except Exception as e:
            percent_label.config(text="Error")
            print("Calculation error:", e)
            calculator.after(2000, calculator.destroy)
            return

        # Open results
        script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.py")
        subprocess.Popen([sys.executable, script_path])

        # Close loading screen
        calculator.destroy()

# Start animation
update_progress()

def load_user_data():
    json_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "user_data.json")
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f), json_path

def save_user_data(json_path, data):
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def run_calculations_and_save():
    # Load saved inputs
    user_data, json_path = load_user_data()

    # Run calculations (replace with your real function)
    results = calculate_all(user_data)  # <- implement in Calculator_Calculations.py

    # Save results back into same file
    user_data["results"] = results
    save_user_data(json_path, user_data)

current_dir = os.path.dirname(os.path.abspath(__file__))
json_path = os.path.join(current_dir, "user_data.json")
print("USING JSON PATH:", json_path)

calculator.mainloop()




