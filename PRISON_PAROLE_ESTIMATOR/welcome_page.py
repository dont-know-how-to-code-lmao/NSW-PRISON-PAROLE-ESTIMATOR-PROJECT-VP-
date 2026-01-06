from tkinter import *
from PIL import Image, ImageTk
import subprocess
import sys
import os


welcome_page_calculator = Tk()


# --- window setup ---------------------------------------------------------------------------------------------------------------------------------------------
welcome_page_calculator.title("PAROLE/PRISON SENTENCE TOOL")
welcome_page_calculator.geometry("600x730")
welcome_page_calculator.configure(bg="#D9D9D9")
welcome_page_calculator.resizable(True, True)  # allow resizing

current_dir = os.path.dirname(os.path.abspath(__file__))

# --- HEADER CONTAINER (holds logo + title + purple line) ----------------------------------------------------------------------------------------------------
header_container = Frame(welcome_page_calculator, bg="#D9D9D9")
header_container.pack(side=TOP, fill=X)

# Row 1: logo + (optional) title text------------------------------------------------------------------------------------------------------------------------
top_row = Frame(header_container, bg="#D9D9D9")
top_row.pack(side=TOP, fill=X, padx=12, pady=(10, 6))

# LOGO ONLY (top-left)---------------------------------------------------------------------------------------------------------------------------------------------
logo_path = os.path.join(current_dir, "logo.png")  # <- make a logo-only PNG
logo_img = Image.open(logo_path)

# optional: scale logo to a nice size (keep aspect) -------------------------------------------------------------------------------------------------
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

# (MESSAGES)-------------------------------------------------------------------------------------------------------------------------------
welcome_text_box = Label(
    welcome_page_calculator,
    text="Welcome to the NSW Parole Estimator",
    font=("Canva Sans", 15, "bold"),
    fg="#073472",
    bg="#D9D9D9"
)
welcome_text_box.pack(pady=(8, 0))

# Container that holds the text (must be packed!)
text_container = Frame(welcome_page_calculator, bg="#D9D9D9")
text_container.pack(fill="x", padx=12, pady=(5, 10))

# Create labels INSIDE the container
info_text_box = Label(
    text_container,
    text=(
        "This tool helps estimate parole eligibility based on your offence, court-imposed sentence, "
        "and relevant legal factors. It is built in reference to the Crimes (Sentencing Procedure) Act "
        "1999 (NSW), especially:\n"
        "- Division 1A – Standard Non-Parole Period (SNPP) offences\n"
        "- Division 2 – Concurrent and Consecutive Sentencing Rules\n"
        "It is best suited for persons sentenced under NSW law and facing custodial sentences for offences listed in the SNPP Table."
    ),
    font=("Canva Sans", 10),
    fg="#073472",
    bg="#D9D9D9",
    justify="left",
    anchor="w",
    wraplength=1
)
info_text_box.pack(fill="x", pady=(8, 8))

warning_text_box = Label(
    text_container,
    text=(
        "However, sentencing and parole outcomes are ultimately determined by the court and the State Parole Authority, "
        "and cannot be precisely predicted by this tool. Many individualised and subjective factors affect sentencing "
        "outcomes, including statutory exclusions, mental health legislation, and judicial discretion.\n\n"
        "Importantly, the SNPP is not a starting point, average, or default sentence. As held in Muldrock v The Queen "
        "[2011] HCA 39, [25], the SNPP operates only as a legislative guidepost and does not determine or control the "
        "sentencing judge’s task.\n\n"
        "Further, this tool cannot account for the totality principle, which requires courts to ensure that multiple "
        "sentences reflect an appropriate aggregate punishment. As explained in Mill v The Queen (1988) 166 CLR 59, 63, "
        "the sentencing process involves a matter of judgment rather than calculation, ensuring the total sentence is "
        "“just and appropriate” in light of all circumstances.\n\n"
        "You should always seek advice from a qualified criminal lawyer. This estimator is provided for informational and "
        "educational purposes only, and cannot replicate the complex evaluative task undertaken by sentencing courts."
    ),
    font=("Canva Sans", 10),
    fg="#FF0201",
    bg="#D9D9D9",
    justify="left",
    anchor="w",
    wraplength=1
)
warning_text_box.pack(fill="x")

# Resize wraplength whenever container width changes
def update_wraplength(event):
    new_width = max(200, event.width - 20)
    info_text_box.config(wraplength=new_width)
    warning_text_box.config(wraplength=new_width)

text_container.bind("<Configure>", update_wraplength)

# Actions container (checkbox + Next) 
action_container = Frame(welcome_page_calculator, bg="#D9D9D9")
action_container.pack(fill="x", padx=12, pady=(10, 20))



#(I UNDERSTAND CHECK BUTTON BEFORE PROCEED BUTTON CONTINUES / AND PROCEED BUTTON)-----------------------------------------------------------
def i_understand(): 
    if understand.get() == 1:
        print("Checkbox selected")
        proceed_button.pack(pady=10)  # Show the Proceed button
    else:
        print("Checkbox deselected")
        proceed_button.pack_forget()  # Hide the Proceed button

understand = IntVar()

check_button = Checkbutton(
    action_container,
    text="I understand the limitations and wish to proceed",
    variable=understand,
    onvalue=1,
    offvalue=0,
    command=i_understand,
    bg="#D9D9D9",
    activebackground="#D9D9D9",
    fg="#073472",
    font=("Canva Sans", 10)
)
check_button.pack(anchor="w", padx=12)


import os
import sys
from subprocess import call


def open_other_file():
    welcome_page_calculator.destroy()
    os.chdir(os.path.dirname(os.path.abspath(__file__)))  # Ensure current dir
    call([sys.executable, "identity_details.py"])

proceed_button = Button(
    action_container,
    text="Next",
    command=open_other_file,
    font=("Arial", 12, "bold"),
    bg="#FFFFFF",
    fg="#073472"
)
proceed_button.pack_forget()


welcome_page_calculator.mainloop()