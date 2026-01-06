
from tkinter import *
from PIL import Image, ImageTk
from tkinter import ttk
import subprocess

import json, os
import shared_data

calculator = Tk()

current_dir = os.path.dirname(os.path.abspath(__file__))

added_snpp_offenses = []
added_nonsnpp_offenses = []

def load_user_data_json(filename="user_data.json"):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(current_dir, filename)
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_user_data_json(data, filename="user_data.json"):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(current_dir, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    
def save_inputs_for_calculation():
    data = load_user_data_json()
    data.setdefault("inputs", {})
    data["inputs"]["snpp_offenses"] = added_snpp_offenses
    data["inputs"]["nonsnpp_offenses"] = added_nonsnpp_offenses
    save_user_data_json(data)

    snpp_status_label.config(text="Saved to user_data.json ✅", fg="#073472")
    snpp_tab.after(3000, lambda: snpp_status_label.config(text=""))



# --- window setup ---------------------------------------------------------------------------------------------------------------------------------------------
calculator.title("PAROLE/PRISON SENTENCE TOOL")
calculator.geometry("600x730")
calculator.configure(bg="#D9D9D9")
calculator.resizable(True, True)  # allow resizing

current_dir = os.path.dirname(os.path.abspath(__file__))

# --- HEADER CONTAINER (holds logo + title + purple line) ----------------------------------------------------------------------------------------------------
header_container = Frame(calculator, bg="#D9D9D9")
header_container.pack(side=TOP, fill=X)

# Row 1: logo + (optional) title text-------------------------------------------------------------------------------------------------------------
top_row = Frame(header_container, bg="#D9D9D9")
top_row.pack(side=TOP, fill=X, padx=12, pady=(10, 6))

# LOGO ONLY (top-left)----------------------------------------------------------------------------------------------------------------------------------
logo_path = os.path.join(current_dir, "logo.png")  # <- make a logo-only PNG
logo_img = Image.open(logo_path)

# optional: scale logo to a nice size (keep aspect)--------------------------------------------------------------------------------------------------------
logo_img = logo_img.resize((130, 130))  # adjust to taste
logo_photo = ImageTk.PhotoImage(logo_img)

logo_label = Label(top_row, image=logo_photo, bg="#D9D9D9", bd=0)
logo_label.image = logo_photo
logo_label.pack(side=LEFT, anchor="nw")

# OPTIONAL: Title text to the right of the logo 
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

# (CREATION OF TAB) ------------------------------------------------------------------------------------------------------------------------------

notebook = ttk.Notebook(calculator)
notebook.pack(expand=1, fill="both", padx=10, pady=(10,0))

# Create style
style = ttk.Style()
style.theme_use('default')

# Configure notebook tab style
style.configure('TNotebook.Tab',
                font=('Canva Sans', 8),
                foreground='#073472',
                padding=[10, 5])

# Optional: white background when selected
style.map("TNotebook.Tab",
          background=[("selected", "#FFFFFF")],
          foreground=[("selected", "#073472")])

# --- Create S.N.P.P eligible offense tab -----------------------------------------------------------------------------------------------------
# --- SNPP Tab Setup ---
snpp_tab = Frame(notebook, bg="white")
snpp_overlay = Frame(snpp_tab, bg="white")
snpp_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
notebook.add(snpp_tab, text="S.N.P.P Eligible Offense")
snpp_npp_set = BooleanVar(value=None)
snpp_bottom_bar = Frame(snpp_tab, bg="white")
snpp_bottom_bar.pack(side="bottom", fill="x", padx=20, pady=15)

# --- Offense List ---
SNPP_offense_data = {
    "1A": {"description": "Murder—victim was public official or due to occupation", "min_years": 25},
    "1B": {"description": "Murder—victim was a child under 18", "min_years": 25},
    "1": {"description": "Murder—in other cases", "min_years": 20},
    "2": {"description": "Conspiracy to murder (s 26 Crimes Act 1900)", "min_years": 10},
    "3": {"description": "Attempt to murder (ss 27–30 Crimes Act 1900)", "min_years": 10},
    "4": {"description": "Wounding with intent (s 33 Crimes Act 1900)", "min_years": 7},
    "4AA": {"description": "Discharging firearm with intent to cause GBH (s 33A(1))", "min_years": 9},
    "4AB": {"description": "Discharging firearm with intent to resist arrest (s 33A(2))", "min_years": 9},
    "4A": {"description": "Reckless GBH in company (s 35(1))", "min_years": 5},
    "4B": {"description": "Reckless GBH (s 35(2))", "min_years": 4},
    "4C": {"description": "Reckless wounding in company (s 35(3))", "min_years": 4},
    "4D": {"description": "Reckless wounding (s 35(4))", "min_years": 3},
    "5": {"description": "Assault police officer causing bodily harm (s 60(2))", "min_years": 3},
    "6": {"description": "Wounding/GBH police officer (s 60(3))", "min_years": 5},
    "7": {"description": "Sexual assault (s 61I)", "min_years": 7},
    "8": {"description": "Aggravated sexual assault (s 61J)", "min_years": 10},
    "9": {"description": "Aggravated sexual assault in company (s 61JA)", "min_years": 15},
    "9A": {"description": "Aggravated sexual touching (s 61KD(1))", "min_years": 5},
    "9B": {"description": "Sexual touching—child under 10 (s 66DA)", "min_years": 8},
    "10": {"description": "Sexual intercourse—child under 10 (s 66A)", "min_years": 15},
    "10A": {"description": "Attempted sexual intercourse with child under 10 (s 66B)", "min_years": 10},
    "10B": {"description": "Sexual intercourse with child 10–14 (s 66C(1))", "min_years": 7},
    "10C": {"description": "Aggravated intercourse with child 10–14 (s 66C(2))", "min_years": 9},
    "10D": {"description": "Aggravated intercourse with child 14–16 (s 66C(4))", "min_years": 5},
    "10E": {"description": "Procure child under 14 for sex (s 66EB(2))", "min_years": 6},
    "10F": {"description": "Procure child 14–16 for sex (s 66EB(2))", "min_years": 5},
    "10G": {"description": "Meet child under 14 after grooming (s 66EB(2A))", "min_years": 6},
    "10H": {"description": "Meet child 14–16 after grooming (s 66EB(2A))", "min_years": 5},
    "10I": {"description": "Groom child under 14 (s 66EB(3))", "min_years": 5},
    "10J": {"description": "Groom child 14–16 (s 66EB(3))", "min_years": 4},
    "10K": {"description": "Induce child under 14 into prostitution (s 91D(1))", "min_years": 6},
    "10L": {"description": "Benefit from child prostitution under 14 (s 91E(1))", "min_years": 6},
    "10M": {"description": "Use child under 14 for abuse material (s 91G(1))", "min_years": 6},
    "10N": {"description": "Firearm at house w/ reckless disregard (s 93GA(1))", "min_years": 5},
    "10O": {"description": "Firearm during public disorder at house (s 93GA(1A))", "min_years": 6},
    "10P": {"description": "Firearm during organised crime at house (s 93GA(1B))", "min_years": 6},
    "11": {"description": "Robbery with arms and wounding (s 98)", "min_years": 7},
    "12": {"description": "Break and commit indictable offence with aggravation (s 112(2))", "min_years": 5},
    "13": {"description": "Break and commit indictable offence with special aggravation (s 112(3))", "min_years": 7},
    "14": {"description": "Take motor vehicle/vessel with assault or occupant (s 154C(1))", "min_years": 3},
    "15": {"description": "Same as above with aggravation (s 154C(2))", "min_years": 5},
    "15A": {"description": "Organised car/boat rebirthing (s 154G)", "min_years": 4},
    "15B": {"description": "Bushfires (s 203E)", "min_years": 9},
    "15C": {"description": "Cultivate/supply large commercial quantity plants (s 23(2) Drug Act)", "min_years": 10},
    "16": {"description": "Manufacture/produce prohibited drug (commercial qty, not cannabis, not large) (s 24(2))", "min_years": 10},
    "17": {"description": "Manufacture/produce prohibited drug (large commercial qty) (s 24(2))", "min_years": 15},
    "18": {"description": "Supply prohibited drug (commercial qty, not cannabis, not large) (s 25(2))", "min_years": 10},
    "19": {"description": "Supply prohibited drug (large commercial qty, not cannabis) (s 25(2))", "min_years": 15},
    "20": {"description": "Unauthorised possession/use of firearms (s 7 Firearms Act)", "min_years": 4},
    "21": {"description": "Unauthorised sale of prohibited firearm/pistol (s 51(1A)/(2A))", "min_years": 10},
    "22": {"description": "Unauthorised sale of firearms on ongoing basis (s 51B)", "min_years": 10},
    "23": {"description": "Unauthorised possession of 3+ firearms incl prohibited/pistol (s 51D(2))", "min_years": 10},
    "24": {"description": "Unauthorised possession/use of prohibited weapon (on indictment) (s 7 Weapons Act)", "min_years": 5},
}


#(BLUE HOVER FEATURE)---------------------------------------------------------------------------------------------------------------------------------

snpp_input_frame = Frame(snpp_tab, bg="white")
snpp_input_frame.pack(fill="x", padx=20, pady=(20, 5))  
snpp_input_frame.grid_columnconfigure(0, weight=1)      


Label(
    snpp_input_frame,
    text="Start typing the name of your offence*",
    font=("Arial", 10),
    bg="white",
    fg="#073472"
).grid(row=0, column=0, sticky="w", pady=(0, 5))

snpp_offense_var = StringVar()
snpp_selected_code = StringVar(value="")   
snpp_offense_entry = Entry(snpp_input_frame, font=("Arial", 11), textvariable=snpp_offense_var)
snpp_offense_entry.grid(row=1, column=0, sticky="ew")

snpp_suggestion_box = Listbox(
    snpp_input_frame,
    height=6,
    font=("Arial", 10),
    bg="white",
    fg="black",
    selectbackground="#073472",
    selectforeground="white",
    activestyle="none",
    exportselection=False
)
snpp_suggestion_box.grid(row=2, column=0, sticky="ew", pady=(2, 0))
snpp_suggestion_box.grid_remove()


def snpp_listbox_hover(event):
    index = snpp_suggestion_box.nearest(event.y)
    snpp_suggestion_box.activate(index)


snpp_suggestion_box.bind("<Motion>", snpp_listbox_hover)


def update_snpp_suggestions(*args):
    typed = snpp_offense_var.get().lower()
    snpp_suggestion_box.delete(0, END)

    if typed == "":
        snpp_suggestion_box.grid_remove()
        return

    matches = [
        f"{k}: {v['description']}"
        for k, v in SNPP_offense_data.items()
        if typed in v["description"].lower()
    ]

    if matches:
        for match in matches[:30]:  
            snpp_suggestion_box.insert(END, match)
        snpp_suggestion_box.grid()  # show (pushes content below down, no overlap)
    else:
        snpp_suggestion_box.grid_remove()
snpp_offense_var.trace_add("write", update_snpp_suggestions)




#(SEARCHING FEATURE)----------------------------------------------------------------------------------------------------------------------------

def validate_two_digit_number(new_value):
    return new_value.isdigit() and len(new_value) <= 2 or new_value == ""

vcmd = snpp_tab.register(validate_two_digit_number)

Label(snpp_tab, text="What is the total sentence imposed by the court for this offence?", font=("Arial", 10), bg="white", fg="#073472").place(x=20, y=160)
snpp_sentence_years = Entry(
    snpp_tab,
    font=("Arial", 11),
    width=10,
    validate="key",
    validatecommand=(vcmd, "%P")
)
snpp_sentence_years.place(x=20, y=190)

snpp_sentence_months = Entry(
    snpp_tab,
    font=("Arial", 11),
    width=10,
    validate="key",
    validatecommand=(vcmd, "%P")
)
snpp_sentence_months.place(x=160, y=190)

snpp_sentence_days = Entry(
    snpp_tab,
    font=("Arial", 11),
    width=10,
    validate="key",
    validatecommand=(vcmd, "%P")
)

Label(snpp_tab, text="Years", font=("Arial", 9), bg="#E0E0E0", width=10).place(x=20, y=220)
Label(snpp_tab, text="Months", font=("Arial", 9), bg="#E0E0E0", width=10).place(x=160, y=220)
Label(snpp_tab, text="Days", font=("Arial", 9), bg="#E0E0E0", width=10).place(x=300, y=220)

snpp_sentence_days.place(x=300, y=190)


# --- Parole Period Section -----------------------------------------------------------------------------------------------------------------------

def validate_two_digit_number(new_value):
    return new_value.isdigit() and len(new_value) <= 2 or new_value == ""

vcmd = snpp_tab.register(validate_two_digit_number)

Label(snpp_tab, text="Did the court set a non-parole period?", font=("Arial", 10), bg="white", fg="#073472").place(x=20, y=250)

snpp_parole_years = Entry(
    snpp_tab,
    font=("Arial", 11),
    width=10,
    validate="key",
    validatecommand=(vcmd, "%P")
)

snpp_parole_months = Entry(
    snpp_tab,
    font=("Arial", 11),
    width=10,
    validate="key",
    validatecommand=(vcmd, "%P")
)

snpp_parole_days = Entry(
    snpp_tab,
    font=("Arial", 11),
    width=10,
    validate="key",
    validatecommand=(vcmd, "%P")
)

snpp_parole_years_label = Label(snpp_tab, text="Years", font=("Arial", 9), bg="#E0E0E0", width=10)
snpp_parole_months_label = Label(snpp_tab, text="Months", font=("Arial", 9), bg="#E0E0E0", width=10)
snpp_parole_days_label = Label(snpp_tab, text="Days", font=("Arial", 9), bg="#E0E0E0", width=10)

def snpp_show_parole_fields():
    snpp_checkbox_scroll_frame.place_forget()
    snpp_parole_years.place(x=20, y=320)
    snpp_parole_months.place(x=160, y=320)
    snpp_parole_days.place(x=300, y=320)
    snpp_parole_years_label.place(x=20, y=350)
    snpp_parole_months_label.place(x=160, y=350)
    snpp_parole_days_label.place(x=300, y=350)


# --- Checkbox Scroll Frame -------------------------------------------------------------------------------------------------------------------------
def snpp_no_parole_set():
    snpp_npp_set.set(False)

    # Hide parole fields (just in case)
    snpp_parole_years.place_forget()
    snpp_parole_months.place_forget()
    snpp_parole_days.place_forget()
    snpp_parole_years_label.place_forget()
    snpp_parole_months_label.place_forget()
    snpp_parole_days_label.place_forget()

    snpp_status_label.config(
        text="Court did not set a non-parole period",
        fg="#555555"
    )
    snpp_tab.after(3000, lambda: snpp_status_label.config(text=""))

Button(snpp_tab, text="Yes", command=lambda: (snpp_npp_set.set(True), snpp_show_parole_fields()))
Button(snpp_tab, text="No", command=snpp_no_parole_set)


snpp_checkbox_scroll_frame = Frame(snpp_tab, bg="white")
snpp_canvas = Canvas(snpp_checkbox_scroll_frame, bg="white", highlightthickness=0)
snpp_scrollbar = Scrollbar(snpp_checkbox_scroll_frame, orient="vertical", command=snpp_canvas.yview)
snpp_inner_frame = Frame(snpp_canvas, bg="white")

snpp_canvas.configure(yscrollcommand=snpp_scrollbar.set)
snpp_canvas.create_window((0, 0), window=snpp_inner_frame, anchor="nw")
snpp_canvas.pack(side="left", fill="both", expand=True)
snpp_scrollbar.pack(side="right", fill="y")



def snpp_on_configure(event):
    snpp_canvas.configure(scrollregion=snpp_canvas.bbox("all"))

snpp_inner_frame.bind("<Configure>", snpp_on_configure)

# --- Status + Buttons --------------------------------------------------------------------------------------------------------------------------------------------------------
snpp_status_label = Label(snpp_tab, text="", font=("Arial", 10), fg="green", bg="white")
snpp_status_label.place(relx=0.75, rely=0.891)
snpp_npp_set = BooleanVar(value=None)

def snpp_clear_fields():
    snpp_offense_var.set("")
    snpp_selected_code.set("")      # ✅ reset code
    snpp_npp_set.set(None)          # ✅ reset yes/no state

    for entry in [snpp_sentence_years, snpp_sentence_months, snpp_sentence_days,
                  snpp_parole_years, snpp_parole_months, snpp_parole_days]:
        entry.delete(0, END)

    snpp_checkbox_scroll_frame.place_forget()
    snpp_parole_years.place_forget()
    snpp_parole_months.place_forget()
    snpp_parole_days.place_forget()
    snpp_parole_years_label.place_forget()
    snpp_parole_months_label.place_forget()
    snpp_parole_days_label.place_forget()



def snpp_fill_from_suggestion(event=None):
    # If user clicked, select the item under the mouse
    if event is not None:
        index = snpp_suggestion_box.nearest(event.y)
        if index >= 0:
            snpp_suggestion_box.selection_clear(0, END)
            snpp_suggestion_box.selection_set(index)

    selected = snpp_suggestion_box.curselection()
    if not selected:
        return

    value = snpp_suggestion_box.get(selected[0])
    offense_code, offense_description = value.split(":", 1)

    # ✅ store code + show description in the entry
    snpp_selected_code.set(offense_code.strip())
    snpp_offense_var.set(offense_description.strip())

    # ✅ hide suggestions (do NOT clear anything)
    snpp_suggestion_box.grid_remove()

    # optional: put cursor back in the entry
    snpp_offense_entry.focus_set()
    snpp_offense_entry.icursor(END)


snpp_suggestion_box.bind("<ButtonRelease-1>", snpp_fill_from_suggestion)  # click
snpp_suggestion_box.bind("<Return>", snpp_fill_from_suggestion)   

import json
from datetime import datetime

def build_payload():
    return {
        "generated_at": datetime.now().isoformat(),
        "snpp_offenses": added_snpp_offenses,
        # later you can also add:
        # "nonsnpp_offenses": added_nonsnpp_offenses,
        # "user_details": {...},
    }



Button(
    snpp_tab,
    text="Yes",
    width=10,
    bg="#E0E0E0",
    command=lambda: (
        snpp_npp_set.set(True),
        snpp_show_parole_fields()
    )
).place(x=20, y=280)

Button(
    snpp_tab,
    text="No",
    width=10,
    bg="#E0E0E0",
    command=snpp_no_parole_set
).place(x=130, y=280)





# --- Create Non-S.N.P.P eligible offense tab ----------------------------------------------------------------------------------------------

# --- NON-SNPP Tab Setup ---

nonsnpp_tab = Frame(notebook, bg="white")
nonsnpp_overlay = Frame(nonsnpp_tab, bg="white")
nonsnpp_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
notebook.add(nonsnpp_tab, text="NON-S.N.P.P Eligible Offense")
nonsnpp_npp_set = BooleanVar(value=None)

nonsnpp_bottom_bar = Frame(nonsnpp_tab, bg="white")
nonsnpp_bottom_bar.pack(side="bottom", fill="x", padx=20, pady=15)



# Checkbox texts for Non-SNPP tab


Label(nonsnpp_tab, text="Start typing the name of your offence*", font=("Arial", 10), bg="white", fg="#073472").place(x=20, y=20)
nonsnpp_offense_var = StringVar()
nonsnpp_offense_entry = Entry(nonsnpp_tab, font=("Arial", 11), width=50, textvariable=nonsnpp_offense_var)
nonsnpp_offense_entry.place(x=20, y=45)



# Scrollable checkbox frame setup for Non-SNPP
def validate_two_digit_number(new_value):
    return new_value.isdigit() and len(new_value) <= 2 or new_value == ""

vcmd = nonsnpp_tab.register(validate_two_digit_number)

Label(nonsnpp_tab, text="What is the total sentence imposed by the court for this offence?", font=("Arial", 10), bg="white", fg="#073472").place(x=20, y=80)
nonsnpp_sentence_years = Entry(
    nonsnpp_tab,
    font=("Arial", 11),
    width=10,
    validate="key",
    validatecommand=(vcmd, "%P")
)
nonsnpp_sentence_years.place(x=20, y=110)

nonsnpp_sentence_months = Entry(
    nonsnpp_tab,
    font=("Arial", 11),
    width=10,
    validate="key",
    validatecommand=(vcmd, "%P")
)
nonsnpp_sentence_months.place(x=160, y=110)

nonsnpp_sentence_days = Entry(
    nonsnpp_tab,
    font=("Arial", 11),
    width=10,
    validate="key",
    validatecommand=(vcmd, "%P")
)
nonsnpp_sentence_days.place(x=300, y=110)

Label(nonsnpp_tab, text="Years", font=("Arial", 9), bg="#E0E0E0", width=10).place(x=20, y=140)
Label(nonsnpp_tab, text="Months", font=("Arial", 9), bg="#E0E0E0", width=10).place(x=160, y=140)
Label(nonsnpp_tab, text="Days", font=("Arial", 9), bg="#E0E0E0", width=10).place(x=300, y=140)



# --- Parole Period Section ---

def validate_two_digit_number(new_value):
    return new_value.isdigit() and len(new_value) <= 2 or new_value == ""

vcmd = nonsnpp_tab.register(validate_two_digit_number)

Label(nonsnpp_tab, text="Did the court set a non-parole period?", font=("Arial", 10), bg="white", fg="#073472").place(x=20, y=180)

nonsnpp_parole_years = Entry(
    nonsnpp_tab,
    font=("Arial", 11),
    width=10,
    validate="key",
    validatecommand=(vcmd, "%P")
)

nonsnpp_parole_months = Entry(
    nonsnpp_tab,
    font=("Arial", 11),
    width=10,
    validate="key",
    validatecommand=(vcmd, "%P")
)

nonsnpp_parole_days = Entry(
    nonsnpp_tab,
    font=("Arial", 11),
    width=10,
    validate="key",
    validatecommand=(vcmd, "%P")
)

nonsnpp_parole_years_label = Label(nonsnpp_tab, text="Years", font=("Arial", 9), bg="#E0E0E0", width=10)
nonsnpp_parole_months_label = Label(nonsnpp_tab, text="Months", font=("Arial", 9), bg="#E0E0E0", width=10)
nonsnpp_parole_days_label = Label(nonsnpp_tab, text="Days", font=("Arial", 9), bg="#E0E0E0", width=10)

def nonsnpp_show_parole_fields():
    nonsnpp_checkbox_scroll_frame.place_forget()
    nonsnpp_parole_years.place(x=20, y=250)
    nonsnpp_parole_months.place(x=160, y=250)
    nonsnpp_parole_days.place(x=300, y=250)
    nonsnpp_parole_years_label.place(x=20, y=280)
    nonsnpp_parole_months_label.place(x=160, y=280)
    nonsnpp_parole_days_label.place(x=300, y=280)

def nonsnpp_show_checkbox_options():
    nonsnpp_parole_years.place_forget()
    nonsnpp_parole_months.place_forget()
    nonsnpp_parole_days.place_forget()
    nonsnpp_parole_years_label.place_forget()
    nonsnpp_parole_months_label.place_forget()
    nonsnpp_parole_days_label.place_forget()

Button(nonsnpp_tab, text="Yes", width=10, bg="#E0E0E0", command=nonsnpp_show_parole_fields).place(x=20, y=210)
Button(nonsnpp_tab, text="No", width=10, bg="#E0E0E0", command=nonsnpp_show_checkbox_options).place(x=130, y=210)



nonsnpp_checkbox_scroll_frame = Frame(nonsnpp_tab, bg="white")

nonsnpp_canvas = Canvas(nonsnpp_checkbox_scroll_frame, bg="white", highlightthickness=0)
nonsnpp_scrollbar = Scrollbar(nonsnpp_checkbox_scroll_frame, orient="vertical", command=nonsnpp_canvas.yview)
nonsnpp_inner_frame = Frame(nonsnpp_canvas, bg="white")

nonsnpp_canvas.configure(yscrollcommand=nonsnpp_scrollbar.set)
nonsnpp_canvas.create_window((0, 0), window=nonsnpp_inner_frame, anchor="nw")

# Use .place instead of .pack to control layout
nonsnpp_canvas.place(x=0, y=0, relwidth=0.95, relheight=1)
nonsnpp_scrollbar.place(relx=0.95, rely=0, relwidth=0.05, relheight=1)



def nonsnpp_on_configure(event):
    nonsnpp_canvas.configure(scrollregion=nonsnpp_canvas.bbox("all"))

nonsnpp_inner_frame.bind("<Configure>", nonsnpp_on_configure)

# --- Status + Buttons ---
nonsnpp_status_label = Label(nonsnpp_tab, text="", font=("Arial", 10), fg="green", bg="white")
nonsnpp_status_label.place(relx=0.75, rely=0.891)

# --- Status + Buttons ---
nonsnpp_status_label = Label(nonsnpp_tab, text="", font=("Arial", 10), fg="green", bg="white")
nonsnpp_status_label.place(relx=0.75, rely=0.891)

# ✅ WARNING LABEL (hidden by default)
nonsnpp_no_npp_warning = Label(
    nonsnpp_tab,
    text="⚠️ No non-parole period entered.\nThe calculator will assume a worst-case scenario (maximum time) in the results.",
    font=("Arial", 9, "bold"),
    fg="red",
    bg="white",
    justify="left",
    wraplength=420
)
# don't place it yet (keeps it hidden)

def nonsnpp_clear_fields():
    nonsnpp_npp_set.set(False)
    nonsnpp_offense_var.set("")
    for entry in [nonsnpp_sentence_years, nonsnpp_sentence_months, nonsnpp_sentence_days,
                  nonsnpp_parole_years, nonsnpp_parole_months, nonsnpp_parole_days]:
        entry.delete(0, END)

    nonsnpp_no_npp_warning.place_forget()  # ✅ hide warning

    nonsnpp_checkbox_scroll_frame.place_forget()
    nonsnpp_parole_years.place_forget()
    nonsnpp_parole_months.place_forget()
    nonsnpp_parole_days.place_forget()
    nonsnpp_parole_years_label.place_forget()
    nonsnpp_parole_months_label.place_forget()
    nonsnpp_parole_days_label.place_forget()

def nonsnpp_show_parole_fields():
    nonsnpp_no_npp_warning.place_forget()  # ✅ hide warning
    nonsnpp_checkbox_scroll_frame.place_forget()
    nonsnpp_parole_years.place(x=20, y=250)
    nonsnpp_parole_months.place(x=160, y=250)
    nonsnpp_parole_days.place(x=300, y=250)
    nonsnpp_parole_years_label.place(x=20, y=280)
    nonsnpp_parole_months_label.place(x=160, y=280)
    nonsnpp_parole_days_label.place(x=300, y=280)

def snpp_add_offense():
    offense = snpp_offense_var.get().strip()
    code = snpp_selected_code.get().strip()

    sentence = {
        "years": snpp_sentence_years.get().strip(),
        "months": snpp_sentence_months.get().strip(),
        "days": snpp_sentence_days.get().strip()
    }

    # If court set a non-parole period, use user input
    if snpp_npp_set.get() is True:
        parole = {
            "years": snpp_parole_years.get().strip(),
            "months": snpp_parole_months.get().strip(),
            "days": snpp_parole_days.get().strip()
        }
    else:
        # ✅ If court did NOT set NPP, default to SNPP minimum years
        snpp_years = SNPP_offense_data.get(code, {}).get("min_years")

        # If for some reason code isn't set, fall back to None
        parole = None
        if snpp_years is not None:
            parole = {"years": str(snpp_years), "months": "0", "days": "0"}

    added_snpp_offenses.append({
        "offense_code": code,
        "offense": offense,
        "sentence": sentence,
        "parole": parole,  # ✅ now SNPP default is actually stored as parole
        "parole_source": "court" if snpp_npp_set.get() is True else "snpp_default"
    })

    save_inputs_for_calculation()

    snpp_status_label.config(text="Offense Added ✅", fg="#073472")
    snpp_tab.after(3000, lambda: snpp_status_label.config(text=""))
    snpp_clear_fields()


Button(
    snpp_bottom_bar,
    text="Add Offense",
    bg="#D0FFD0",
    width=20,
    command=snpp_add_offense
).pack(side="left")

added_nonsnpp_offenses = []

def nonsnpp_add_offense():
    offense = nonsnpp_offense_var.get().strip()

    sentence = {
        "years": nonsnpp_sentence_years.get().strip(),
        "months": nonsnpp_sentence_months.get().strip(),
        "days": nonsnpp_sentence_days.get().strip()
    }

    parole = {
        "years": nonsnpp_parole_years.get().strip(),
        "months": nonsnpp_parole_months.get().strip(),
        "days": nonsnpp_parole_days.get().strip()
    }

    payload = {
        "offense": offense,
        "sentence": sentence,
        "parole": parole if nonsnpp_npp_set.get() else None
    }

    added_nonsnpp_offenses.append(payload)

    save_inputs_for_calculation()

    nonsnpp_status_label.config(text="Offense Added ✅", fg="#073472")
    nonsnpp_tab.after(3000, lambda: nonsnpp_status_label.config(text=""))

    nonsnpp_clear_fields()


# --- NON-SNPP Buttons (correct) -------------------------------------------------------------------------------------------------------------------
Button(
    nonsnpp_bottom_bar,
    text="Add Offense",
    bg="#D0FFD0",
    width=20,
    command=nonsnpp_add_offense).pack(side="left")



#NON-SNPP (YES/NO Buttons)-------------------------------------------------------------------------------------------------------------------------
Button(
    nonsnpp_tab,
    text="Yes",
    width=10,
    bg="#E0E0E0",
    command=lambda: (nonsnpp_npp_set.set(True), nonsnpp_show_parole_fields())
).place(x=20, y=210)

Button(
    nonsnpp_tab,
    text="No",
    width=10,
    bg="#E0E0E0",
    command=lambda: (nonsnpp_npp_set.set(False), nonsnpp_show_checkbox_options())
).place(x=130, y=210)

#(VIEW ALL SNPP OFFENSES BUTTON)------------------------------------------------------------------------------------------------------------------
# --- Frame to hold the SNPP Table ---
snpp_table_frame = Frame(calculator, bg="white")

snpp_table = ttk.Treeview(snpp_table_frame, columns=("Code", "Description", "Min Years"), show="headings", height=20)
snpp_table.heading("Code", text="Offense Code")
snpp_table.heading("Description", text="Description")
snpp_table.heading("Min Years", text="Minimum Years")

snpp_table.column("Code", width=100)
snpp_table.column("Description", width=400)
snpp_table.column("Min Years", width=100)

# Scrollbar
snpp_scrollbar = Scrollbar(snpp_table_frame, orient="vertical", command=snpp_table.yview)
snpp_table.configure(yscrollcommand=snpp_scrollbar.set)

snpp_table.pack(side="left", fill="both", expand=True)
snpp_scrollbar.pack(side="right", fill="y")

# Fill table
for code, data in SNPP_offense_data.items():
    snpp_table.insert("", "end", values=(code, data["description"], data["min_years"]))

# --- Toggle Logic ---
def clear_snpp_inputs():
    snpp_offense_var.set("")
    for entry in [snpp_sentence_years, snpp_sentence_months, snpp_sentence_days,
                  snpp_parole_years, snpp_parole_months, snpp_parole_days]:
        entry.delete(0, END)
  
    
    snpp_checkbox_scroll_frame.place_forget()
    snpp_parole_years.place_forget()
    snpp_parole_months.place_forget()
    snpp_parole_days.place_forget()
    snpp_parole_years_label.place_forget()
    snpp_parole_months_label.place_forget()
    snpp_parole_days_label.place_forget()

table_visible = False

def toggle_snpp_table():
    global table_visible
    if table_visible:
        snpp_table_frame.place_forget()
        notebook.place(x=10, y=140, width=465, height=520)
        view_snpp_button.config(bg="white", fg="#073472", relief="raised", text="View All SNPP Offenses")
        table_visible = False
    else:
        # Clear and hide all tabs
        clear_snpp_inputs()
        notebook.place_forget()
        snpp_table_frame.place(x=10, y=140, width=465, height=520)
        view_snpp_button.config(bg="#073472", fg="white", relief="sunken", text="Close SNPP Offense Table")
        table_visible = True

# --- BOTTOM BAR (reserves space so middle_area can't grow behind it) ---
bottom_bar = Frame(calculator, bg="#D9D9D9")
bottom_bar.pack(side="bottom", fill="x", padx=20, pady=10)

# --- Create the Toggle Button ---
view_snpp_button = Button(calculator,
                          text="View All SNPP Offenses",
                          command=toggle_snpp_table,
                          bg="white",
                          fg="#073472",
                          font=("Arial", 10, "bold"),
                          relief="raised",
                          borderwidth=2)

# Place it anywhere outside the tabs
view_snpp_button.pack(in_=bottom_bar, side="left", padx=(0, 2))
#(HELP)-------------------------------------------------------------------------------------------------------------------------------------------
# Toggle Help Message
help_visible = False  # Global state

def toggle_help():
    global help_visible
    if help_visible:
        help_box.place_forget()
        help_visible = False
        help_button.config(text="Help ❓")
    else:
        help_box.place(relx=1.0, rely=1.0, anchor="se", x=-190, y=-60)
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
                 wraplength=250,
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
help_button.pack(in_=bottom_bar, side="left", padx=(0, 2))
#(PREVIOSE PAGE BUTTON)---------------------------------------------------------------------------------------------------------------------------
def open_previous_page():
    calculator.destroy()
    subprocess.Popen(["python", "identity_details.py"])

previous_button = Button(calculator,
                         text="Previous Page",
                         font=("Arial", 11, "bold"),
                         bg="#E0E0E0",
                         command=open_previous_page)
previous_button.pack(in_=bottom_bar, side="left", padx=(0, 2))
#(SUBMIT BUTTON)----------------------------------------------------------------------------------------------------------------------------------
import sys
def open_submit_page():
    save_inputs_for_calculation()
    calculator.destroy()
    subprocess.Popen([sys.executable, os.path.join(current_dir, "sentence_selection_time_served.py")])

submit_button = Button(calculator,
                       text="Submit",
                       font=("Arial", 11, "bold"),
                       bg="#D0FFD0",
                       command=open_submit_page)
submit_button.pack(in_=bottom_bar, side="left", padx=(0, 2))



json_path = os.path.join(current_dir, "user_data.json")
print("USING JSON PATH:", json_path)


calculator.mainloop()
