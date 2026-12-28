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
    p('"%s" - challenge-response liveness verification with passive video analysis,' % PRODUCT, italic=True,
      size=12, colour=GREY, align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
    p("a tamper-evident audit log and brute-force lockout", italic=True, size=12, colour=GREY,
      align=WD_ALIGN_PARAGRAPH.CENTER, after=30)
    p("Course: %s" % COURSE, bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    p(CLASS, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    p(UNIVERSITY, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, after=30)
    table(["Roll Number", "Student Name"], TEAM, [2.4, 3.2], size=11)
    table(["Submitted to", "Repository"], [(INSTRUCTOR, REPOSITORY)], [2.4, 3.2], size=11)
    page_break()


def contents():
    h1("Table of Contents")
    entries = ["1. Summary", "2. Introduction and Problem Statement", "3. Objectives, Scope and Changes to the Proposal",
               "4. Information Security Concepts Applied", "5. Threat Model", "6. System Design",
               "7. Implementation - How Each Task Was Done", "8. Tasks Performed (SDLC Phases)",
               "9. Testing and Results", "10. Defect Log", "11. Limitations, Real-World Use and Future Work",
               "12. How to Run the Project", "13. Conclusion", "References", "Appendix A. Thresholds (config.py)",
               "Appendix B. Live Trial Sheet"]
    for entry in entries:
        p(entry, after=2)
    page_break()


# ---------------------------------------------------------------- content
def body():
    # 1 ----------------------------------------------------------------
    h1("1. Summary")
    p("Many online services now confirm a user by looking at their face through a camera. Finding a face in a "
      "picture is easy, but it does not prove that a living person is present: a printed photo, a photo on a phone "
      "or a recorded video also contains a face. This weakness is called a **presentation attack**, and replaying "
      "an old recording is a **replay attack**.")
    p("LiveGuard is a working Python prototype that defends against these attacks. It asks the user to perform "
      "three randomly chosen facial actions (a challenge-response protocol), measures the actions with facial "
      "landmarks, examines the video for signs of replay or editing, and combines everything in a transparent "
      "rule-based risk assessment. The result is **Verification Passed**, **Verification Failed** or "
      "**Manual Review Required**, with a reason for every check.")
    p("Because this is an Information Security project, the prototype also protects itself: challenges are "
      "generated with a cryptographically secure random generator, every attempt is recorded in a tamper-evident "
      "audit log (HMAC-SHA256 chain), repeated failures cause a lockout, and no image or video is ever stored.")
    p("The system is built with the libraries studied this semester - OpenCV, NumPy, pandas and matplotlib - plus "
      "one pre-trained face-landmark model (MediaPipe). It is verified by 31 automatic tests, including simulated "
      "photo, frozen-feed, spliced-video and replay attacks.")

    # 2 ----------------------------------------------------------------
    h1("2. Introduction and Problem Statement")
    p("Authentication answers the question \"are you who you claim to be?\" using something you know (password), "
      "something you have (phone, card) or something you are (biometrics such as the face). Face biometrics are "
      "convenient, but a face is not a secret - photos and videos of most people are easy to obtain. A face "
      "check is therefore only useful if it also checks **liveness**: that the face belongs to a real person who "
      "is physically present at this moment.")
    p("Typical attacks against a face check are:")
    bullets(["**Photo attack** - a printed photo or a photo on a phone is held in front of the camera.",
             "**Replay attack** - a previously recorded video of the victim is played to the camera.",
             "**Frozen or virtual camera feed** - software feeds a still image or a looped clip instead of the camera.",
             "**Edited video** - clips are cut together so that the required movements appear to happen.",
             "**Deepfake** - an AI-generated face (only basic indicators are in scope for this prototype)."])
    p("**Problem statement:** build a prototype that decides whether a live person is in front of the camera by "
      "combining an interactive challenge with passive analysis of the video, explains its decision, and applies "
      "sound information-security practice to its own design.")

    # 3 ----------------------------------------------------------------
    h1("3. Objectives, Scope and Changes to the Proposal")
    h2("3.1 Objectives (from the proposal)")
    bullets(["Capture live video through a camera and detect a person's face.",
             "Track the detected face during the verification process.",
             "Generate random challenges such as blinking or turning the head.",
             "Verify whether the person performs the assigned challenge correctly and in time.",
             "Examine the video for basic replay or manipulation indicators.",
             "Combine the results into a verification status with an explanation."])
    h2("3.2 Scope")
    p("In scope: webcam capture, face detection and tracking, four random facial-action challenges, "
      "frame-level and temporal video indicators, a rule-based risk score, a user interface, reports and tests. "
      "Out of scope (unchanged from the proposal): recognising who the person is, training a deepfake model, "
      "detecting every spoof, and production-grade security.")
    h2("3.3 What was added to the original idea")
    p("While building the system we asked what would make it defensible as a security product and useful "
      "outside the classroom. The following items were added to the proposal:")
    table(["Addition", "Why it was needed"], [
        ("Cryptographically secure randomness (secrets module)", "A challenge that can be predicted gives no protection against replay."),
        ("Random delay before each challenge and a random blink count", "Makes it harder to prepare or time a recording."),
        ("Wrong-action rules", "Without them a video of somebody who moves constantly would pass every challenge."),
        ("Per-user calibration with a stillness check", "Different eyes and glasses need different thresholds; a moving head must not be accepted as the baseline."),
        ("Tamper-evident audit log (HMAC-SHA256 chain)", "Accountability and integrity: nobody can silently change a failure into a pass."),
        ("Lockout after three failures", "Stops an attacker from retrying until the random challenges match."),
        ("No storage of images or video", "Biometric data is sensitive; storing less means less can leak."),
        ("Recorded-video mode and attack simulator", "Lets attacks be demonstrated and tested repeatably."),
    ], [2.5, 3.8], "Additions to the proposal")

    # 4 ----------------------------------------------------------------
    h1("4. Information Security Concepts Applied")
    table(["Concept", "Where it appears in LiveGuard"], [
        ("Authentication factor (inherence)", "The face is a biometric factor; liveness makes the factor trustworthy."),
        ("Presentation attack detection", "Challenges and video indicators detect photos, screens and recordings."),
        ("Challenge-response protocol", "The system sends an unpredictable challenge; only a live person can answer it correctly."),
        ("Freshness / nonce", "Each session has a random 64-bit session id and newly generated challenges, so an old answer cannot be reused."),
        ("Replay attack", "Defeated by random order, random blink count, random delays and wrong-action rules."),
        ("Secure randomness (CSPRNG)", "secrets.SystemRandom is used instead of random, whose output can be predicted from its seed."),
        ("Integrity", "HMAC-SHA256 chain over the audit log; hmac.compare_digest for comparison."),
        ("Accountability / non-repudiation", "Every attempt, including cancelled ones, is logged with time, session id and outcome."),
        ("Availability vs. brute force", "Lockout: 3 consecutive failures in 5 minutes block new sessions for 60 seconds."),
        ("Confidentiality / privacy by design", "Data minimisation: only numbers are stored, never images; the secret key is excluded from GitHub."),
        ("Defence in depth", "Independent layers: active challenges, passive indicators, session rules, lockout, audit log."),
        ("Fail-safe defaults (fail closed)", "Any error, missing face, timeout or unclear result ends in FAILED, never in PASSED."),
        ("Least surprise / transparency", "The decision rules are written out and every result lists its reasons."),
        ("False acceptance / false rejection", "Thresholds trade FAR (attacker passes) against FRR (genuine user fails); both are measured in Section 9."),
    ], [2.2, 4.1], "Security concepts and their use in the project")

    # 5 ----------------------------------------------------------------
    h1("5. Threat Model")
    p("**Asset:** the verification decision (a wrong PASSED lets an impostor in) and the audit log. "
      "**Attacker:** a person who has photos or videos of the victim, can use a phone or laptop screen, can retry, "
      "and may have access to the log file. **Not assumed:** professional deepfake software running in real time, "
      "3-D masks, or malware that controls the camera driver.")
    figure("diagrams/04_threat_model.png", "Threat model: each attack, why it fails and the control responsible.")
    if figure("diagrams/drawio_use_case.png", "Use-case and misuse-case diagram (drawn in diagrams.net)."):
        p("The misuse-case diagram shows the attacker's goals in red and the use case that mitigates each one.")

    # 6 ----------------------------------------------------------------
    h1("6. System Design")
    h2("6.1 Architecture")
    p("The system follows the six-module architecture of the proposal. Each module is one Python file with one "
      "responsibility, so modules can be tested and changed independently. A small state machine (session.py) "
      "connects modules 2 to 5 for one verification attempt.")
    figure("diagrams/01_architecture.png", "System architecture and data flow.")
    table(["Module (file)", "Inputs", "Outputs"], [
        ("1. Input (input_module.py)", "Camera index or video path", "640-pixel-wide BGR frames; error message if the camera cannot be used"),
        ("2. Face Detection and Tracking (face_tracker.py)", "Frame, timestamp", "face_count, 478 landmarks, face box, status (OK / NO_FACE / MULTIPLE_FACES)"),
        ("3. Liveness Verification (liveness.py)", "Landmarks, baseline, time", "EAR, MAR, yaw, shape; random challenges; result per challenge"),
        ("4. Video Analysis (video_analysis.py)", "Frame, face box, face count", "Seven indicators: value, limit, flagged, weight, strong"),
        ("5. Risk Assessment (risk.py)", "Challenge results, indicators, session error", "status, risk score, risk level, reasons"),
        ("6. UI and Reporting (ui.py, report.py)", "Frame, session state, final decision", "Screen, session chart (PNG), per-frame CSV, statistics"),
        ("Audit log (audit_log.py)", "Final decision", "Signed log entry; lockout time; integrity verdict"),
    ], [2.2, 1.7, 2.4], "Modules with their inputs and outputs")
    h2("6.2 Flow of one session")
    figure("diagrams/02_session_flow.png", "Flow of one verification session (state machine in session.py).", width=4.9)
    h2("6.3 Data exchanged between modules")
    p("Modules exchange plain Python dictionaries, which keeps the interfaces easy to read and to test:")
    code('face      = {"face_count": 1, "landmarks": array(478, 2),\n'
         '             "box": (x, y, w, h), "status": "OK", "lost_frames": 0}\n'
         'measures  = {"ear": 0.29, "mar": 0.02, "yaw": 0.51, "shape": 1.10}\n'
         'challenge = {"type": "BLINK", "target": 3, "delay": 1.24,\n'
         '             "label": "Blink your eyes 3 times"}\n'
         'result    = {"type": "BLINK", "passed": True,\n'
         '             "reason": "3 blinks detected", "time_taken": 2.1}\n'
         'indicator = {"name": "Frozen / repeated frames", "kind": "temporal",\n'
         '             "value": 0.0, "limit": 0.30, "flagged": False,\n'
         '             "weight": 50, "strong": True}\n'
         'final     = {"status": "VERIFICATION PASSED", "risk_score": 0,\n'
         '             "risk_level": "LOW", "reasons": [("OK", "Blink ..."), ...]}')
    h2("6.4 Analysis diagrams")
    shown = False
    shown |= figure("diagrams/drawio_dfd_level_0.png", "Data flow diagram, level 0 (context).")
    shown |= figure("diagrams/drawio_dfd_level_1.png", "Data flow diagram, level 1.")
    shown |= figure("diagrams/drawio_er_diagram.png", "Entity relationship diagram of the session data.")
    p("The ER diagram, the data flow diagrams (level 0 and level 1) and the use-case / misuse-case diagram were "
      "drawn in diagrams.net (draw.io). The editable source is docs/diagrams/liveguard_diagrams.drawio in the "
      "repository." + ("" if shown else " Open it at app.diagrams.net to view or export the four pages."))
    p("Data model in words: one SESSION has up to three CHALLENGE_RESULT rows, one BASELINE, seven "
      "VIDEO_INDICATOR rows and many FRAME_RECORD rows. Each SESSION row in the audit log also points to the "
      "previous row through prev_mac, which is what forms the chain. Data is stored in CSV files, not in a "
      "database server, because the prototype runs on a single computer.")

    # 7 ----------------------------------------------------------------
    h1("7. Implementation - How Each Task Was Done")
    table(["Component", "Tool", "Version"], [
        ("Language", "Python", "3.14"), ("Video capture, image processing, interface", "OpenCV (opencv-contrib-python)", "5.1.0"),
        ("Face landmarks", "MediaPipe Face Landmarker (pre-trained)", "1.5.0"), ("Numerical work", "NumPy", "2.5.5"),
        ("Tables, log analysis", "pandas", "3.1.2"), ("Charts and diagrams", "matplotlib", "3.11.2"),
        ("Random challenges, HMAC, key", "secrets, hmac, hashlib (standard library)", "-"), ("Tests", "pytest", "9.2.0"),
        ("Analysis diagrams", "diagrams.net (draw.io)", "online"),
    ], [2.6, 2.7, 1.0], "Technology stack")

    h2("7.1 Input Module")
    p("open_camera() opens the webcam with OpenCV and then reads test frames. A camera can open successfully and "
      "still deliver no pictures when Windows privacy settings block it, so the function only reports success after "
      "a real frame arrives; otherwise it returns a readable error message instead of crashing (FR-1, FR-11). "
      "Every frame is resized to a width of 640 pixels so that all later thresholds behave the same on any "
      "webcam, and it is mirrored so the screen behaves like a mirror.")
    h2("7.2 Face Detection and Tracking")
    p("MediaPipe Face Landmarker returns 478 landmark points for each face. It runs in VIDEO mode, which uses "
      "the previous frame to track the face rather than searching from zero each time. The module converts the "
      "landmarks to pixel coordinates, builds the face box, counts faces (up to two, so a second face can be "
      "noticed) and counts consecutive frames without a face. This is the only pre-trained model in the "
      "project; everything after it is our own NumPy code.")
    h2("7.3 Liveness Verification")
    figure("diagrams/06_measurements.png", "The three measurements. All are ratios, so they do not depend on distance from the camera.")
    h3("Measurements")
    bullets(["**Eye Aspect Ratio (EAR)** = (|p2-p6| + |p3-p5|) / (2 x |p1-p4|) using six landmarks per eye. About 0.30 when open, about 0.10 when closed.",
             "**Mouth Aspect Ratio (MAR)** = gap between the lips / width of the mouth. Above 0.35 counts as open.",
             "**Yaw ratio** = position of the nose tip between the two cheek edges (0 to 1). 0.5 means facing the camera. Because the nose sticks out, it moves towards one cheek when the head turns.",
             "**Face shape** = face height / face width, used only by the photo-tilt guard."])
    h3("Calibration")
    p("For two seconds the user looks straight at the camera. The median EAR, yaw and face shape become this "
      "user's baseline, and the blink threshold is set to 72 % of the user's own normal EAR. The median is used "
      "because it ignores a blink that happens during calibration. The baseline is accepted only if the head was "
      "still (yaw spread at most 0.06), really facing the camera (within 0.12 of the centre) and the mouth was "
      "closed; otherwise calibration is repeated up to three times and then the session fails.")
    h3("Random challenge generation")
    code('secure_random = secrets.SystemRandom()\n'
         'chosen = secure_random.sample(CHALLENGE_TYPES, count)   # random order\n'
         'challenge["delay"]  = secure_random.uniform(0.6, 1.8)   # random pause\n'
         'challenge["target"] = secure_random.choice((2, 3))      # 2 or 3 blinks')
    p("Three of four challenge types are chosen without repetition (24 possible orders), the blink count is 2 or "
      "3, and each challenge appears after its own random delay. The secrets module draws from the operating "
      "system's secure random source; the ordinary random module is a predictable generator and is unsuitable "
      "for security decisions.")
    h3("Evaluation rules")
    table(["Challenge", "Passes when", "Fails when"], [
        ("Blink N times", "N blinks are seen. A blink = EAR below the threshold and then above it again, starting from open eyes, lasting at most 0.8 s, with the face shape unchanged.", "Time limit (7 s); or the head turns (not requested)."),
        ("Turn head left / right", "Yaw offset passes 0.13 in the requested direction for 3 frames in a row.", "Time limit; or the head turns in the opposite direction."),
        ("Open mouth", "MAR above 0.35 for 3 frames in a row.", "Time limit; or the head turns (not requested)."),
    ], [1.4, 3.0, 1.9], "Challenge evaluation rules")
    p("Between challenges the user must return to a neutral, centred pose (GET READY phase), so every challenge "
      "starts from the same position. The session stops at the first failed challenge (fail closed).")
    h2("7.4 Video Analysis")
    table(["Indicator", "Type", "How it is calculated", "Flag rule", "Weight"], [
        ("Frozen / repeated frames", "Temporal", "Mean absolute difference between consecutive 160x120 grey frames (cv2.absdiff).", "> 30 % of pairs differ by < 0.15", "50 (strong)"),
        ("Second face in view", "Temporal", "Face count from Module 2 in every frame.", "> 10 % of frames have 2 faces", "40 (strong)"),
        ("Scene cut / face jump", "Temporal", "Frame difference above 45, or face centre moves more than 0.6 face-widths in one frame.", "1 or more events", "30"),
        ("Face lost", "Temporal", "Share of frames with no face.", "> 20 % of frames", "20"),
        ("Blurry face", "Frame", "Variance of the Laplacian of the 128x128 face patch.", "median < 20", "15"),
        ("Screen pattern (moire)", "Frame", "2-D FFT of the face patch; each ring of the spectrum is divided by its own mean, then the strongest remaining peak is taken.", "median peak > 7", "15"),
        ("Glare", "Frame", "Share of face pixels with brightness >= 250.", "median > 8 %", "10"),
    ], [1.25, 0.7, 2.35, 1.2, 0.8], "Video analysis indicators", size=8.5)
    p("A real camera always produces small sensor noise, so two consecutive frames are never identical; a still "
      "image or frozen virtual camera produces identical frames. A screen is a regular grid of pixels, and "
      "filming it produces a repeating pattern that appears as an isolated peak in the Fourier spectrum, which a "
      "natural face does not have. The frame-level indicators are weak evidence, so they carry small weights.")
    h2("7.5 Risk Assessment")
    figure("diagrams/03_decision_rules.png", "Decision rules. The first rule that matches decides.", width=5.4)
    p("The risk score is 60 if the liveness part failed, plus the weight of every flagged indicator, capped at "
      "100. It is a rule-based score, **not a probability of fraud** - a probability would need a labelled data "
      "set and validation. One weak flag alone (10 to 20 points) does not change a pass; any two flags, or a "
      "scene cut (30 points), lead to Manual Review; a strong flag fails the session even when all challenges were completed.")
    h2("7.6 User Interface and Reporting")
    p("The interface is drawn with OpenCV on top of the camera picture: the current step, the instruction, a "
      "shrinking time bar, face brackets, warnings (no face, more than one face, picture too dark) and a final "
      "screen with the status, risk score and the reason for every check. After each session the per-frame "
      "numbers are saved as CSV and a four-panel matplotlib chart is saved as PNG. The command "
      "main.py --stats uses pandas to summarise all sessions in the audit log.")
    figure("screenshots/ui_2_challenge.png", "Screen during a challenge (photo-attack test video using a public-domain portrait).", width=4.6)
    figure("screenshots/ui_3_result_failed.png", "Result screen for the photo attack: the photo cannot open its mouth.", width=4.6)
    h2("7.7 Tamper-Evident Audit Log and Lockout")
    figure("diagrams/05_audit_chain.png", "Each log entry is bound to the previous one with HMAC-SHA256.")
    code('message = prev_mac + "|" + "|".join(str(row[c]) for c in DATA_COLUMNS)\n'
         'mac = hmac.new(key, message.encode("utf-8"), hashlib.sha256).hexdigest()')
    p("A 256-bit random key is created on first use and stored in logs/secret.key, which is excluded from the "
      "repository. Each row stores prev_mac and its own mac. main.py --verify-log recalculates every code: an "
      "edited row is reported by number, and a deleted or reordered row breaks the link to the next row. A plain "
      "hash chain could be recalculated by an attacker after editing; HMAC needs the secret key, so it cannot.")
    p("Lockout is computed from the same log with pandas: if the three most recent attempts in the last five "
      "minutes all failed, no new session can start for 60 seconds. Because it is read from the log file, "
      "restarting the program does not reset it.")

    # 8 ----------------------------------------------------------------
    h1("8. Tasks Performed (SDLC Phases)")
    table(["Phase", "Work done", "Deliverable"], [
        ("1. Problem identification", "Studied presentation and replay attacks, EAR blink detection, head pose and video indicators; reviewed OpenCV and MediaPipe.", "Problem statement, threat list"),
        ("2. Requirements", "Kept FR-1 to FR-11 of the proposal; added security requirements (secure randomness, audit log, lockout, no image storage).", "Requirement list and traceability (Table 8)"),
        ("3. Feasibility and planning", "Confirmed that MediaPipe 1.5 and OpenCV 5.1 run on Python 3.14; measured 15 ms per frame.", "Working environment, requirements.txt"),
        ("4. Analysis and design", "Architecture, session state machine, data dictionaries, decision rules, threat model, ER / DFD / use-case diagrams.", "Diagrams in docs/diagrams"),
        ("5. Environment and proofs of concept", "Virtual environment; landmark proof of concept; tools/camera_check.py.", "Proof-of-concept numbers"),
        ("6. Implementation and integration", "Six modules, session state machine, audit log, recorded-video mode.", "Source code (liveguard/, main.py)"),
        ("7. Testing", "31 automatic tests; simulated photo, frozen, spliced and replay attacks; log tampering; lockout.", "tests/, results in Section 9"),
        ("8. Evaluation and documentation", "Measured simulated acceptance rates, fixed defects found, wrote README and this report.", "Report, defect log"),
    ], [1.5, 3.3, 1.5], "Work done in each SDLC phase")

    # 9 ----------------------------------------------------------------
    h1("9. Testing and Results")
    h2("9.1 Test method")
    p("A webcam and a blinking person are not available inside an automatic test. Two techniques make the system "
      "testable anyway. (1) **Recorded-video mode**: main.py --video runs a full session on a file; four small "
      "attack videos are generated from a public-domain portrait (still photo, hand-held photo with camera "
      "noise, spliced clip, empty scene). (2) **Simulated user**: a replacement face tracker produces landmark "
      "points with exactly the eye, mouth and head values we choose, while session, liveness, video analysis and "
      "risk are the real code. This allows genuine and attacking behaviour to be repeated hundreds of times.")
    h2("9.2 Requirement traceability")
    table(["Requirement", "Implemented in", "Test"], [
        ("FR-1 request webcam access", "input_module.open_camera", "T-01, T-02"),
        ("FR-2 capture frames", "input_module.read_frame", "T-01"),
        ("FR-3 detect a face", "face_tracker.FaceTracker", "T-03, T-04"),
        ("FR-4 track the face", "FaceTracker (VIDEO mode), lost_frames", "T-03, T-08"),
        ("FR-5 random challenge", "liveness.generate_challenges", "S-09"),
        ("FR-6 clear instructions", "ui.draw_session", "manual"),
        ("FR-7 evaluate within time limit", "liveness.ChallengeEvaluator", "T-05, T-06, T-07, S-04"),
        ("FR-8 basic video analysis", "video_analysis.VideoAnalyzer", "T-09, S-01, S-03, U-04"),
        ("FR-9 combine outputs", "risk.assess", "T-10, U-05"),
        ("FR-10 status and explanation", "risk.assess, ui.draw_result", "T-10"),
        ("FR-11 handle errors", "open_camera, session (no face, lost, dark)", "T-02, T-04, T-08"),
    ], [2.1, 2.7, 1.5], "Functional requirements, implementation and tests")
    h2("9.3 Automatic test results")
    p("Command: python -m pytest -v. Result on the development computer (Intel Core i7-1355U, 8 GB RAM, "
      "Windows 11): **31 passed, 0 failed**, in about 80 seconds.")
    table(["ID", "Scenario", "Expected", "Result"], [
        ("T-01", "Video source opens", "Frames of width 640 are delivered", "Pass"),
        ("T-02", "Camera not available / file missing", "Clear message, no crash", "Pass"),
        ("T-03", "Face visible", "Detected and tracked in every frame", "Pass"),
        ("T-04", "No face visible", "Reported; session not passed", "Pass"),
        ("T-05", "Correct blink challenge", "Passed within the time limit", "Pass"),
        ("T-06", "Incomplete challenge", "Fails with 'Time limit exceeded'", "Pass"),
        ("T-07", "Head turn left / right", "Evaluated and recorded", "Pass"),
        ("T-08", "Face tracking lost", "Session ends safely as FAILED", "Pass"),
        ("T-09", "Video analysis completes", "Seven indicators in the agreed format", "Pass"),
        ("T-10", "Combined decision, genuine user", "PASSED, low risk", "Pass"),
        ("S-01", "Still photo as video", "FAILED, frozen frames flagged", "Pass"),
        ("S-02", "Hand-held photo with noise", "FAILED by challenge (cannot act)", "Pass"),
        ("S-03", "Spliced video", "Scene cut flagged, FAILED", "Pass"),
        ("S-04", "Head turned the wrong way", "Challenge fails immediately", "Pass"),
        ("S-05", "Replay of a constantly moving person", "Never passes (10 sessions)", "Pass"),
        ("S-06", "Photo tilted to imitate a blink", "0 blinks counted", "Pass"),
        ("S-07", "Second face while challenges pass", "FAILED (strong indicator)", "Pass"),
        ("S-08", "Frozen feed while challenges pass", "FAILED (strong indicator)", "Pass"),
        ("S-09", "Challenge randomness", "No repeats; many different sequences; unique session ids", "Pass"),
        ("S-10", "Audit log edited / row deleted", "Tampering detected with row number", "Pass"),
        ("S-11", "Three failures in a row", "Lockout starts, then expires", "Pass"),
        ("S-12", "Privacy", "No image or video file written", "Pass"),
        ("S-13", "Calibration with moving / turned head", "Baseline rejected", "Pass"),
        ("S-14", "Blink already in progress at start", "Not counted", "Pass"),
        ("U-01..06", "Geometry, baseline, long eye closure, frame measures, risk rules, statistics", "Exact expected values", "Pass"),
    ], [0.7, 2.3, 2.5, 0.8], "Test cases and results", size=9)
    h2("9.4 Experiment: can a flat photo imitate the actions?")
    p("The test portrait was rotated in 3-D with a perspective transform, as if a printed photo were tilted or "
      "turned in front of the camera, and measured with the real landmark model.")
    table(["Rotation of the photo", "EAR (blink threshold 0.200)", "Yaw ratio (turn needs +/-0.13)", "Face shape"], [
        ("0 degrees", "0.278", "0.513", "1.095"),
        ("Tilted back 30 degrees", "0.263", "0.520", "0.984"),
        ("Tilted back 50 degrees", "0.215", "0.518", "0.870"),
        ("Tilted back 60 degrees", "face no longer detected", "-", "-"),
        ("Turned sideways 30 degrees", "0.319", "0.500", "1.204"),
        ("Turned sideways 50 degrees", "0.432", "0.498", "1.481"),
    ], [1.9, 1.6, 1.7, 1.1], "Measurements on a rotated flat photo")
    p("Result: turning a flat photo does not move the yaw ratio at all (0.498 to 0.520), because a photo has no "
      "nose depth - the head-turn challenge therefore works as a simple depth test. Tilting the photo lowers EAR "
      "but never below the blink threshold before the face is lost, and the face shape drops to 79 % of normal, "
      "which the photo-tilt guard (88 % limit) would reject in any case.")
    h2("9.5 Experiment: simulated acceptance rates")
    table(["Simulated behaviour", "Sessions", "Passed", "Meaning"], [
        ("Genuine user (does every action)", "160", "160 (100 %)", "No false rejection in simulation"),
        ("Still (photo-like)", "50", "0", "No false acceptance"),
        ("Turns the opposite way", "50", "0", "No false acceptance"),
        ("Replay: person who blinks, opens the mouth and shakes the head all the time - before the fix", "400", "11 (2.75 %)", "False acceptance found (defect D-02)"),
        ("Same replay - after the fix", "300", "0", "Defect closed"),
    ], [2.9, 0.8, 1.1, 1.5], "Simulated acceptance (the simulated user is idealised, so these are not real-world rates)")
    p("These numbers come from a simulator, so they show that the logic is correct, not how the system behaves "
      "with real faces, lighting and cameras. Real-world false-rejection figures must be collected with the "
      "live trial sheet in Appendix B.")
    h2("9.6 Performance")
    p("Face tracking, measurement and video analysis together take about 15 ms per frame on the development "
      "laptop, so processing is not the bottleneck; the frame rate is limited by the webcam (15 to 30 frames per "
      "second, lower in poor light).")
    h2("9.7 Sample outputs")
    figure("screenshots/chart_photo_attack.png", "Session chart of the hand-held photo attack: EAR, yaw and MAR stay flat, so the challenge times out.")
    figure("screenshots/chart_genuine_user.png", "Session chart of a simulated genuine user: blink dips, a head turn and a mouth opening occur inside the shaded challenge periods.")
    figure("screenshots/ui_4_result_passed.png", "Result screen for a passed session.", width=4.6)
    figure("screenshots/statistics.png", "Statistics over logged sessions (main.py --stats).")

    # 10 ---------------------------------------------------------------
    h1("10. Defect Log")
    table(["ID", "Defect found", "Cause", "Correction"], [
        ("D-01", "Screen-pattern indicator flagged every video, including clean ones.", "Natural images have more energy at low frequency, so 'highest peak / median' was always large.", "Each ring of the spectrum is divided by its own mean and the axes are skipped; limit set from measurements (natural about 4, pattern above 8)."),
        ("D-02", "Simulated replay of a constantly moving person passed 11 of 400 sessions.", "Calibration accepted a moving head, which shifted the 'centre' in the attacker's favour.", "Calibration must be still, centred and mouth closed; otherwise it is repeated, then the session fails. Re-test: 0 of 300."),
        ("D-03", "A blink already in progress when the challenge began was counted.", "The blink counter did not require the eyes to be open first.", "A blink must start from open eyes after the request."),
        ("D-04", "A fast blink could be missed at 15 frames per second.", "Two closed frames were required.", "One closed frame is enough; long closures (over 0.8 s) are still rejected."),
        ("D-05", "Covered or dark camera gave an unhelpful 'no face' message.", "Brightness was not checked.", "Warning 'Image too dark - add light or uncover the camera'."),
        ("D-06", "import cv2 failed after installation.", "opencv-python and opencv-contrib-python were both installed.", "Only opencv-contrib-python is listed in requirements.txt."),
    ], [0.5, 1.8, 1.9, 2.1], "Defects found during testing and how they were corrected", size=9)

    # 11 ---------------------------------------------------------------
    h1("11. Limitations, Real-World Use and Future Work")
    h2("11.1 Limitations")
    bullets(["Thresholds were tuned on limited conditions. Poor light, strong reflections on glasses or a very low frame rate can cause false rejections.",
             "The challenge space is small: 24 orders x 2 blink counts = 48 combinations. The random delays, wrong-action rules and lockout reduce the value of guessing, but a larger action set would be stronger.",
             "The passive indicators are simple. A high-quality real-time deepfake, a 3-D mask or a very good screen replay may not be flagged.",
             "The software trusts the camera. A virtual camera that injects an interactive deepfake is outside the prototype's reach.",
             "LiveGuard proves liveness, not identity. It does not compare the face with an identity document.",
             "The audit chain detects edits and deletions inside the log but not removal of the newest rows, and the key is stored on the same computer.",
             "The risk score is rule-based and has not been validated on a labelled data set."])
    h2("11.2 Where it could be used")
    p("As a liveness gate in front of another check: marking attendance in online classes, starting an online "
      "exam, opening a kiosk session, or as the first step of a mobile-wallet or bank account opening flow before "
      "the face is compared with the identity card. In each case LiveGuard would be one layer among several.")
    h2("11.3 Future work")
    bullets(["Add face matching against an enrolled photo so that liveness and identity are checked together.",
             "More challenge types (nod, smile, follow a moving dot, read random digits aloud).",
             "Screen-flash challenge: change the screen colour and check that the reflection on the face changes.",
             "Run the decision on a server and sign the result, so a modified client cannot fake a pass.",
             "Keep the log key in a protected store and anchor the latest log code elsewhere to detect truncation.",
             "Evaluate against a public anti-spoofing data set and report APCER / BPCER as defined in ISO/IEC 30107-3."])

    # 12 ---------------------------------------------------------------
    h1("12. How to Run the Project")
    code("python -m venv .venv\n"
         ".\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt\n\n"
         ".\\.venv\\Scripts\\python.exe main.py                    # live verification (webcam)\n"
         ".\\.venv\\Scripts\\python.exe main.py --video clip.mp4   # recorded video (replay test)\n"
         ".\\.venv\\Scripts\\python.exe main.py --verify-log       # audit-log integrity check\n"
         ".\\.venv\\Scripts\\python.exe main.py --stats            # statistics of all sessions\n"
         ".\\.venv\\Scripts\\python.exe tools\\camera_check.py      # camera and lighting check\n"
         ".\\.venv\\Scripts\\python.exe -m pytest -v               # automatic tests")
    p("Keys in the window: SPACE start, R retry, V verify the audit log, Q quit.")
    table(["Path", "Content"], [
        ("main.py", "Program entry: live mode, video mode, log verification, statistics"),
        ("liveguard/", "The six modules, session state machine, audit log and config.py"),
        ("models/face_landmarker.task", "Pre-trained MediaPipe face-landmark model"),
        ("tests/", "Automatic tests, attack-video generator, simulated user"),
        ("tools/", "Camera check and report-figure generator"),
        ("docs/", "This report, diagrams (PNG and draw.io) and screenshots"),
        ("logs/, reports/", "Created at run time; excluded from GitHub (contain the secret key and local data)"),
    ], [2.2, 4.1], "Repository structure")

    # 13 ---------------------------------------------------------------
    h1("13. Conclusion")
    p("The project delivers a complete, working prototype of challenge-based liveness verification with passive "
      "video analysis and a transparent risk decision, as proposed. Treating the prototype as a security system "
      "- and attacking it in tests - led to concrete improvements: wrong-action rules, a stillness check during "
      "calibration, a photo-tilt guard, a tamper-evident audit log, lockout and strict data minimisation. The "
      "experiments show that a flat photo cannot answer the challenges and that the simulated replay attack, "
      "which first succeeded in 2.75 % of sessions, no longer succeeds after the correction. The limitations are "
      "stated openly: the system is a teaching prototype, one layer of defence, and not a replacement for a "
      "certified identity-verification product.")

    h1("References")
    bullets(["T. Soukupova and J. Cech, \"Real-Time Eye Blink Detection using Facial Landmarks\", Computer Vision Winter Workshop, 2016 (Eye Aspect Ratio).",
             "ISO/IEC 30107-1 and 30107-3, Biometric presentation attack detection - framework, testing and reporting.",
             "NIST SP 800-63B, Digital Identity Guidelines - Authentication and Lifecycle Management.",
             "H. Krawczyk, M. Bellare and R. Canetti, RFC 2104: HMAC - Keyed-Hashing for Message Authentication, 1997.",
             "Google MediaPipe documentation, Face Landmarker task.",
             "OpenCV, NumPy, pandas and matplotlib official documentation.",
             "Python documentation: secrets, hmac and hashlib modules."], style="List Number")

    # appendix A ---------------------------------------------------------
    h1("Appendix A. Thresholds (config.py)")
    table(["Setting", "Value", "Meaning"], [
        ("FRAME_WIDTH", "640", "Frames are resized to this width"),
        ("NUM_CHALLENGES", "3", "Challenges per session"),
        ("CHALLENGE_TIME_LIMIT", "7 s", "Time allowed per challenge"),
        ("CALIBRATION_SECONDS / MAX_TRIES", "2 s / 3", "Baseline measurement"),
        ("CALIB_MAX_YAW_SPREAD / OFF_CENTER", "0.06 / 0.12", "Stillness and centring during calibration"),
        ("RANDOM_DELAY_RANGE", "0.6 - 1.8 s", "Random pause before each challenge"),
        ("EAR_CLOSED_FACTOR", "0.72", "Eye closed if EAR < baseline x 0.72"),
        ("BLINK_MAX_SECONDS", "0.8 s", "Longer closure is not a blink"),
        ("BLINK_FACE_SHAPE_MIN", "0.88", "Photo-tilt guard"),
        ("TURN_THRESHOLD / CENTER_TOLERANCE", "0.13 / 0.06", "Head turned / head centred"),
        ("MAR_OPEN_THRESHOLD", "0.35", "Mouth open"),
        ("HOLD_FRAMES", "3", "Frames a pose must be held"),
        ("TRACKING_LOST_TIMEOUT", "2 s", "Face missing this long ends the session"),
        ("FROZEN_DIFF / FROZEN_RATIO_LIMIT", "0.15 / 30 %", "Frozen-frame indicator"),
        ("CUT_DIFF / JUMP_FACE_WIDTHS", "45 / 0.6", "Scene cut / face jump"),
        ("SHARPNESS_MIN, MOIRE_PEAK_LIMIT, GLARE_RATIO_LIMIT", "20, 7, 8 %", "Frame-level indicators"),
        ("RISK_REVIEW_SCORE / RISK_FAIL_SCORE", "25 / 60", "Manual review / fail"),
        ("MAX_FAILED_ATTEMPTS / LOCKOUT_SECONDS", "3 / 60 s", "Lockout"),
    ], [2.9, 1.0, 2.4], "Main settings", size=9, spacer=False)

    # appendix B ---------------------------------------------------------
    doc.add_heading("Appendix B. Live Trial Sheet", level=1).paragraph_format.page_break_before = True
    p("Record of trials with real people and a real webcam. Each row is one session; the status and risk score "
      "are copied from the result screen or from main.py --stats. Suggested set: each team member three times "
      "in good light, once in poor light, once with glasses; then the attack trials.")
    rows = [("G-%d" % n, "Genuine user", "", "", "", "") for n in range(1, 7)]
    rows += [("A-1", "Printed photo", "", "", "", ""), ("A-2", "Photo on a phone screen", "", "", "", ""),
             ("A-3", "Video replayed on a phone", "", "", "", ""), ("A-4", "Second person enters the picture", "", "", "", ""),
             ("A-5", "Camera covered", "", "", "", "")]
    table(["Trial", "Scenario", "Conditions (light, glasses)", "Status", "Risk", "Correct?"], rows,
          [0.6, 1.9, 1.6, 1.0, 0.5, 0.7], "Live trials (to be completed by the team)", size=9)


setup()
cover()
contents()
body()
doc.save(OUT)
print("saved", OUT, "| figures:", figure_number[0], "| tables:", table_number[0])
