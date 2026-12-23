"""Practice folders for The Conveyor Works. Code in these lessons runs on one of these small in-memory folder trees,
never on the device. Every run starts from the same files. Names and data are made up."""

INBOX = {
    "inbox/scan_0041.pdf": "%PDF scanned page: fitness certificate",
    "inbox/scan_0042.pdf": "%PDF scanned page: sick note",
    "inbox/notes 2026-11-02.txt": "BP 128/84\nHR 76\nfollow up in 2 weeks\n",
    "inbox/notes 2026-11-09.txt": "BP 142/91\nHR 88\nrecheck BP\n",
    "inbox/rota-december.csv": "name,01,02,03\nDov,D1,D1,OFF\n",
    "inbox/Photo 3.JPG": "(a photo)",
    "inbox/old/": "",
    "README.txt": "Dov's desk. Everything new lands in inbox/.\n",
}

DRIVE = {
    "unsorted/Ringtone - Morning Bell.mp3": "(audio)",
    "unsorted/notify ding.mp3": "(audio)",
    "unsorted/Dune.epub": "(book)",
    "unsorted/Clinical Pharmacology 6th ed.pdf": "(book)",
    "unsorted/CV 2026.docx": "(document)",
    "unsorted/rota-january.xlsx": "(spreadsheet)",
    "unsorted/rota-february.xlsx": "(spreadsheet)",
    "unsorted/IMG_2041.jpg": "(photo)",
    "unsorted/Screenshot 2026-12-01.png": "(screenshot)",
    "unsorted/sick note template.docx": "(document)",
    "unsorted/setup.exe": "(program)",
    "Music/Ringtones/": "",
}

NOTES = {
    "notes/triage.txt": (
        "08:05  Patient ID: QX-1043  BP 150/95  HR 102  chest pain, onset 07:30\n"
        "08:40  patient id qx-1051   bp 118/76 hr 70   sprained ankle\n"
        "09:12  ID QX-1060 BP: 160/100  HR 96  headache  ; refer?\n"
        "09:30  no ID given  HR 64  dressing change\n"
        "10:02  Patient ID: QX-1043  BP 138/88  HR 90  recheck after aspirin\n"
    ),
}

CLINIC = {
    "records/sick_notes.csv": (
        "name,date,days,reason\n"
        "Omar Saleh,2026-12-14,2,acute gastroenteritis\n"
        "Lina Haddad,2026-12-14,1,migraine\n"
        "Yousef Karim,2026-12-15,3,ankle sprain\n"
    ),
    "templates/sick_note.txt": (
        "Medical certificate\n"
        "\n"
        "This is to certify that $name was seen on $date with $reason.\n"
        "Recommended rest: $days day(s), returning to work on $back.\n"
        "\n"
        "Dr. ______  Clinic stamp ______\n"
    ),
    "out/": "",
}

SALES = {
    "pell/november.csv": (
        "date,item,qty,price\n"
        "2026-11-01,bread,12,1.50\n"
        "2026-11-01,  Milk ,4,2.10\n"
        "2026-11-02,bread,,1.50\n"
        "2026-11-02,eggs,6,0.40\n"
        "2026-11-03,BREAD,9,1.5\n"
        "2026-11-03,cheese,two,3.00\n"
        "2026-11-04,milk,5,2.10\n"
        "2026-11-04,eggs,12,0.40\n"
        "\n"
        "2026-11-05,bread,10,1.50\n"
    ),
    "pell/prices.json": '{"bread": 1.5, "milk": 2.1, "eggs": 0.4, "cheese": 3.25}',
}

ROTA = {
    "rota/december.csv": (
        "name,2026-12-28,2026-12-29,2026-12-30,2026-12-31,2027-01-01,2027-01-02\n"
        "Dov,D1,D1,OFF,N,N,PN\n"
        "Wren,OFF,E,E,D1,OFF,AL\n"
        "Juno,N,PN,OFF,OFF,D2,D2\n"
    ),
    "rota/legend.json": (
        '{"D1": {"label": "Day", "start": "08:00", "end": "20:00"},'
        ' "D2": {"label": "Day (late)", "start": "09:00", "end": "21:00"},'
        ' "E": {"label": "Evening", "start": "14:00", "end": "23:00"},'
        ' "N": {"label": "Night", "start": "20:00", "end": "08:00"},'
        ' "OFF": null, "PN": null, "AL": null}'
    ),
    "calendar/": "",
}

STUDY = {
    "study/electrolytes.md": (
        "# Electrolytes\n"
        "\n"
        "Q: Normal serum sodium?\n"
        "A: 135 to 145 mmol/L\n"
        "\n"
        "Q: Most common cause of hyperkalaemia in a lab report?\n"
        "A: Haemolysis of the sample (pseudohyperkalaemia)\n"
        "\n"
        "Q:   Normal serum potassium? \n"
        "A: 3.5 to 5.0 mmol/L\n"
        "\n"
        "Q: Normal serum sodium?\n"
        "A: 135 to 145 mmol/L\n"
        "\n"
        "Q: ECG sign of hyperkalaemia\n"
        "A: Peaked T waves\n"
    ),
    "study/out/": "",
}

JOBS = {
    "belts/belt_log.csv": (
        "belt,parcels,minutes\n"
        "A,120,60\n"
        "B,95,60\n"
        "C,,60\n"
        "D,80,0\n"
        "E,abc,30\n"
        "F,140,70\n"
    ),
    "belts/~lock.tmp": "",
    "belts/old run.tmp": "(half-written report)",
    "belts/notes.txt": "Belt D was stopped all shift.\n",
    "reports/": "",
}

FIXTURES = {"inbox": INBOX, "drive": DRIVE, "notes": NOTES, "clinic": CLINIC, "sales": SALES, "rota": ROTA, "study": STUDY, "jobs": JOBS}
