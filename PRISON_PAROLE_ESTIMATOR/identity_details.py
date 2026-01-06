from tkinter import *
from PIL import Image, ImageTk
import subprocess
import os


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

# (MIN_NUMBER) ------------------------------------------------------------------------------------------------------------------------------
MIN_label = Label(calculator,
              text="Please Provide your MIN Number*",
              font=("Canva Sans", 12,),
              fg="#073472",
              bg="#D9D9D9")
MIN_label.pack(pady=5, anchor="w", padx=20)

min_var = StringVar()

def limit_min_input(*args):
    value = "".join(ch for ch in min_var.get() if ch.isdigit())
    if value != min_var.get():
        min_var.set(value)
    if len(value) > 8:
        min_var.set(value[:8])

min_var.trace_add("write", limit_min_input)

MIN_entry_box = Entry(calculator,
                      textvariable=min_var,
                      font=("Canva Sans", 14),
                      width=20,
                      bg="#FFFFFF",
                      fg="grey")  # ✅ Start with grey text for consistency
MIN_entry_box.pack(anchor="w", fill=X, padx=20)

# Placeholder handling
min_placeholder = "00000000"
MIN_entry_box.insert(0, min_placeholder)

def min_focus_in(event):
    if MIN_entry_box.get() == min_placeholder:
        MIN_entry_box.delete(0, END)
        MIN_entry_box.config(fg="black")

def min_focus_out(event):
    if MIN_entry_box.get() == "":
        MIN_entry_box.insert(0, min_placeholder)
        MIN_entry_box.config(fg="grey")

MIN_entry_box.bind("<FocusIn>", min_focus_in)
MIN_entry_box.bind("<FocusOut>", min_focus_out)

def clean_entry(entry_widget, placeholder):
    v = entry_widget.get().strip()
    return "" if v == placeholder else v

def limit_input(*args):
    value = "".join(ch for ch in min_var.get() if ch.isdigit())
    min_var.set(value[:8])

# (DATE OF BIRTH) ---------------------------------------------------------------------------------------------------------------------------
placeholder_dob = "dd/mm/yyyy"
dob_var = StringVar()

# Label
DOB_label = Label(calculator,
                  text="Please enter your date of birth (dd/mm/yyyy)*",
                  font=("Canva Sans", 12),
                  fg="#073472",
                  bg="#D9D9D9")
DOB_label.pack(pady=5, anchor="w", padx=20)

# Entry box
DOB_entry_box = Entry(calculator,
                      textvariable=dob_var,
                      font=("Canva Sans", 14),
                      width=20,
                      bg="#FFFFFF",
                      fg="grey")
DOB_entry_box.pack(anchor="w", fill=X, padx=20)
DOB_entry_box.insert(0, placeholder_dob)

# Placeholder behavior
def dob_focus_in(event):
    if DOB_entry_box.get() == placeholder_dob:
        DOB_entry_box.delete(0, END)
        DOB_entry_box.config(fg="black")

def dob_focus_out(event):
    if DOB_entry_box.get() == "":
        DOB_entry_box.insert(0, placeholder_dob)
        DOB_entry_box.config(fg="grey")

DOB_entry_box.bind("<FocusIn>", dob_focus_in)
DOB_entry_box.bind("<FocusOut>", dob_focus_out)

#(FULL NAME)-------------------------------------------------------------------------------------------------------------------------------
placeholder_FN = "EG. Sean Combs"
FN_var = StringVar()

# Label
FN_label = Label(calculator,
                  text="""Please enter your full legal name exactly as it appears on your
official identification (e.g. driver's licence or passport)*""",
                  font=("Canva Sans", 12),
                  fg="#073472",
                  justify=LEFT,
                  bg="#D9D9D9")
FN_label.pack(pady=5, anchor="w", padx=20)

# Entry box
FN_entry_box = Entry(calculator,
                      textvariable=FN_var,
                      font=("Canva Sans", 14),
                      width=20,
                      bg="#FFFFFF",
                      fg="grey")
FN_entry_box.pack(anchor="w", fill=X, padx=20)
FN_entry_box.insert(0, placeholder_FN)

# Placeholder behavior
def FN_focus_in(event):
    if FN_entry_box.get() == placeholder_FN:
        FN_entry_box.delete(0, END)
        FN_entry_box.config(fg="black")

def FN_focus_out(event):
    if FN_entry_box.get() == "":
        FN_entry_box.insert(0, placeholder_FN)
        FN_entry_box.config(fg="grey")

FN_entry_box.bind("<FocusIn>", FN_focus_in)
FN_entry_box.bind("<FocusOut>", FN_focus_out)

#(NAME OF DETENTION CENTER)----------------------------------------------------------------------------------------------------------------


from tkinter import ttk

correctional_centres = [
    "Amber Laurel Correctional Centre",
    "Bathurst Correctional Complex",
    "Broken Hill Correctional Centre",
    "Cessnock Correctional Centre",
    "Clarence Correctional Centre",
    "Compulsory Drug Treatment Correctional Centre",
    "Cooma Correctional Centre",
    "Dawn de Loas Correctional Centre",
    "Dillwynia Correctional Centre",
    "Emu Plains Correctional Centre",
    "Francis Greenway Correctional Complex",
    "Geoffrey Pearce Correctional Centre",
    "Glen Innes Correctional Centre",
    "Goulburn Correctional Centre",
    "High Risk Management Correctional Centre",
    "Hunter Correctional Centre",
    "John Morony Correctional Centre",
    "Junee Correctional Centre",
    "Kariong Correctional Centre",
    "Kirkconnell Correctional Centre",
    "Lithgow Correctional Centre",
    "Long Bay Correctional Complex",
    "Long Bay Hospital",
    "Macquarie Correctional Centre",
    "Mannus Correctional Complex",
    "Mary Wade Correctional Centre",
    "Metropolitan Remand & Reception Centre",
    "Metropolitan Special Programs Centre",
    "Mid North Coast Correctional Centre",
    "Oberon Correctional Centre",
    "Parklea Correctional Centre",
    "Shortland",
    "Silverwater Correctional Complex",
    "Silverwater Women's Correctional Centre",
    "South Coast Correctional Centre",
    "St Heliers Correctional Centre",
    "Tamworth Correctional Centre",
    "Wellington Correctional Centre"
]

# Label
DC_label = Label(calculator,
                    text="""Please enter the name of the NSW correctional centre where
you are currently serving your sentence*""",
                    font=("Canva Sans", 12),
                    fg="#073472",
                    justify="left",
                    bg="#D9D9D9")
DC_label.pack(pady=5, anchor="w", padx=20)

def toggle_list():
    if list_frame.winfo_viewable():
        list_frame.grid_remove()
        arrow_btn.config(text="▶ Show Correctional Centres")
    else:
        list_frame.grid()
        arrow_btn.config(text="▼ Hide Correctional Centres")


# Toggle List
arrow_btn = Button(calculator,
                      text="▶ Show Correctional Centres",
                      command=toggle_list,
                      anchor="w")
arrow_btn.pack(pady=5, anchor="w", padx=20)

# This middle area expands when the window expands
middle_area = Frame(calculator, bg="#D9D9D9")
middle_area.pack(side="top", fill="both", expand=True, padx=20, pady=(0, 10))

# grid layout inside middle_area
middle_area.grid_rowconfigure(0, weight=0)  # selected label (fixed)
middle_area.grid_rowconfigure(1, weight=1)  # list_frame (expands)
middle_area.grid_columnconfigure(0, weight=1)

# Confirmation Label (fixed height, doesn't stretch)
selected_label = Label(
    middle_area,
    text="",
    font=("Arial", 12, "bold"),
    fg="#0A3D62",
    bg="#D9D9D9"
)
selected_label.grid(row=0, column=0, sticky="w", pady=(8, 6))

# Frame that expands (listbox lives here)
list_frame = Frame(middle_area, bg="#D9D9D9")
list_frame.grid(row=1, column=0, sticky="nsew")

list_frame.grid_rowconfigure(0, weight=1)
list_frame.grid_columnconfigure(0, weight=1)

# Scrollbar
scrollbar = Scrollbar(list_frame)
scrollbar.grid(row=0, column=1, sticky="ns")

# Listbox
listbox = Listbox(
    list_frame,
    yscrollcommand=scrollbar.set,
    relief="solid",
    borderwidth=1
)
listbox.grid(row=0, column=0, sticky="nsew", padx=(10, 10))

scrollbar.config(command=listbox.yview)

# Fill listbox
for centre in correctional_centres:
    listbox.insert("end", centre)

# Click selection -> update label
def on_select(event):
    selected_index = listbox.curselection()
    if selected_index:
        selected_centre = listbox.get(selected_index[0])
        selected_label.config(text=f"You selected: {selected_centre}")

listbox.bind("<<ListboxSelect>>", on_select)

# Start hidden
list_frame.grid_remove()


# --- BOTTOM BAR (reserves space so middle_area can't grow behind it) ---
bottom_bar = Frame(calculator, bg="#D9D9D9")
bottom_bar.pack(side="bottom", fill="x", padx=20, pady=10)

#(CLEAR BUTTON)----------------------------------------------------------------------------------------------------------------------------

def clear_all():
    # Reset MIN entry
    min_var.set("")
    MIN_entry_box.delete(0, END)
    MIN_entry_box.insert(0, min_placeholder)
    MIN_entry_box.config(fg="grey")

    # Reset DOB entry
    dob_var.set("")
    DOB_entry_box.delete(0, END)
    DOB_entry_box.insert(0, placeholder_dob)
    DOB_entry_box.config(fg="grey")

    # Reset Full Name entry
    FN_var.set("")
    FN_entry_box.delete(0, END)
    FN_entry_box.insert(0, placeholder_FN)
    FN_entry_box.config(fg="grey")

    # Reset Listbox
    listbox.selection_clear(0, "end")
    selected_label.config(text="")

    # Collapse listbox frame
    list_frame.grid_remove()
    arrow_btn.config(text="▶ Show Correctional Centres")


clear_button = Button(calculator,
                         text="Clear All",
                         font=("Arial", 12, "bold"),
                         fg="white",
                         bg="#d9534f",
                         activebackground="#ffffff",
                         command=clear_all)
clear_button.pack(in_=bottom_bar, side="right", padx=(1, 0))

#(SUBMIT BUTTON)---------------------------------------------------------------------------------------------------------------------------
import sys
import os
import json
from subprocess import Popen
import shared_data

def load_user_data_json(filename="user_data.json"):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(current_dir, filename)

    if not os.path.exists(json_path):
        return None

    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)

def get_selected_centre():
    selected_index = listbox.curselection()
    return listbox.get(selected_index[0]) if selected_index else ""

def save_identity_to_shared_data():
    # Ensure identity dict exists
    shared_data.user_data.setdefault("identity", {})

    shared_data.user_data["identity"]["min_number"] = clean_entry(MIN_entry_box, min_placeholder)
    shared_data.user_data["identity"]["dob"] = clean_entry(DOB_entry_box, placeholder_dob)
    shared_data.user_data["identity"]["full_name"] = clean_entry(FN_entry_box, placeholder_FN)
    shared_data.user_data["identity"]["correctional_centre"] = get_selected_centre()

def save_identity_to_json(filename="user_data.json"):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(current_dir, filename)

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(shared_data.user_data, f, indent=2)

    print("Saved JSON to:", json_path)

def submit_and_proceed():
    existing = load_user_data_json()
    if existing:
        shared_data.user_data = existing

    save_identity_to_shared_data()
    save_identity_to_json()

    current_dir = os.path.dirname(os.path.abspath(__file__))
    script_path = os.path.join(current_dir, "SNPP_OFFENSES.py")

    calculator.destroy()
    Popen([sys.executable, script_path])


# Update your button to call the wrapper function
submit_button = Button(calculator,
                       text="Submit",
                       font=("Arial", 12, "bold"),
                       fg="white",
                       bg="#4CAF50",
                       activebackground="#388E3C",
                       command=submit_and_proceed)
submit_button.pack(in_=bottom_bar, side="right")


#(HELP BUTTON)-----------------------------------------------------------------------------------------------------------------------------
# Toggle Help Message
help_visible = False  # Global state

def toggle_help():
    global help_visible
    if help_visible:
        help_box.pack_forget()
        help_visible = False
        help_button.config(text="Help ❓")
    else:
        help_box.pack(pady=10, padx=20, anchor="w")
        help_visible = True
        help_button.config(text="Hide Help ❌")

# Help message box (initially hidden)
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

# Help Button
help_button = Button(calculator,
                     text="Help ❓",
                     font=("Arial", 11, "bold"),
                     command=toggle_help,
                     fg="white",
                     bg="#007BFF",
                     activebackground="#0056b3")
help_button.pack(in_=bottom_bar, side="left", padx=(0, 1))


calculator.mainloop()