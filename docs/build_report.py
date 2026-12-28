"""
Builds the project report  docs/LiveGuard_Project_Report.docx  with python-docx.

Run (needs:  pip install python-docx):
    python docs/build_report.py

Edit TEAM / INSTRUCTOR below if the names change, then run it again.
"""

import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "LiveGuard_Project_Report.docx")

TITLE = "Liveness Detection and Video Manipulation Analysis System"
PRODUCT = "LiveGuard"
COURSE = "Information Security"
CLASS = "BS Artificial Intelligence - 4th Semester"
UNIVERSITY = "University of Sargodha, Pakistan"
INSTRUCTOR = "Sir Farooq"
TEAM = [("BSAI51S25R001", "Zenab Noor"), ("BSAI51S25R005", "Saba Maryam"), ("BSAI51S25R009", "Shahzeen Fatima")]
REPOSITORY = "github.com/ZenabNoor/liveguard-liveness-detection"

NAVY = RGBColor(0x17, 0x32, 0x4D)
TEAL = RGBColor(0x1F, 0x6F, 0x8B)
GREY = RGBColor(0x5B, 0x6B, 0x7A)

doc = Document()
figure_number = [0]
table_number = [0]


# ---------------------------------------------------------------- helpers
def setup():
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(section, side, Inches(1))
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12
    for name, size, colour in (("Heading 1", 18, NAVY), ("Heading 2", 13.5, TEAL), ("Heading 3", 11.5, NAVY)):
        style = doc.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = colour
        style.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
        style.paragraph_format.space_before = Pt(14 if name == "Heading 1" else 10)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.keep_with_next = True
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("%s - %s  |  Page " % (PRODUCT, COURSE))
    run.font.size = Pt(8.5); run.font.color.rgb = GREY
    for tag, text in (("begin", None), (None, "PAGE"), ("end", None)):
        r = footer.add_run(); r.font.size = Pt(8.5); r.font.color.rgb = GREY
        if tag:
            element = OxmlElement("w:fldChar"); element.set(qn("w:fldCharType"), tag)
        else:
            element = OxmlElement("w:instrText"); element.set(qn("xml:space"), "preserve"); element.text = text
        r._r.append(element)


def h1(text):
    doc.add_heading(text, level=1)


def h2(text):
    doc.add_heading(text, level=2)


def h3(text):
    doc.add_heading(text, level=3)


def p(text, bold=False, italic=False, size=None, colour=None, align=None, after=None):
    paragraph = doc.add_paragraph()
    parts = text.split("**")                     # **bold** inside a paragraph
    for index, part in enumerate(parts):
        if not part:
            continue
        run = paragraph.add_run(part)
        run.bold = bold or index % 2 == 1
        run.italic = italic
        if size:
            run.font.size = Pt(size)
        if colour:
            run.font.color.rgb = colour
    if align:
        paragraph.alignment = align
    if after is not None:
        paragraph.paragraph_format.space_after = Pt(after)
    return paragraph


def bullets(items, style="List Bullet"):
    for item in items:
        paragraph = doc.add_paragraph(style=style)
        parts = item.split("**")
        for index, part in enumerate(parts):
            if part:
                paragraph.add_run(part).bold = index % 2 == 1
        paragraph.paragraph_format.space_after = Pt(2)


def code(text):
    for line in text.strip("\n").split("\n"):
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.keep_with_next = True      # keep a code block on one page
        paragraph.paragraph_format.left_indent = Inches(0.25)
        run = paragraph.add_run(line if line else " ")
        run.font.name = "Consolas"; run.font.size = Pt(9)
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        shade = OxmlElement("w:shd")
        shade.set(qn("w:val"), "clear"); shade.set(qn("w:color"), "auto"); shade.set(qn("w:fill"), "F2F4F7")
        paragraph._p.get_or_add_pPr().append(shade)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def shade_cell(cell, fill):
    shade = OxmlElement("w:shd")
    shade.set(qn("w:val"), "clear"); shade.set(qn("w:color"), "auto"); shade.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shade)


def table(headers, rows, widths, caption=None, size=9.5, spacer=True):
    if caption:
        table_number[0] += 1
        c = p("Table %d. %s" % (table_number[0], caption), bold=True, size=9.5, colour=GREY, after=3)
        c.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    layout = OxmlElement("w:tblLayout")           # fixed layout = Word respects our widths
    layout.set(qn("w:type"), "fixed")
    t._tbl.tblPr.append(layout)
    for index, width in enumerate(widths):
        t.columns[index].width = Inches(width)
    for index, text in enumerate(headers):
        cell = t.rows[0].cells[index]
        cell.width = Inches(widths[index])
        cell.text = ""
        cell.paragraphs[0].paragraph_format.keep_with_next = True   # header stays with first row
        run = cell.paragraphs[0].add_run(text)
        run.bold = True; run.font.size = Pt(size); run.font.color.rgb = RGBColor(255, 255, 255)
        shade_cell(cell, "17324D")
    for number, row in enumerate(rows):
        new_row = t.add_row()
        keep = OxmlElement("w:cantSplit")         # do not break a row across two pages
        new_row._tr.get_or_add_trPr().append(keep)
        cells = new_row.cells
        for index, text in enumerate(row):
            cells[index].width = Inches(widths[index])
            cells[index].text = ""
            paragraph = cells[index].paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(1)
            parts = str(text).split("**")
            for k, part in enumerate(parts):
                if part:
                    run = paragraph.add_run(part)
                    run.font.size = Pt(size)
                    run.bold = k % 2 == 1
            if number % 2 == 1:
                shade_cell(cells[index], "F3F6F9")
    if spacer:
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def figure(relative_path, caption, width=6.3):
    path = os.path.join(HERE, relative_path)
    if not os.path.isfile(path):
        return False
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.keep_with_next = True
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.add_run().add_picture(path, width=Inches(width))
    figure_number[0] += 1
    c = p("Figure %d. %s" % (figure_number[0], caption), italic=True, size=9.5, colour=GREY,
          align=WD_ALIGN_PARAGRAPH.CENTER, after=10)
    return True


def page_break():
    doc.add_page_break()


# ------------------------------------------------------------------ cover
def cover():
    for _ in range(4):
        doc.add_paragraph()
    p("PROJECT REPORT", bold=True, size=14, colour=TEAL, align=WD_ALIGN_PARAGRAPH.CENTER, after=14)
    p(TITLE, bold=True, size=25, colour=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)
    p('"%s" - checks that a real, live person is in front of the camera' % PRODUCT, italic=True,
      size=12, colour=GREY, align=WD_ALIGN_PARAGRAPH.CENTER, after=30)
    p("Course: %s" % COURSE, bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    p(CLASS, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    p(UNIVERSITY, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, after=30)
    table(["Roll Number", "Student Name"], TEAM, [2.4, 3.2], size=11)
    table(["Submitted to", "Repository"], [(INSTRUCTOR, REPOSITORY)], [2.4, 3.2], size=11)
    page_break()


def contents():
    h1("Table of Contents")
    entries = ["1. Summary", "2. Introduction and Problem", "3. Objectives and Scope",
               "4. Information Security Concepts Used", "5. Possible Attacks", "6. System Design",
               "7. How We Implemented Each Part", "8. Tasks Performed",
               "9. Testing and Results", "10. Problems Found and Fixed", "11. Limitations, Uses and Future Work",
               "12. How to Run the Project", "13. Conclusion", "References", "Appendix A. Main Settings",
               "Appendix B. Live Trial Sheet"]
    for entry in entries:
        p(entry, after=2)
    page_break()


# ---------------------------------------------------------------- content
def body():
    # 1 ----------------------------------------------------------------
    h1("1. Summary")
    p("Many apps check a user by looking at their face through a camera. But finding a face does not prove that a "
      "real person is there. A printed photo or a recorded video also has a face in it. Someone can use this to "
      "cheat the system.")
    p("LiveGuard is a Python program that tries to stop this. It asks the user to do three random actions, such as "
      "blinking, turning the head or opening the mouth. It checks if the actions were done correctly and in time. "
      "It also checks the video for signs of faking. At the end it shows one of three results: **Verification "
      "Passed**, **Verification Failed** or **Manual Review Required**, and it gives the reasons.")
    p("The program also protects itself. The challenges cannot be guessed easily, every attempt is saved in a log "
      "that shows if someone changed it, three failures lock the system for a short time, and no picture or video "
      "is saved.")
    p("We used OpenCV, NumPy, pandas and matplotlib, which we studied this semester, and one ready-made model "
      "(MediaPipe) that finds points on the face. The project has 31 automatic tests and all of them pass.")

    # 2 ----------------------------------------------------------------
    h1("2. Introduction and Problem")
    p("A system can check who you are in three ways: something you know (a password), something you have (a phone "
      "or card) or something you are (your face or fingerprint). Using the face is easy for the user, but a face "
      "is not a secret. Anyone can find photos and videos of a person online. So a face check is only useful if it "
      "also checks **liveness**, which means that a real person is present right now.")
    p("Common ways to cheat a face check are:")
    bullets(["**Photo attack** - showing a printed photo or a photo on a phone.",
             "**Replay attack** - playing an old video of the person.",
             "**Frozen camera** - sending a still picture instead of the live camera.",
             "**Edited video** - joining clips so that the right actions seem to happen.",
             "**Deepfake** - a face made by AI. Our project only covers basic signs of this."])
    p("**Problem statement:** make a program that decides if a live person is in front of the camera, using random "
      "challenges and simple video checks, and that explains its decision.")

    # 3 ----------------------------------------------------------------
    h1("3. Objectives and Scope")
    h2("3.1 Objectives (from the proposal)")
    bullets(["Take live video from the camera and find the face.",
             "Keep following the face during the check.",
             "Give random challenges such as blinking or turning the head.",
             "Check that the person does each challenge correctly and in time.",
             "Check the video for basic signs of replay or editing.",
             "Combine everything into one result with reasons."])
    h2("3.2 Scope")
    p("**Included:** webcam video, face detection, four types of challenges, video checks, a risk score, a screen "
      "for the user, reports and tests.")
    p("**Not included:** finding out who the person is, training a deepfake model, and catching every possible "
      "type of fake.")
    h2("3.3 What we added to the proposal")
    p("These things were not in the first idea. They were added to make the project more secure:")
    table(["What was added", "Why"], [
        ("Secure random numbers (secrets module)", "If the challenge can be guessed, it gives no protection."),
        ("Random waiting time and random number of blinks", "Makes it harder to prepare a video in advance."),
        ("Wrong actions fail the challenge", "Otherwise a video of a person who keeps moving could pass."),
        ("Calibration for each user", "Everyone's eyes are different, so the program first learns the user's normal face."),
        ("Audit log with HMAC codes", "Shows if someone changed a failed result to passed."),
        ("Lock after three failures", "Stops someone from trying again and again."),
        ("No pictures or videos saved", "Face data is private. What is not saved cannot be stolen."),
        ("Video file mode", "Lets us test attacks and show them to others."),
    ], [2.5, 3.8], "Additions to the proposal")

    # 4 ----------------------------------------------------------------
    h1("4. Information Security Concepts Used")
    table(["Concept", "How LiveGuard uses it"], [
        ("Authentication", "The face is \"something you are\". The liveness check makes it more reliable."),
        ("Challenge-response", "The system asks for a random action and only a live person can answer it."),
        ("Replay attack", "An old video does not match the new random challenges."),
        ("Secure randomness", "The secrets module is used because normal random numbers can be predicted."),
        ("Integrity", "HMAC-SHA256 codes show if the log was changed."),
        ("Accountability", "Every attempt is saved with its time, session id and result."),
        ("Protection from repeated guessing", "Three failures within 5 minutes lock the system for 60 seconds."),
        ("Privacy", "Only numbers are saved, never pictures. The secret key is not uploaded to GitHub."),
        ("Defence in depth", "There are several layers: challenges, video checks, lockout and audit log."),
        ("Fail closed", "If something goes wrong, the result is FAILED and never PASSED."),
        ("False acceptance and false rejection", "Strict limits stop more attackers but may also reject real users. We tested both in Section 9."),
    ], [2.2, 4.1], "Security concepts and their use in the project")

    # 5 ----------------------------------------------------------------
    h1("5. Possible Attacks")
    p("**What we protect:** the final result and the audit log. **The attacker:** someone who has photos or videos "
      "of the user, can try many times and may be able to open the log file. We do not cover advanced live "
      "deepfakes, 3-D masks or malware on the computer.")
    figure("diagrams/04_threat_model.png", "Attacks and how the system stops them.")
    if figure("diagrams/drawio_use_case.png", "Use case diagram (made in draw.io).", width=6.0):
        p("The use case diagram shows what the user and the administrator can do. The red ovals show what an "
          "attacker may try, and the green arrows show which part stops it.")

    # 6 ----------------------------------------------------------------
    h1("6. System Design")
    h2("6.1 Architecture")
    p("The system has six modules, as planned in the proposal. Each module does one job and is in its own Python "
      "file (module 6 has two). The file session.py connects them and runs one session step by step.")
    figure("diagrams/01_architecture.png", "System architecture.")
    table(["Module (file)", "Takes", "Gives"], [
        ("1. Input (input_module.py)", "Webcam or video file", "Frames that are 640 pixels wide, or an error message"),
        ("2. Face Detection (face_tracker.py)", "Frame", "Number of faces, 478 face points and the face box"),
        ("3. Liveness Check (liveness.py)", "Face points", "Eye, mouth and head values, and the result of each challenge"),
        ("4. Video Analysis (video_analysis.py)", "Frame and face box", "Seven checks for signs of faking"),
        ("5. Risk Assessment (risk.py)", "Results of modules 3 and 4", "Final result, risk score and reasons"),
        ("6. Screen and Reports (ui.py, report.py)", "Frame and result", "Screen, chart, CSV file and statistics"),
        ("Audit log (audit_log.py)", "Final result", "Saved log entry, lockout time and log check"),
    ], [2.4, 1.6, 2.3], "Modules with their inputs and outputs")
    h2("6.2 Flow of one session")
    figure("diagrams/02_session_flow.png", "Flow of one session.", width=4.7)
    h2("6.3 Data passed between modules")
    p("The modules pass data to each other in normal Python dictionaries. For example:")
    code('challenge = {"type": "BLINK", "target": 3, "delay": 1.24,\n'
         '             "label": "Blink your eyes 3 times"}\n'
         'result    = {"type": "BLINK", "passed": True,\n'
         '             "reason": "3 blinks detected", "time_taken": 2.1}\n'
         'final     = {"status": "VERIFICATION PASSED", "risk_score": 0,\n'
         '             "risk_level": "LOW", "reasons": [("OK", "Blink ..."), ...]}')
    h2("6.4 Data flow and ER diagrams")
    figure("diagrams/drawio_dfd_level_0.png", "Data flow diagram, level 0.")
    figure("diagrams/drawio_dfd_level_1.png", "Data flow diagram, level 1.")
    figure("diagrams/drawio_er_diagram.png", "ER diagram.", width=5.8)
    p("One session has up to three challenges, seven video checks and many frames. Each row in the log also keeps "
      "the code of the row before it (prev_mac), which joins the rows like a chain. The ER diagram shows how the "
      "data is related. The program saves it in CSV files and not in a database, because it runs on one computer.")
    p("These diagrams and the use case diagram were made in draw.io. The file is "
      "docs/diagrams/liveguard_diagrams.drawio.")

    # 7 ----------------------------------------------------------------
    h1("7. How We Implemented Each Part")
    table(["Used for", "Tool", "Version"], [
        ("Language", "Python", "3.14"), ("Video, images and screen", "OpenCV (opencv-contrib-python)", "5.1.0"),
        ("Points on the face", "MediaPipe Face Landmarker (ready-made)", "1.5.0"), ("Calculations", "NumPy", "2.5.5"),
        ("Log and statistics", "pandas", "3.1.2"), ("Charts and some diagrams", "matplotlib", "3.11.2"),
        ("Random challenges and HMAC", "secrets, hmac, hashlib (part of Python)", "-"), ("Tests", "pytest", "9.2.0"),
        ("DFD, ER and use case diagrams", "draw.io", "online"),
    ], [2.5, 2.8, 1.0], "Tools used")

    h2("7.1 Input")
    p("The function open_camera() opens the webcam and reads a few frames to make sure the camera really works. If "
      "it does not work, the user sees a clear message and the program does not crash. Every frame is resized to "
      "640 pixels wide, so the limits work the same on different webcams. The picture is also flipped like a mirror.")
    h2("7.2 Face Detection")
    p("MediaPipe gives 478 points on each face. We use these points to make a box around the face, count the faces "
      "and notice when the face is lost. This is the only ready-made model in the project. The other measurements "
      "are calculated from its points with NumPy.")
    h2("7.3 Liveness Check")
    figure("diagrams/06_measurements.png", "The three measurements.")
    h3("Measurements")
    p("We use ratios because they stay almost the same when the user is near the camera or far from it.")
    bullets(["**Eye ratio (EAR)** = height of the eye / width of the eye. It is about 0.30 when open and about 0.10 when closed.",
             "**Mouth ratio (MAR)** = gap between the lips / width of the mouth. Above 0.35 means the mouth is open.",
             "**Head turn (yaw)** = where the nose is between the two cheeks. 0.5 means looking straight. The nose moves to one side when the head turns.",
             "**Face shape** = height of the face / width of the face. It helps us notice a tilted photo."])
    h3("Calibration")
    p("The user first looks straight at the camera for two seconds. The program saves the user's normal eye, head "
      "and face values. It uses the median (middle value), so one blink does not spoil it. An eye counts as closed "
      "when the eye ratio goes below 72 % of the user's normal value. If the head moves, is not facing the camera "
      "or the mouth is open, calibration is repeated. After three tries the session fails.")
    h3("Random challenges")
    code('secure_random = secrets.SystemRandom()\n'
         'chosen = secure_random.sample(CHALLENGE_TYPES, count)   # random order\n'
         'challenge["delay"]  = secure_random.uniform(0.6, 1.8)   # random wait\n'
         'challenge["target"] = secure_random.choice((2, 3))      # 2 or 3 blinks')
    p("There are four challenge types and three are chosen each time, so there are 24 possible orders. The number "
      "of blinks and the waiting time are also random. We used the secrets module because the normal random module "
      "can be predicted and is not safe for security.")
    h3("When a challenge passes or fails")
    table(["Challenge", "Passes when", "Fails when"], [
        ("Blink 2 or 3 times", "The eyes close and open again the required number of times. Each blink must be shorter than 0.8 seconds.", "Time is over (7 s) or the head turns."),
        ("Turn head left / right", "The head turns to the correct side for 3 frames in a row.", "Time is over or the head turns to the wrong side."),
        ("Open mouth", "The mouth is open for 3 frames in a row.", "Time is over or the head turns."),
    ], [1.4, 3.0, 1.9], "Rules for each challenge")
    p("Before each challenge the user must look straight again. The session stops at the first failed challenge.")
    h2("7.4 Video Analysis")
    table(["Check", "How it works", "Warning when", "Points"], [
        ("Frozen picture", "Compares each frame with the one before it.", "More than 30 % of frames are the same", "50 (strong)"),
        ("Second face", "Counts the faces in every frame.", "Two faces in more than 10 % of frames", "40 (strong)"),
        ("Scene cut", "Looks for a sudden change in the picture or a jump of the face.", "It happens once or more", "30"),
        ("Face lost", "Counts the frames without a face.", "More than 20 % of frames", "20"),
        ("Blurry face", "Measures how sharp the face is (Laplacian).", "Sharpness below 20", "15"),
        ("Screen pattern", "Looks for the pixel pattern of a phone or laptop screen (Fourier transform).", "Pattern value above 7", "15"),
        ("Glare", "Counts very bright pixels on the face.", "More than 8 % of the face", "10"),
    ], [1.2, 2.6, 1.6, 0.9], "Checks on the video", size=9)
    p("A real camera picture always changes a little, even when nobody moves. So if many frames are exactly the "
      "same, the picture is probably frozen or fake. Blur, screen pattern and glare can also happen with a real "
      "user, so they give fewer points.")
    h2("7.5 Risk Assessment")
    figure("diagrams/03_decision_rules.png", "Decision rules.", width=5.2)
    p("The risk score starts at 0. It gets 60 points if the challenges failed, plus the points of every warning, up "
      "to 100. One small warning (10 to 20 points) does not stop a pass. A scene cut or two small warnings give "
      "Manual Review. A strong warning always gives Failed. The score comes from our own rules and is **not a "
      "probability**.")
    h2("7.6 Screen and Reports")
    p("The screen is made with OpenCV. It shows the camera picture, the instruction, a time bar and warnings, for "
      "example when there is no face or the picture is too dark. At the end it shows the result, the risk score and "
      "the reasons. After each session the numbers are saved in a CSV file and a chart is saved as a picture. The "
      "command main.py --stats uses pandas to show statistics of all sessions.")
    figure("screenshots/ui_2_challenge.png", "Screen during a challenge (test video made from a public-domain photo).", width=4.6)
    figure("screenshots/ui_3_result_failed.png", "Result of the photo attack: failed.", width=4.6)
    h2("7.7 Audit Log and Lockout")
    figure("diagrams/05_audit_chain.png", "How the log entries are connected.", width=5.5)
    code('message = prev_mac + "|" + "|".join(str(row[c]) for c in DATA_COLUMNS)\n'
         'mac = hmac.new(key, message.encode("utf-8"), hashlib.sha256).hexdigest()')
    p("Each row in the log has a code called mac. It is made from a secret key, the code of the row before it and "
      "the data of the row. If someone changes a row, its code is wrong. If someone deletes a row from the middle, "
      "the next row does not match. The command main.py --verify-log checks this. We used HMAC and not a simple "
      "hash because anyone can calculate a simple hash again, but HMAC needs the secret key.")
    p("The lockout also uses this log. If the last three attempts within five minutes all failed, the user must "
      "wait 60 seconds. Closing and opening the program does not remove the lock.")

    # 8 ----------------------------------------------------------------
    h1("8. Tasks Performed")
    table(["Phase", "Work done", "Output"], [
        ("1. Problem", "Studied photo and replay attacks, blink detection, OpenCV and MediaPipe.", "Problem statement"),
        ("2. Requirements", "Kept FR-1 to FR-11 from the proposal and added security requirements.", "Requirements (Table 8)"),
        ("3. Planning", "Checked that all libraries work on Python 3.14.", "requirements.txt"),
        ("4. Design", "Planned the modules, the session steps, the decision rules and the attacks.", "Diagrams in docs/diagrams"),
        ("5. Setup", "Created the virtual environment and tested the face points and the camera.", "tools/camera_check.py"),
        ("6. Coding", "Wrote the six modules, the session, the audit log and the video file mode.", "liveguard/ and main.py"),
        ("7. Testing", "Tested photo, frozen, edited and replay attacks, changes in the log and the lockout.", "tests/ and Section 9"),
        ("8. Documentation", "Fixed the problems found and wrote the README and this report.", "Report and README"),
    ], [1.4, 3.3, 1.6], "Work done in each phase")

    # 9 ----------------------------------------------------------------
    h1("9. Testing and Results")
    h2("9.1 How we tested")
    p("An automatic test cannot use a real person, so the tests work in two ways:")
    bullets(["**Test videos:** four short attack videos made from a public-domain photo (a still photo, a photo held in the hand, an edited clip and an empty scene).",
             "**Simulated user:** a small program that gives eye, mouth and head values like a real user or an attacker. The rest of the code is the real code of the project."])
    h2("9.2 Requirements and tests")
    table(["Requirement", "Where in the code", "Test"], [
        ("FR-1 open the webcam", "input_module.open_camera", "T-01, T-02"),
        ("FR-2 capture frames", "input_module.read_frame", "T-01"),
        ("FR-3 detect a face", "face_tracker.FaceTracker", "T-03, T-04"),
        ("FR-4 follow the face", "face_tracker.FaceTracker", "T-03, T-08"),
        ("FR-5 random challenge", "liveness.generate_challenges", "S-09"),
        ("FR-6 clear instructions", "ui.draw_session", "checked by hand"),
        ("FR-7 check within the time limit", "liveness.ChallengeEvaluator", "T-05, T-06, T-07, S-04"),
        ("FR-8 basic video analysis", "video_analysis.VideoAnalyzer", "T-09, S-01, S-03, U-04"),
        ("FR-9 combine the results", "risk.assess", "T-10, U-05"),
        ("FR-10 result with reasons", "risk.assess, ui.draw_result", "T-10"),
        ("FR-11 handle errors", "open_camera, session.py", "T-02, T-04, T-08"),
    ], [2.1, 2.6, 1.6], "Requirements, code and tests")
    h2("9.3 Test results")
    p("We ran python -m pytest -v on a laptop with Intel Core i7, 8 GB RAM and Windows 11. "
      "**31 tests passed and 0 failed.**")
    table(["ID", "What was tested", "Expected", "Result"], [
        ("T-01", "Video opens", "Frames are 640 pixels wide", "Pass"),
        ("T-02", "No camera or missing file", "Clear message, no crash", "Pass"),
        ("T-03", "Face is visible", "Found in every frame", "Pass"),
        ("T-04", "No face", "Session is not passed", "Pass"),
        ("T-05", "Correct blinks", "Challenge passes", "Pass"),
        ("T-06", "Challenge not completed", "Fails when time is over", "Pass"),
        ("T-07", "Head turn left and right", "Checked and saved", "Pass"),
        ("T-08", "Face is lost", "Session fails safely", "Pass"),
        ("T-09", "Video analysis", "Gives all seven checks", "Pass"),
        ("T-10", "Real user (simulated)", "PASSED with low risk", "Pass"),
        ("S-01", "Still photo as video", "FAILED, frozen picture found", "Pass"),
        ("S-02", "Photo held in the hand", "FAILED, no action done", "Pass"),
        ("S-03", "Edited video", "FAILED, scene cut found", "Pass"),
        ("S-04", "Head turned to the wrong side", "Challenge fails at once", "Pass"),
        ("S-05", "Video of a person who keeps moving", "Never passes (10 sessions)", "Pass"),
        ("S-06", "Photo tilted to look like a blink", "No blink counted", "Pass"),
        ("S-07", "Second face in the picture", "FAILED", "Pass"),
        ("S-08", "Frozen picture but challenges pass", "FAILED", "Pass"),
        ("S-09", "Random challenges", "Many different orders, no repeats", "Pass"),
        ("S-10", "Log row changed or deleted", "Found, with the row number", "Pass"),
        ("S-11", "Three failures", "Locked, then opens again", "Pass"),
        ("S-12", "Privacy", "No picture or video of the user saved", "Pass"),
        ("S-13", "Head moving during calibration", "Calibration not accepted", "Pass"),
        ("S-14", "Eyes already closed at the start", "Not counted as a blink", "Pass"),
        ("U-01 to 06", "Calculations and rules", "Correct values", "Pass"),
    ], [0.8, 2.4, 2.4, 0.7], "Test cases and results", size=9)
    h2("9.4 Experiment: can a photo copy the actions?")
    p("We rotated the test photo in software, as if someone was tilting it in front of the camera, and measured the "
      "values again.")
    table(["Rotation of the photo", "Eye ratio (blink is below 0.200)", "Head turn (0.5 is straight)", "Face shape"], [
        ("0 degrees", "0.278", "0.513", "1.095"),
        ("Tilted back 30 degrees", "0.263", "0.520", "0.984"),
        ("Tilted back 50 degrees", "0.215", "0.518", "0.870"),
        ("Tilted back 60 degrees", "face not found", "-", "-"),
        ("Turned sideways 30 degrees", "0.319", "0.500", "1.204"),
        ("Turned sideways 50 degrees", "0.432", "0.498", "1.481"),
    ], [1.9, 1.7, 1.6, 1.1], "Values measured on a rotated photo")
    p("**Result:** the head turn value stayed near 0.5, because a photo is flat and its nose does not stick out. The "
      "eye ratio became smaller but never went below the blink limit. So in this test the photo could not copy a "
      "head turn or a blink.")
    h2("9.5 Experiment: many simulated sessions")
    table(["Simulated behaviour", "Sessions", "Passed", "Meaning"], [
        ("Real user who does every action", "160", "160 (100 %)", "No real user rejected"),
        ("Still, like a photo", "50", "0", "No attack accepted"),
        ("Turns to the wrong side", "50", "0", "No attack accepted"),
        ("Video of a person who keeps moving, before our fix", "400", "11 (2.75 %)", "Problem found (D-02)"),
        ("Same video, after our fix", "300", "0", "Problem fixed"),
    ], [2.9, 0.8, 1.1, 1.5], "Results of simulated sessions")
    p("These numbers are from a simulation. They show that the logic works, but results with real people, light and "
      "cameras can be different. Results with real people should be written in Appendix B.")
    h2("9.6 Speed")
    p("The program needs about 15 milliseconds for one frame on our laptop. This is fast enough for a normal webcam, "
      "which gives 15 to 30 frames per second.")
    h2("9.7 Sample outputs")
    figure("screenshots/chart_photo_attack.png", "Chart of the photo attack. The lines stay flat because a photo cannot act.")
    figure("screenshots/chart_genuine_user.png", "Chart of a simulated real user. The blinks, head turn and open mouth can be seen.")
    figure("screenshots/ui_4_result_passed.png", "Result screen of a passed session.", width=4.6)
    figure("screenshots/statistics.png", "Statistics of the saved sessions.")

    # 10 ---------------------------------------------------------------
    h1("10. Problems Found and Fixed")
    table(["ID", "Problem", "Reason", "Fix"], [
        ("D-01", "The screen pattern check gave a warning for every video.", "Normal pictures also have strong low frequencies.", "We compare each frequency with others near it and set a better limit."),
        ("D-02", "A video of a person who keeps moving passed 11 of 400 sessions.", "Calibration accepted a moving head.", "The head must be still and straight. After the fix: 0 of 300."),
        ("D-03", "A blink that started before the challenge was counted.", "We did not check that the eyes were open first.", "A blink must now start with open eyes."),
        ("D-04", "Fast blinks were missed on a slow camera.", "Two closed frames were needed.", "One closed frame is now enough."),
        ("D-05", "A covered camera only showed \"no face\".", "Brightness was not checked.", "Added the message \"Image too dark\"."),
        ("D-06", "OpenCV did not import after installation.", "Two OpenCV packages were installed together.", "Only one is now in requirements.txt."),
    ], [0.5, 2.0, 1.8, 2.0], "Problems and how they were fixed", size=9)

    # 11 ---------------------------------------------------------------
    h1("11. Limitations, Uses and Future Work")
    h2("11.1 Limitations")
    bullets(["Poor light, shiny glasses or a slow camera can make a real user fail.",
             "There are only 42 different sets of challenges, counting the order and the 2 or 3 blinks. More actions would be safer.",
             "A very good live deepfake or a 3-D mask may not be caught.",
             "The program trusts the camera, so a fake camera program with a live deepfake could cheat it.",
             "It checks that a person is live. It does not check who the person is.",
             "The log check cannot notice if the newest rows are removed, and the key is on the same computer.",
             "The risk score uses our own rules and was not tested on a large data set."])
    h2("11.2 Where it can be used")
    p("It can be a first step before another check, for example for attendance in online classes, before an online "
      "exam, or when opening a bank or mobile wallet account. It should be used together with other checks.")
    h2("11.3 Future work")
    bullets(["Compare the face with a saved photo, to also check who the person is.",
             "Add more challenges, such as nodding, smiling or reading numbers aloud.",
             "Change the screen colour and check if the light on the face also changes.",
             "Make the decision on a server so the user cannot change the program.",
             "Keep the secret key in a safer place.",
             "Test on a public data set of real and fake faces."])

    # 12 ---------------------------------------------------------------
    h1("12. How to Run the Project")
    code("py -m venv .venv\n"
         ".\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt\n\n"
         ".\\.venv\\Scripts\\python.exe main.py                    # use the webcam\n"
         ".\\.venv\\Scripts\\python.exe main.py --video clip.mp4   # use a video file\n"
         ".\\.venv\\Scripts\\python.exe main.py --verify-log       # check the log\n"
         ".\\.venv\\Scripts\\python.exe main.py --stats            # show statistics\n"
         ".\\.venv\\Scripts\\python.exe tools\\camera_check.py      # check the camera\n"
         ".\\.venv\\Scripts\\python.exe -m pytest -v               # run the tests")
    p("Keys: SPACE = start, R = try again, V = check the log, Q = quit.")
    table(["Folder or file", "What is in it"], [
        ("main.py", "Starts the program"),
        ("liveguard/", "The six modules, the session, the audit log and the settings"),
        ("models/face_landmarker.task", "The ready-made MediaPipe model"),
        ("tests/", "Automatic tests and the program that makes the test videos"),
        ("tools/", "Camera check and the script for the report pictures"),
        ("docs/", "Report, presentation, diagrams and screenshots"),
        ("logs/, reports/", "Made when the program runs. They are not uploaded to GitHub."),
    ], [2.2, 4.1], "Folders in the project")

    # 13 ---------------------------------------------------------------
    h1("13. Conclusion")
    p("We made a working program that checks if a live person is in front of the camera. It uses random challenges, "
      "simple video checks and clear rules to decide the result. Testing it like an attacker helped us find and fix "
      "real problems. For example, a video of a moving person passed in 2.75 % of simulated sessions before the fix, "
      "and in none of 300 after it. The project is a student prototype and not a complete security product, but it "
      "shows how a face check can be made safer.")

    h1("References")
    bullets(["T. Soukupova and J. Cech, \"Real-Time Eye Blink Detection using Facial Landmarks\", 2016 (eye ratio).",
             "ISO/IEC 30107, Biometric presentation attack detection.",
             "NIST SP 800-63B, Digital Identity Guidelines.",
             "RFC 2104, HMAC: Keyed-Hashing for Message Authentication, 1997.",
             "Google MediaPipe documentation, Face Landmarker.",
             "OpenCV, NumPy, pandas and matplotlib documentation.",
             "Python documentation: secrets, hmac and hashlib."], style="List Number")

    # appendix A ---------------------------------------------------------
    h1("Appendix A. Main Settings")
    p("All limits are in one file, liveguard/config.py, so they are easy to change.")
    table(["Setting", "Value", "Meaning"], [
        ("NUM_CHALLENGES", "3", "Challenges in one session"),
        ("CHALLENGE_TIME_LIMIT", "7 s", "Time for each challenge"),
        ("CALIBRATION_SECONDS", "2 s", "Time to learn the user's normal face"),
        ("RANDOM_DELAY_RANGE", "0.6 - 1.8 s", "Random wait before a challenge"),
        ("EAR_CLOSED_FACTOR", "0.72", "Eye is closed below 72 % of normal"),
        ("BLINK_MAX_SECONDS", "0.8 s", "A longer closing is not a blink"),
        ("TURN_THRESHOLD", "0.13", "How far the head must turn"),
        ("MAR_OPEN_THRESHOLD", "0.35", "Mouth is open above this"),
        ("HOLD_FRAMES", "3", "Frames the action must be held"),
        ("TRACKING_LOST_TIMEOUT", "2 s", "Session ends if the face is lost this long"),
        ("RISK_REVIEW_SCORE", "25", "Manual review from this score"),
        ("RISK_FAIL_SCORE", "60", "Failed from this score"),
        ("MAX_FAILED_ATTEMPTS", "3", "Failures before the lock"),
        ("LOCKOUT_SECONDS", "60 s", "How long the lock lasts"),
    ], [2.5, 1.1, 2.7], "Main settings", size=9.5, spacer=False)

    # appendix B ---------------------------------------------------------
    doc.add_heading("Appendix B. Live Trial Sheet", level=1).paragraph_format.page_break_before = True
    p("Results with real people and a real webcam. Each row is one session. Copy the result and the risk score from "
      "the result screen. Each group member should try in good light, in poor light and with glasses, and then try "
      "the attacks.")
    rows = [("G-%d" % n, "Real user", "", "", "", "") for n in range(1, 7)]
    rows += [("A-1", "Printed photo", "", "", "", ""), ("A-2", "Photo on a phone", "", "", "", ""),
             ("A-3", "Video on a phone", "", "", "", ""), ("A-4", "Second person comes in", "", "", "", ""),
             ("A-5", "Camera covered", "", "", "", "")]
    table(["Trial", "Who or what", "Light, glasses", "Result", "Risk", "Correct?"], rows,
          [0.6, 1.9, 1.6, 1.0, 0.5, 0.7], "Live trials (to be filled in by the group)", size=9.5)


setup()
cover()
contents()
body()
doc.save(OUT)
print("saved", OUT, "| figures:", figure_number[0], "| tables:", table_number[0])
