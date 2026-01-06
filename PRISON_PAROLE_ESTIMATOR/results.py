from tkinter import *
from PIL import Image, ImageTk
import os, sys, json, subprocess



# ----------------------------
# Helpers
# ----------------------------
def load_user_data() -> dict:
    current_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(current_dir, "user_data.json")
    if not os.path.exists(json_path):
        return {}
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)

def fmt_duration(d: dict) -> str:
    if not isinstance(d, dict):
        return ""
    y = d.get("years", 0)
    m = d.get("months", 0)
    da = d.get("days", 0)
    return f"{y}y {m}m {da}d"

def duration_to_days_approx(d: dict) -> int:
    """Approx: 1y=365d, 1m=30d."""
    if not isinstance(d, dict):
        return 0
    y = int(d.get("years", 0) or 0)
    m = int(d.get("months", 0) or 0)
    da = int(d.get("days", 0) or 0)
    return y * 365 + m * 30 + da

def is_blank_duration(d: dict) -> bool:
    if not isinstance(d, dict):
        return True
    return duration_to_days_approx(d) <= 0

def compute_required_npp_days(data: dict):
    """
    Returns required NPP in days (approx), or None if no NPP recorded.
    Consecutive: sum NPPs. Otherwise: max NPP.
    """
    inputs = data.get("inputs", {})
    snpp = inputs.get("snpp_offenses", []) or []
    nonsnpp = inputs.get("nonsnpp_offenses", []) or []
    st = (data.get("sentence_type", "") or "").strip()

    npp_days_list = []
    for o in (snpp + nonsnpp):
        parole = o.get("parole")
        if isinstance(parole, dict) and not is_blank_duration(parole):
            npp_days_list.append(duration_to_days_approx(parole))

    if not npp_days_list:
        return None

    if st == "Consecutive":
        return sum(npp_days_list)

    return max(npp_days_list)

def duration_to_days_approx(d: dict) -> int:
    """Approx: 1y=365d, 1m=30d."""
    if not isinstance(d, dict):
        return 0
    y = int(d.get("years", 0) or 0)
    m = int(d.get("months", 0) or 0)
    da = int(d.get("days", 0) or 0)
    return y * 365 + m * 30 + da

def is_blank_duration(d: dict) -> bool:
    if not isinstance(d, dict):
        return True
    return duration_to_days_approx(d) <= 0

def compute_required_npp_days(data: dict) -> int | None:
    """
    Returns required non-parole period in days (approx),
    or None if there isn't enough data saved.
    """
    inputs = data.get("inputs", {})
    snpp = inputs.get("snpp_offenses", []) or []
    nonsnpp = inputs.get("nonsnpp_offenses", []) or []
    st = (data.get("sentence_type", "") or "").strip()

    # Collect all NPPs that were actually saved
    npp_days_list = []
    for o in (snpp + nonsnpp):
        parole = o.get("parole")
        if isinstance(parole, dict) and not is_blank_duration(parole):
            npp_days_list.append(duration_to_days_approx(parole))

    # If we have no NPP recorded, we cannot safely decide eligibility
    if not npp_days_list:
        return None

    if st == "Consecutive":
        return sum(npp_days_list)

    # Concurrent / Aggregate / Not sure -> take the largest NPP (simple + conservative)
    return max(npp_days_list)


# ----------------------------
# Main Window
# ----------------------------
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

# ----------------------------
# Layout container
# ----------------------------
content = Frame(calculator, bg="#D9D9D9")
content.pack(fill="both", expand=True, padx=15, pady=10)

# Section title
Label(content, text="Results Summary", font=("Arial", 14, "bold"), bg="#D9D9D9", fg="#073472").pack(anchor="w", pady=(5, 8))

# White card area
card = Frame(content, bg="white", bd=2, relief="groove")
card.pack(fill="x", pady=(0, 10))

# Identity labels (left aligned)
name_label = Label(card, font=("Arial", 11), fg="#073472", bg="white")
dob_label = Label(card, font=("Arial", 11), fg="#073472", bg="white")
min_label = Label(card, font=("Arial", 11), fg="#073472", bg="white")
centre_label = Label(card, font=("Arial", 11), fg="#073472", bg="white")

for w in (name_label, dob_label, min_label, centre_label):
    w.pack(anchor="w", padx=12, pady=3)

# Sentence / calculation labels
sentence_type_label = Label(card, font=("Arial", 11), fg="#073472", bg="white")
time_served_label = Label(card, font=("Arial", 11), fg="#073472", bg="white")
tes_label = Label(card, font=("Arial", 11), fg="#073472", bg="white")
remaining_label = Label(card, font=("Arial", 11, "bold"), fg="#0A3D62", bg="white")
parole_label = Label(card, font=("Arial", 11, "bold"), bg="white")
parole_label.pack(anchor="w", padx=12, pady=6)


for w in (sentence_type_label, time_served_label, tes_label, remaining_label, parole_label):
    w.pack(anchor="w", padx=12, pady=3)

# Warning box
warning_box = Label(
    content,
    text="",
    font=("Arial", 10),
    justify="left",
    wraplength=440,
    bg="#fff3cd",
    fg="#664d03",
    bd=1,
    relief="solid",
    padx=10,
    pady=10
)
warning_box.pack(fill="x", pady=(0, 10))

# ----------------------------
# Populate UI from saved JSON
# ----------------------------
def populate_results():
    data = load_user_data()

    identity = data.get("identity", {})
    time_served = data.get("time_served", {"years": 0, "months": 0, "days": 0})
    sentence_type = data.get("sentence_type", "")
    results = data.get("results", {})

    # Identity
    name_label.config(text=f"Name: {identity.get('full_name', '')}")
    dob_label.config(text=f"Date of Birth: {identity.get('dob', '')}")
    min_label.config(text=f"MIN Number: {identity.get('min_number', '')}")
    centre_label.config(text=f"Correctional Centre: {identity.get('correctional_centre', '')}")

    # Calculations
    sentence_type_label.config(text=f"Sentence Type: {sentence_type}")
    time_served_label.config(text=f"Time Served: {fmt_duration(time_served)}")

    tes = results.get("tes")
    remaining = results.get("remaining")
    days_remaining = results.get("days_remaining")

    tes_label.config(text=f"Total Effective Sentence (TES): {fmt_duration(tes)}")

    remaining_text = "Remaining: "
    if isinstance(remaining, dict):
        remaining_text += fmt_duration(remaining)
    else:
        remaining_text += "Not calculated yet"

    if isinstance(days_remaining, int):
        remaining_text += f"  (≈ {days_remaining} days)"
    remaining_label.config(text=remaining_text)

    # ----------------------------
    # Parole eligibility (NEW - using saved results fields)
    # ----------------------------
    required_npp = results.get("required_npp")        # dict or None
    parole_eligible = results.get("parole_eligible")  # True/False/None

    if parole_eligible is True:
        parole_label.config(
            text=f"Parole Eligibility: ELIGIBLE ✅ (Required NPP: {fmt_duration(required_npp)})",
            fg="#198754"
        )
    elif parole_eligible is False:
        parole_label.config(
            text=f"Parole Eligibility: NOT ELIGIBLE ❌ (Required NPP: {fmt_duration(required_npp)})",
            fg="#dc3545"
        )
    else:
        parole_label.config(
            text="Parole Eligibility: Unknown (No court-set NPP entered)",
            fg="#6c757d"
        )

    # Warning text
    warning_box.config(
        text=(
            "⚠️ Important:\n"
            "• This tool is educational and provides estimates only.\n"
            "• Parole eligibility and release dates depend on court orders, corrections calculations, and NSW laws.\n"
            "• If any field looks wrong, go back and re-enter the sentence details."
        )
    )

# ----------------------------
# Buttons: Close / Restart
# ----------------------------

button_row = Frame(content, bg="#D9D9D9")
button_row.pack(side="bottom", fill="x", pady=5)

def close_app():
    calculator.destroy()
    sys.exit(0)

def restart_app():
    # Close this window, relaunch your starting script
    calculator.destroy()
    subprocess.Popen([sys.executable, "welcome_page.py"])

restart_button = Button(
    button_row,
    text="Restart",
    font=("Arial", 11, "bold"),
    fg="white",
    bg="#6c757d",
    activebackground="#5a6268",
    command=restart_app
)
restart_button.pack(side="left", padx=5, ipadx=10, ipady=5)

close_button = Button(
    button_row,
    text="Close",
    font=("Arial", 11, "bold"),
    fg="white",
    bg="#d9534f",
    activebackground="#c9302c",
    command=close_app
)
close_button.pack(side="right", padx=5, ipadx=10, ipady=5)

current_dir = os.path.dirname(os.path.abspath(__file__))
json_path = os.path.join(current_dir, "user_data.json")
print("USING JSON PATH:", json_path)

populate_results()

calculator.mainloop()
