"""
Builds the presentation  docs/LiveGuard_Presentation.pptx  with python-pptx.

Run (needs:  pip install python-pptx):
    python docs/build_slides.py

Every slide also has speaker notes (View > Notes in PowerPoint).
"""

import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "LiveGuard_Presentation.pptx")

TEAM = "Zenab Noor (BSAI51S25R001)   |   Saba Maryam (BSAI51S25R005)   |   Shahzeen Fatima (BSAI51S25R009)"
COURSE = "Information Security  |  BS Artificial Intelligence, 4th Semester  |  University of Sargodha"
INSTRUCTOR = "Submitted to: Sir Farooq"

NAVY = RGBColor(0x17, 0x32, 0x4D)
TEAL = RGBColor(0x1F, 0x6F, 0x8B)
INK = RGBColor(0x22, 0x2B, 0x36)
GREY = RGBColor(0x5B, 0x6B, 0x7A)
TINT = RGBColor(0xEE, 0xF3, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xB8, 0x3B, 0x3B)
RED_TINT = RGBColor(0xFB, 0xEC, 0xEC)
GREEN = RGBColor(0x2E, 0x7D, 0x4F)
GREEN_TINT = RGBColor(0xE8, 0xF4, 0xEC)
AMBER = RGBColor(0xB0, 0x7A, 0x12)
AMBER_TINT = RGBColor(0xFD, 0xF3, 0xDC)
ICE = RGBColor(0xC9, 0xDD, 0xEA)

HEAD_FONT = "Cambria"
BODY_FONT = "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
TITLE_ONLY = prs.slide_layouts[5]


# ---------------------------------------------------------------- helpers
def new_slide(title, notes, dark=False):
    slide = prs.slides.add_slide(TITLE_ONLY)
    if dark:
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = NAVY
    holder = slide.shapes.title
    holder.left, holder.top, holder.width, holder.height = Inches(0.6), Inches(0.4), Inches(12.1), Inches(0.9)
    frame = holder.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    frame.margin_left = frame.margin_right = 0
    paragraph = frame.paragraphs[0]
    paragraph.alignment = PP_ALIGN.LEFT
    run = paragraph.add_run()
    run.text = title
    run.font.name, run.font.size, run.font.bold = HEAD_FONT, Pt(32), True
    run.font.color.rgb = WHITE if dark else NAVY
    slide.notes_slide.notes_text_frame.text = notes
    return slide


def text(slide, x, y, w, h, paragraphs, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT, margin=0.0):
    """paragraphs = list of (text, size, bold, colour) or (text, size, bold, colour, space_after_pt)."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = Inches(margin)
    frame.margin_top = frame.margin_bottom = Inches(margin)
    for index, item in enumerate(paragraphs):
        words, size, bold, colour = item[:4]
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.space_after = Pt(item[4] if len(item) > 4 else 6)
        run = paragraph.add_run()
        run.text = words
        run.font.name = HEAD_FONT if size >= 28 else BODY_FONT
        run.font.size, run.font.bold = Pt(size), bold
        run.font.color.rgb = colour
    return box


def card(slide, x, y, w, h, fill=TINT):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.adjustments[0] = 0.08
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def badge(slide, x, y, label, fill=TEAL, size=0.5, colour=WHITE):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(size), Inches(size))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    frame = shape.text_frame
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    paragraph = frame.paragraphs[0]
    paragraph.alignment = PP_ALIGN.CENTER
    run = paragraph.add_run()
    run.text = label
    run.font.name, run.font.size, run.font.bold = BODY_FONT, Pt(16), True
    run.font.color.rgb = colour
    return shape


def picture(slide, relative_path, x, y, w, h):
    """Place a picture inside the box (x, y, w, h) keeping its proportions, centred."""
    path = os.path.join(HERE, relative_path)
    with Image.open(path) as image:
        ratio = image.width / image.height
    if w / h > ratio:
        new_h, new_w = h, h * ratio
    else:
        new_w, new_h = w, w / ratio
    shape = slide.shapes.add_picture(path, Inches(x + (w - new_w) / 2), Inches(y + (h - new_h) / 2),
                                     Inches(new_w), Inches(new_h))
    shape.name = os.path.basename(relative_path)
    return shape


def arrow(slide, x, y, w=0.5, h=0.4):
    shape = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = ICE
    shape.line.fill.background()
    shape.shadow.inherit = False


def stat(slide, x, y, w, number, label, colour=TEAL):
    card(slide, x, y, w, 1.75)
    text(slide, x + 0.2, y + 0.12, w - 0.4, 0.9, [(number, 40, True, colour, 0)], anchor=MSO_ANCHOR.MIDDLE)
    text(slide, x + 0.2, y + 1.02, w - 0.4, 0.65, [(label, 14, False, INK, 0)])


# ------------------------------------------------------------------ slides
# 1 ---------------------------------------------------------------- title
slide = new_slide("LiveGuard", "Introduce the team and the one-line idea: a face check that also proves "
                  "the person is alive and present, and that protects its own records.", dark=True)
slide.shapes.title.top = Inches(1.9)
slide.shapes.title.text_frame.paragraphs[0].runs[0].font.size = Pt(60)
text(slide, 0.6, 3.0, 11.5, 1.2, [("Liveness Detection and Video Manipulation Analysis System", 28, False, WHITE, 8),
                                  ("Challenge-response verification, passive video analysis, tamper-evident audit log",
                                   18, False, ICE)])
text(slide, 0.6, 5.3, 12.1, 1.4, [(TEAM, 16, True, WHITE, 6), (COURSE, 14, False, ICE, 4),
                                  (INSTRUCTOR, 14, False, ICE)])

# 2 -------------------------------------------------------------- problem
slide = new_slide("A face in front of the camera is not proof of a person",
                  "Face detection only answers 'is there a face?'. Photos and recordings also contain a face. "
                  "In biometrics this is called a presentation attack; replaying an old recording is a replay "
                  "attack. A face is not a secret - anyone's photos are online - so the check must prove liveness.")
text(slide, 0.6, 1.7, 5.6, 4.8, [
    ("Online classes, exams, wallets and banks increasingly confirm a user through the camera.", 20, False, INK, 14),
    ("But a face is not a secret. Photos and videos of almost anyone are easy to obtain.", 20, False, INK, 14),
    ("So the real question is not \"is this the right face?\" but \"is a living person here right now?\"",
     20, True, NAVY)])
attacks = [("Photo attack", "A printed photo or a phone screen is held up to the camera."),
           ("Replay attack", "A recorded video of the victim is played back."),
           ("Frozen or edited feed", "A virtual camera sends a still image, a loop or spliced clips.")]
for index, (name, words) in enumerate(attacks):
    top = 1.7 + index * 1.65
    card(slide, 6.8, top, 5.9, 1.45, RED_TINT)
    badge(slide, 7.05, top + 0.45, str(index + 1), RED)
    text(slide, 7.8, top + 0.15, 4.7, 1.2, [(name, 18, True, RED, 2), (words, 14, False, INK, 0)],
         anchor=MSO_ANCHOR.MIDDLE)

# 3 ----------------------------------------------------------------- idea
slide = new_slide("Our answer: ask for something a recording cannot know",
                  "This is a challenge-response protocol, the same idea as a server sending a random nonce. "
                  "Three of four actions are chosen in random order with a cryptographically secure generator, "
                  "after a random delay. A photo cannot act; a recording cannot predict what will be asked. "
                  "The secret is not the face - it is which action comes next.")
steps = [("Random challenge", "3 of 4 actions in random order, after a random delay: blink 2 or 3 times, "
          "turn left, turn right, open mouth."),
         ("Live response", "The user performs each action within 7 seconds. A wrong action fails immediately."),
         ("Verify and decide", "Landmark measurements judge the action; the video is checked for replay signs; "
          "rules give the result.")]
for index, (name, words) in enumerate(steps):
    left = 0.6 + index * 4.2
    card(slide, left, 1.7, 3.7, 2.5)
    badge(slide, left + 0.25, 1.9, str(index + 1))
    text(slide, left + 0.95, 1.9, 2.6, 0.5, [(name, 18, True, NAVY, 0)], anchor=MSO_ANCHOR.MIDDLE)
    text(slide, left + 0.25, 2.55, 3.2, 1.6, [(words, 14, False, INK, 0)])
    if index < 2:
        arrow(slide, left + 3.72, 2.75, 0.46, 0.4)
stat(slide, 0.6, 4.6, 3.7, "42", "possible challenge sequences (24 orders, with 2 or 3 blinks)")
stat(slide, 4.8, 4.6, 3.7, "0.6-1.8 s", "random delay before each challenge appears")
stat(slide, 9.0, 4.6, 3.7, "3 fails", "in a row lock new attempts for 60 seconds")

# 4 --------------------------------------------------------- architecture
slide = new_slide("Six modules, one job each",
                  "Walk left to right: Input gives 640-pixel frames; Face Tracking gives 478 landmarks; "
                  "Liveness measures and judges the challenges; Video Analysis looks for replay signs; "
                  "Risk Assessment decides; UI and Reporting show and save. session.py is the state machine "
                  "that connects them. Each module is one Python file, tested separately.")
picture(slide, "diagrams/01_architecture.png", 0.6, 1.5, 12.1, 5.5)

# 5 --------------------------------------------------------- measurements
slide = new_slide("Three ratios turn a face into numbers",
                  "All three are ratios of distances between landmarks, so they do not change when the user "
                  "sits nearer or further. EAR drops in a blink. The yaw ratio moves because the nose sticks "
                  "out - on a flat photo it stays at 0.5 however the photo is turned. Thresholds are set per "
                  "user during a 2-second calibration (72 % of that user's normal EAR).")
picture(slide, "diagrams/06_measurements.png", 0.6, 1.5, 12.1, 3.3)
facts = [("Eye Aspect Ratio", "Eye height / eye width. About 0.30 open, 0.10 closed. Blink = below the "
          "user's own threshold, then above again within 0.8 s."),
         ("Yaw ratio", "Nose position between the cheek edges. 0.5 = facing the camera. A turn must pass "
          "0.13 for three frames."),
         ("Mouth Aspect Ratio", "Lip gap / mouth width. Above 0.35 for three frames counts as open.")]
for index, (name, words) in enumerate(facts):
    left = 0.6 + index * 4.15
    card(slide, left, 5.0, 3.85, 1.75)
    text(slide, left + 0.2, 5.1, 3.45, 1.85, [(name, 16, True, NAVY, 3), (words, 14, False, INK, 0)])

# 6 ----------------------------------------------------------------- flow
slide = new_slide("One session, and the rules that stop a replay",
                  "The session is a state machine: find face, calibrate, then get-ready and challenge three "
                  "times. The rules on the right were added because we attacked our own system: a video of a "
                  "person who moves all the time passed 2.75 % of simulated sessions until calibration "
                  "required a still head.")
picture(slide, "diagrams/02_session_flow.png", 0.6, 1.5, 5.6, 5.6)
rules = [("Wrong action fails", "Turning the wrong way, or turning during a blink or mouth challenge, ends it."),
         ("Calibration must be still", "A moving or off-centre head is rejected; three tries, then fail."),
         ("A blink starts from open eyes", "Eyes already closed when the request appears do not count."),
         ("The face must stay", "Missing for more than 2 seconds ends the session, so nobody can swap in.")]
for index, (name, words) in enumerate(rules):
    top = 1.6 + index * 1.38
    card(slide, 6.7, top, 6.0, 1.2)
    badge(slide, 6.9, top + 0.35, str(index + 1))
    text(slide, 7.6, top + 0.08, 4.95, 1.05, [(name, 16, True, NAVY, 1), (words, 14, False, INK, 0)],
         anchor=MSO_ANCHOR.MIDDLE)

# 7 ------------------------------------------------------ video analysis
slide = new_slide("The video itself is also examined",
                  "Passive checks run on every frame with OpenCV and NumPy. Frozen frames and a second face "
                  "are strong evidence and fail the session on their own. A real sensor always has noise, so "
                  "identical frames mean a still image or frozen feed. The screen-pattern check uses the 2-D "
                  "Fourier transform: a pixel grid gives an isolated peak. Weak indicators only add risk points.")
indicators = [("Frozen frames", "Consecutive frames are identical", "50", RED),
              ("Second face", "Two faces in over 10 % of frames", "40", RED),
              ("Scene cut / jump", "Picture or face position jumps", "30", AMBER),
              ("Face lost", "No face in over 20 % of frames", "20", AMBER),
              ("Blurry face", "Low Laplacian variance", "15", TEAL),
              ("Screen pattern", "Isolated peak in the FFT", "15", TEAL),
              ("Glare", "Over 8 % pure-white pixels", "10", TEAL)]
for index, (name, words, weight, colour) in enumerate(indicators):
    row, column = divmod(index, 4)
    left = 0.6 + column * 3.07
    top = 1.65 + row * 2.2
    card(slide, left, top, 2.87, 1.95)
    badge(slide, left + 0.2, top + 0.2, weight, colour, size=0.62)
    text(slide, left + 0.95, top + 0.2, 1.8, 0.62, [(name, 16, True, NAVY, 0)], anchor=MSO_ANCHOR.MIDDLE)
    text(slide, left + 0.2, top + 1.0, 2.5, 0.85, [(words, 14, False, INK, 0)])
text(slide, 9.81, 3.85, 2.9, 1.95, [("The number is the risk weight.", 14, True, NAVY, 4),
                                    ("Red indicators are strong: they fail a session alone.", 14, False, INK, 0)])

# 8 ------------------------------------------------------------- decision
slide = new_slide("A decision anyone can read",
                  "Rule-based, not a black box: the first matching rule decides and every result lists its "
                  "reasons. The score is not a probability of fraud - the weights are reasoned, not learned. "
                  "Fail closed: an error, timeout or unclear result is never a pass.")
picture(slide, "diagrams/03_decision_rules.png", 0.6, 1.5, 6.6, 5.6)
outcomes = [("VERIFICATION PASSED", "All challenges done, no strong flag, score below 25.", GREEN, GREEN_TINT),
            ("MANUAL REVIEW REQUIRED", "Challenges done, but the score is 25 to 59: a human should look.",
             AMBER, AMBER_TINT),
            ("VERIFICATION FAILED", "Any failed challenge, session error, strong flag, or score of 60 or more.",
             RED, RED_TINT)]
for index, (name, words, colour, tint) in enumerate(outcomes):
    top = 1.7 + index * 1.75
    card(slide, 7.6, top, 5.1, 1.5, tint)
    text(slide, 7.85, top + 0.12, 4.6, 1.3, [(name, 18, True, colour, 3), (words, 14, False, INK, 0)],
         anchor=MSO_ANCHOR.MIDDLE)

# 9 ------------------------------------------------------- self-protection
slide = new_slide("The verifier protects itself too",
                  "This is what makes it an Information Security project rather than a computer-vision demo. "
                  "secrets instead of random because random is predictable. HMAC instead of a plain hash "
                  "because anyone can recompute a hash after editing. Each row includes the previous row's "
                  "code, so deleting or reordering rows is also detected. Demo: edit the CSV and run "
                  "main.py --verify-log.")
controls = [("Secure randomness", "Challenges come from the operating system's CSPRNG (secrets module)."),
            ("Tamper-evident log", "Every attempt is signed with HMAC-SHA256 and chained to the previous one."),
            ("Lockout", "Three failures in a row block new sessions for 60 s, even after a restart."),
            ("Data minimisation", "Only numbers are stored. No image or video is ever saved.")]
for index, (name, words) in enumerate(controls):
    left = 0.6 + index * 3.07
    card(slide, left, 1.6, 2.87, 1.85)
    text(slide, left + 0.2, 1.72, 2.5, 2.05, [(name, 16, True, NAVY, 4), (words, 14, False, INK, 0)])
picture(slide, "diagrams/05_audit_chain.png", 1.1, 3.65, 11.1, 3.5)

# 10 ------------------------------------------------------------ results
slide = new_slide("Tested by attacking it",
                  "31 automatic tests: the 10 scenarios from the proposal, 14 security tests and unit tests. "
                  "Attack videos are generated from a public-domain portrait; a simulated user lets us repeat "
                  "genuine and attacking behaviour hundreds of times. Be clear that the simulation proves the "
                  "logic - real-world accuracy comes from the live trials in Appendix B of the report.")
stat(slide, 0.6, 1.6, 2.87, "31 / 31", "automatic tests pass", GREEN)
stat(slide, 3.67, 1.6, 2.87, "2.75 %", "simulated replay passed before our fix (11 of 400)", RED)
stat(slide, 6.74, 1.6, 2.87, "0 / 300", "simulated replay passes after the fix", GREEN)
stat(slide, 9.81, 1.6, 2.87, "15 ms", "processing time per frame on a laptop")
text(slide, 0.6, 3.7, 5.4, 3.4, [
    ("What the experiments showed", 18, True, NAVY, 8),
    ("A flat photo turned up to 60 degrees keeps a yaw ratio of 0.50 - it cannot pass a head turn.", 14, False, INK, 8),
    ("A tilted photo never crosses the blink threshold, and its face shape gives it away.", 14, False, INK, 8),
    ("A still image is caught by frozen frames; a spliced clip by the scene-cut check.", 14, False, INK, 8),
    ("Editing or deleting a log row is reported with its row number.", 14, False, INK, 0)])
picture(slide, "screenshots/chart_photo_attack.png", 6.3, 3.6, 6.4, 3.55)

# 11 --------------------------------------------------------------- demo
slide = new_slide("What the user sees",
                  "Left: a challenge with the instruction and time bar. Middle: the photo attack fails because "
                  "the photo cannot open its mouth. Right: a passed session with the reason for every check. "
                  "If possible, run the live demo here instead: genuine pass, phone photo, wrong direction, "
                  "lockout, then tamper with the log.")
shots = [("screenshots/ui_2_challenge.png", "Challenge with instruction and timer"),
         ("screenshots/ui_3_result_failed.png", "Photo attack: failed, with reasons"),
         ("screenshots/ui_4_result_passed.png", "Genuine session: passed")]
for index, (path, words) in enumerate(shots):
    left = 0.6 + index * 4.15
    picture(slide, path, left, 1.7, 3.85, 3.9)
    text(slide, left, 5.75, 3.85, 0.6, [(words, 14, True, NAVY, 0)], align=PP_ALIGN.CENTER)
text(slide, 0.6, 6.45, 12.1, 0.5, [("Test screens use a public-domain portrait; no real user images are stored "
                                    "or published.", 12, False, GREY, 0)], align=PP_ALIGN.CENTER)

# 12 -------------------------------------------------------- limitations
slide = new_slide("What it does not do yet, and what comes next",
                  "State the limits before being asked: small challenge space, no defence against a real-time "
                  "deepfake or 3-D mask, it proves liveness not identity, and the log key is on the same PC. "
                  "Real use: a liveness gate before another check - exam or attendance check-in, kiosks, "
                  "wallet or bank on-boarding - always as one layer.")
columns = [("Limitations", RED, RED_TINT,
            ["42 challenge sequences is a small space",
             "A real-time deepfake or 3-D mask may pass",
             "Proves liveness, not identity",
             "Log key and clock are on the same computer",
             "Thresholds tuned on few lighting conditions"]),
           ("Future work", GREEN, GREEN_TINT,
            ["Face matching against an enrolled photo",
             "More actions and a screen-flash reflection check",
             "Decision and log on a server, signed results",
             "Evaluation on a public anti-spoofing data set",
             "Alternative challenges for accessibility"])]
for index, (name, colour, tint, items) in enumerate(columns):
    left = 0.6 + index * 6.25
    card(slide, left, 1.6, 5.85, 5.3, tint)
    text(slide, left + 0.35, 1.8, 5.2, 0.6, [(name, 22, True, colour, 0)])
    for row, words in enumerate(items):
        top = 2.6 + row * 0.82
        badge(slide, left + 0.35, top + 0.06, str(row + 1), colour, size=0.42)
        text(slide, left + 1.0, top, 4.6, 0.55, [(words, 16, False, INK, 0)], anchor=MSO_ANCHOR.MIDDLE)

# 13 ------------------------------------------------------------- closing
slide = new_slide("Thank you", "Invite questions. Offer to open any module, change a threshold in config.py, "
                  "or run the tamper demo.", dark=True)
slide.shapes.title.top = Inches(2.2)
slide.shapes.title.text_frame.paragraphs[0].runs[0].font.size = Pt(54)
text(slide, 0.6, 3.3, 12.1, 2.2, [
    ("The secret is not the face - it is which action will be asked next.", 24, False, WHITE, 16),
    ("Questions, a code walkthrough or a live change: we are ready.", 18, False, ICE, 16),
    ("Source code, report and diagrams: GitHub repository (link shared in the class group)", 14, False, ICE)])

prs.save(OUT)
print("saved", OUT, "| slides:", len(prs.slides))
