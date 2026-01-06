
from tkinter import *
from PIL import Image, ImageTk
from tkinter import ttk
import subprocess
import os
import json
import shared_data
import sys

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
purple_line.pack(side=TOP, fill=X, padx=12, pady=(6, 5))
content_frame = Frame(calculator, bg="#D9D9D9")
content_frame.pack(fill=BOTH, expand=True, padx=20, pady=(0, 0))

#(Time served section)----------------------------------------------------------------------------------------------------------------------
# Validation function: Only allow up to 2-digit integers
def validate_two_digit_int(value):
    return value.isdigit() and len(value) <= 2 or value == ""

validate_cmd = calculator.register(validate_two_digit_int)

# Label asking the question
Label(content_frame,
      text="Enter the duration of time you have already served so far:",
      font=("Arial", 11),
      bg="#D9D9D9",
      fg="#073472",
      anchor="w").pack(anchor="w", pady=(0, 0))

# Entry fields for Years, Months, Days
served_years_entry = Entry(calculator,
                           font=("Arial", 11),
                           width=10,
                           validate="key",
                           validatecommand=(validate_cmd, "%P"))
served_years_entry.place(in_=content_frame, x=0, y=50)

served_months_entry = Entry(calculator,
                            font=("Arial", 11),
                            width=10,
                            validate="key",
                            validatecommand=(validate_cmd, "%P"))
served_months_entry.place(in_=content_frame, x=140, y=50)

served_days_entry = Entry(calculator,
                          font=("Arial", 11),
                          width=10,
                          validate="key",
                          validatecommand=(validate_cmd, "%P"))
served_days_entry.place(in_=content_frame, x=280, y=50)

# Labels for units
Label(content_frame, text="Years", font=("Arial", 9), bg="#E0E0E0", width=10).place(x=0, y=25)
Label(content_frame, text="Months", font=("Arial", 9), bg="#E0E0E0", width=10).place(x=140, y=25)
Label(content_frame, text="Days", font=("Arial", 9), bg="#E0E0E0", width=10).place(x=280, y=25)

# (SENTENCE TYPE)-----------------------------------------------------------------------------------------------------------------------------

# Label asking the question
Label(calculator,
      text="Was this sentence ordered by the court to run concurrently, consecutively, or as part of an aggregate sentence?",
      font=("Arial", 10),
      bg="#D9D9D9",
      fg="#073472",
      wraplength=440,
      justify="left").place(x=20, y=250)

# Variable to hold the selected option
sentence_type_var = StringVar(value="")  # Default: none selected

# Radio buttons (neatly spaced below the label)
Radiobutton(calculator,
            text="Concurrent — Served at the same time as other sentence(s)",
            variable=sentence_type_var,
            value="Concurrent",
            bg="#D9D9D9",
            font=("Arial", 9),
            anchor="w",
            wraplength=440,
            justify="left").place(x=20, y=275)

Radiobutton(calculator,
            text="Consecutive — Served one after another, added to other sentence(s)",
            variable=sentence_type_var,
            value="Consecutive",
            bg="#D9D9D9",
            font=("Arial", 9),
            anchor="w",
            wraplength=440,
            justify="left").place(x=20, y=300)

Radiobutton(calculator,
            text="Aggregate — Combined into a single overall sentence for multiple offences",
            variable=sentence_type_var,
            value="Aggregate",
            bg="#D9D9D9",
            font=("Arial", 9),
            anchor="w",
            wraplength=440,
            justify="left").place(x=20, y=325)

Radiobutton(calculator,
            text="Not sure",
            variable=sentence_type_var,
            value="Not sure",
            bg="#D9D9D9",
            font=("Arial", 9),
            anchor="w").place(x=20, y=350)

# --- BOTTOM BUTTON BAR -----------------------------------------------------------------------------------------------------------------------------
bottom_bar = Frame(calculator, bg="#D9D9D9")
bottom_bar.pack(side=BOTTOM, fill=X, pady=10)

# (CLEAR BUTTON) ----------------------------------------------------------------------------------------------------------------------------

def clear_all():
    # Example fields to reset (replace or expand with your actual widgets)
    served_years_entry.delete(0, END)
    served_months_entry.delete(0, END)
    served_days_entry.delete(0, END)
    sentence_type_var.set("")  # Reset radio button selection

    # Hide help box if visible
    global help_visible
    if help_visible:
        help_box.pack_forget()
        help_visible = False
        help_button.config(text="Help ❓")

clear_button = Button(
    bottom_bar,
    text="Clear All",
    font=("Arial", 12, "bold"),
    fg="white",
    bg="#d9534f",
    activebackground="#ffffff",
    command=clear_all,
    width=10
)
clear_button.pack(side=LEFT, padx=5)

# (SUBMIT BUTTON) ---------------------------------------------------------------------------------------------------------------------------

def int_or_zero(entry: Entry) -> int:
    s = entry.get().strip()
    return int(s) if s.isdigit() else 0

def load_user_data_json(filename="user_data.json") -> dict:
    current_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(current_dir, filename)
    if not os.path.exists(json_path):
        return {}
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_user_data_json(data: dict, filename="user_data.json") -> None:
    current_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(current_dir, filename)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def go_to_next_page():
    # 0) Load whatever was saved by identity_details / SNPP screens
    data = load_user_data_json()

    # 1) Ensure structure exists (prevents KeyErrors)
    data.setdefault("identity", {})
    data.setdefault("inputs", {"snpp_offenses": [], "nonsnpp_offenses": []})

    # 2) Save time served + sentence type into the JSON payload
    data["time_served"] = {
        "years": int_or_zero(served_years_entry),
        "months": int_or_zero(served_months_entry),
        "days": int_or_zero(served_days_entry),
    }
    data["sentence_type"] = sentence_type_var.get().strip()

    # 3) Save back to JSON
    save_user_data_json(data)

    # 4) Move forward
    calculator.destroy()
    script_path = os.path.join(current_dir, "loading_screen.py")
    subprocess.Popen([sys.executable, script_path])

submit_button = Button(
    bottom_bar,
    text="Submit",
    font=("Arial", 12, "bold"),
    fg="white",
    bg="#4CAF50",
    activebackground="#388E3C",
    command=go_to_next_page,
    width=10
)
submit_button.pack(side=RIGHT, padx=5)


def int_or_zero(entry: Entry) -> int:
    s = entry.get().strip()
    return int(s) if s.isdigit() else 0

# (HELP BUTTON) -----------------------------------------------------------------------------------------------------------------------------

# Toggle Help Message
help_visible = False

def toggle_help():
    global help_visible
    if help_visible:
        help_box.place_forget()
        help_visible = False
        help_button.config(text="Help ❓")
    else:
        help_box.place(x=150, y=500)
        help_visible = True
        help_button.config(text="Hide Help ❌")

help_box = Label(calculator,
                 text="""💬 Need help? 
• Fill out all the required fields. 
• MIN = your offender ID (8 digits).
• DOB = dd/mm/yyyy format.
• Full Name = must match official ID.
• Select your correctional centre from the list.
• Click Submit when ready.""",
                 font=("Arial", 11),
                 justify="left",
                 wraplength=400,
                 bg="#ffffff",
                 fg="#333333",
                 bd=2,
                 relief="groove",
                 padx=10,
                 pady=10)

help_button = Button(
    bottom_bar,
    text="Help ❓",
    font=("Arial", 11, "bold"),
    command=toggle_help,
    fg="white",
    bg="#007BFF",
    activebackground="#0056b3",
    width=10
)
help_button.pack(side=LEFT, padx=5)

#(Previose Page)--------------------------------------------------------------------------------------------------------------------------------------
def go_to_previous_page():
    calculator.destroy()  # Close current window
    subprocess.run(["python", "welcome_page.py"])  # Replace with your actual file name

previous_button = Button(
    bottom_bar,
    text="Previous Page",
    font=("Arial", 12, "bold"),
    fg="white",
    bg="#6c757d",
    activebackground="#5a6268",
    command=go_to_previous_page,
    width=15   # 👈 wider than others
)
previous_button.pack(side=LEFT, padx=5)


current_dir = os.path.dirname(os.path.abspath(__file__))
json_path = os.path.join(current_dir, "user_data.json")
print("USING JSON PATH:", json_path)

current_dir = os.path.dirname(os.path.abspath(__file__))
json_path = os.path.join(current_dir, "user_data.json")
print("USING JSON PATH:", json_path)

calculator.mainloop()