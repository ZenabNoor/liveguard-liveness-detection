"""
Draws the project diagrams with matplotlib and saves them as PNG files in
docs/diagrams/.          Run:  python docs/diagrams/make_diagrams.py

    01_architecture.png   modules and data flow
    02_session_flow.png   flowchart of one verification session
    03_decision_rules.png how the risk assessment decides
    04_threat_model.png   attacks and the control that stops each one
    05_audit_chain.png    HMAC chain of the audit log
    06_measurements.png   EAR, MAR and yaw-ratio geometry
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Ellipse

OUT = os.path.dirname(os.path.abspath(__file__))

NAVY = "#17324d"
INK = "#22303c"
MUTED = "#5b6b7a"
BLUE, PURPLE, GREEN, RED, AMBER, TEAL, GREY = (
    "#dbe9f8", "#e6defa", "#dcf2e1", "#fbdada", "#fdecc8", "#d5f0ef", "#eceff2")
EDGE = {BLUE: "#3b78b8", PURPLE: "#7557c2", GREEN: "#2f9e58", RED: "#cf4a4a",
        AMBER: "#c98a12", TEAL: "#1f8f8a", GREY: "#8090a0"}


def canvas(width, height, title, subtitle=""):
    figure, axis = plt.subplots(figsize=(width, height))
    axis.set_xlim(0, width * 10)
    axis.set_ylim(0, height * 10)
    axis.axis("off")
    axis.text(width * 5, height * 10 - 4, title, ha="center", va="top",
              fontsize=17, fontweight="bold", color=NAVY)
    if subtitle:
        axis.text(width * 5, height * 10 - 10, subtitle, ha="center", va="top",
                  fontsize=10.5, color=MUTED)
    return figure, axis


def box(axis, x, y, w, h, title, lines=(), colour=BLUE, title_size=10.5, line_size=8.6):
    """Rounded box. (x, y) is the bottom-left corner. Returns the centre."""
    axis.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2",
                                  facecolor=colour, edgecolor=EDGE.get(colour, INK), linewidth=1.4))
    if lines:
        axis.text(x + w / 2, y + h - 2.6, title, ha="center", va="top",
                  fontsize=title_size, fontweight="bold", color=INK)
        axis.text(x + w / 2, y + h - 6.6, "\n".join(lines), ha="center", va="top",
                  fontsize=line_size, color=INK, linespacing=1.45)
    else:
        axis.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                  fontsize=title_size, fontweight="bold", color=INK, linespacing=1.35)
    return x + w / 2, y + h / 2


def diamond(axis, cx, cy, w, h, text, colour=AMBER):
    axis.add_patch(Polygon([(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)],
                           facecolor=colour, edgecolor=EDGE.get(colour, INK), linewidth=1.4))
    axis.text(cx, cy, text, ha="center", va="center", fontsize=8.8, color=INK, linespacing=1.3)


def arrow(axis, start, end, label="", colour=INK, style="-", label_offset=(0, 1.6), size=8, rad=0.0):
    axis.annotate("", xy=end, xytext=start,
                  arrowprops=dict(arrowstyle="-|>", color=colour, linewidth=1.4, linestyle=style,
                                  shrinkA=0, shrinkB=0, mutation_scale=13,
                                  connectionstyle="arc3,rad=%s" % rad))
    if label:
        axis.text((start[0] + end[0]) / 2 + label_offset[0], (start[1] + end[1]) / 2 + label_offset[1],
                  label, ha="center", va="center", fontsize=size, color=MUTED,
                  bbox=dict(facecolor="white", edgecolor="none", pad=0.8, alpha=0.9))


def save(figure, name):
    path = os.path.join(OUT, name)
    figure.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(figure)
    print("saved", path)


# ---------------------------------------------------------------------------
def polyline(axis, points, label="", label_at=None):
    """Arrow made of straight pieces (used to route around other boxes)."""
    xs, ys = zip(*points[:-1])
    axis.plot(xs, ys, color=INK, linewidth=1.4, solid_capstyle="round")
    arrow(axis, points[-2], points[-1])
    if label and label_at:
        axis.text(label_at[0], label_at[1], label, ha="center", va="center", fontsize=8, color=MUTED,
                  bbox=dict(facecolor="white", edgecolor="none", pad=0.8, alpha=0.9))


def architecture():
    figure, axis = canvas(15, 8, "LiveGuard - System Architecture", "Six modules. Arrows show what each one passes on.")
    box(axis, 2, 47, 16, 14, "User", colour=GREY, title_size=13)
    box(axis, 28, 45, 30, 18, "1. Input", ["reads the webcam", "or a video file"], BLUE, 13, 11)
    box(axis, 70, 45, 30, 18, "2. Face Detection", ["finds the face and", "its landmark points"], PURPLE, 13, 11)
    box(axis, 112, 45, 34, 18, "3. Liveness Check", ["random challenges:", "blink, turn, open mouth"], GREEN, 13, 11)
    box(axis, 70, 14, 30, 18, "4. Video Analysis", ["looks for signs", "of faking"], RED, 13, 11)
    box(axis, 112, 14, 34, 18, "5. Risk Assessment", ["passed, failed or", "manual review"], AMBER, 13, 11)
    box(axis, 28, 14, 30, 18, "6. Screen, Reports", ["instructions, result,", "chart, audit log"], TEAL, 13, 11)
    arrow(axis, (18, 54), (28, 54), "face", label_offset=(0, 2.4), size=10)
    arrow(axis, (58, 54), (70, 54), "frames", label_offset=(0, 2.4), size=10)
    arrow(axis, (100, 54), (112, 54), "points", label_offset=(0, 2.4), size=10)
    arrow(axis, (85, 45), (85, 32), "frames, face", size=10, label_offset=(0, 0))
    arrow(axis, (129, 45), (129, 32), "challenge results", size=10, label_offset=(0, 0))
    arrow(axis, (100, 23), (112, 23), "signs", label_offset=(0, 2.4), size=10)
    polyline(axis, [(129, 14), (129, 7), (43, 7), (43, 14)])
    axis.text(86, 7, "result and reasons", ha="center", va="center", fontsize=10, color=MUTED,
              bbox=dict(facecolor="white", edgecolor="none", pad=0.8))
    arrow(axis, (28, 26), (10, 47), "instructions,\nresult", label_offset=(-6, 0), size=10)
    save(figure, "01_architecture.png")


def session_flow():
    figure, axis = canvas(10, 12.4, "Flow of One Session")
    cx = 38

    def step(y, text, colour=BLUE, h=8, w=42):
        box(axis, cx - w / 2, y, w, h, text, colour=colour, title_size=11)

    step(106, "User presses SPACE", GREY, h=6)
    diamond(axis, cx, 94, 38, 12, "Locked after\n3 failures?")
    step(76, "Find the face", BLUE)
    step(63, "Calibrate (2 seconds)\nlearn the user's normal face", PURPLE)
    step(50, "Show a random challenge\n(7 seconds)", GREEN)
    diamond(axis, cx, 38, 38, 12, "Done correctly\nin time?")
    diamond(axis, cx, 22, 38, 12, "All 3 done?")
    step(4, "Check the video and\ndecide the result", AMBER)
    step(-9, "Save in the audit log", GREY, h=6)
    for a, b in [(106, 100), (88, 84), (76, 71), (63, 58), (50, 44), (32, 28), (16, 12), (4, -3)]:
        arrow(axis, (cx, a), (cx, b))
    for y, text in ((86, "no"), (30, "yes"), (14, "yes")):
        axis.text(cx + 2, y, text, fontsize=10, va="center", color=MUTED)

    box(axis, 72, 90, 24, 8, "Wait 60 seconds", colour=RED, title_size=10.5)
    arrow(axis, (57, 94), (72, 94), "yes", size=10)
    box(axis, 72, 34, 24, 8, "Session fails", colour=RED, title_size=10.5)
    arrow(axis, (57, 38), (72, 38), "no", size=10)
    polyline(axis, [(84, 34), (84, 8), (59, 8)])
    box(axis, 72, 63, 24, 8, "No face, or face lost", colour=RED, title_size=9.5)
    arrow(axis, (59, 78), (72, 69))
    arrow(axis, (84, 63), (84, 42))
    axis.plot([19, 8, 8], [22, 22, 54], color=INK, linewidth=1.4)
    arrow(axis, (8, 54), (17, 54))
    axis.text(8, 38, "no, next\nchallenge", fontsize=10, color=MUTED, ha="center", va="center",
              bbox=dict(facecolor="white", edgecolor="none", pad=0.8))
    axis.set_ylim(-11, 124)
    save(figure, "02_session_flow.png")


def decision_rules():
    figure, axis = canvas(12, 9.4, "Risk Assessment - Decision Rules",
                          "The rules are checked from top to bottom. The first rule that matches decides.")
    rows = [
        ("Rule 1", "Session error?\n(no face, tracking lost, camera stopped)", "FAILED", RED),
        ("Rule 2", "Any challenge failed, timed out\nor not attempted?", "FAILED", RED),
        ("Rule 3", "Strong warning sign?\n(frozen picture, second face)", "FAILED", RED),
        ("Rule 4", "Risk score >= 60 ?", "FAILED", RED),
        ("Rule 5", "Risk score >= 25 ?", "MANUAL REVIEW", AMBER),
        ("Rule 6", "Otherwise", "PASSED", GREEN),
    ]
    y = 70
    for number, (name, question, result, colour) in enumerate(rows):
        box(axis, 4, y, 13, 9, name, colour=GREY, title_size=9.5)
        box(axis, 20, y, 48, 9, question, colour=BLUE, title_size=9.2)
        box(axis, 78, y, 26, 9, result, colour=colour, title_size=10)
        arrow(axis, (68, y + 4.5), (78, y + 4.5), "yes" if number < 5 else "")
        if number < 5:
            arrow(axis, (44, y), (44, y - 3), "no", label_offset=(3.4, 0))
        y -= 12
    axis.text(60, 4, "Risk score = 60 if the challenges failed  +  points for every warning sign in the video "
              "(frozen 50, second face 40, cut 30,\nface lost 20, blur 15, moire 15, glare 10), capped at 100.  "
              "It is a rule-based score, not a probability.", ha="center", va="center", fontsize=8.8, color=MUTED)
    axis.set_ylim(0, 94)
    save(figure, "03_decision_rules.png")


def threat_model():
    figure, axis = canvas(15, 8.6, "Attacks and How LiveGuard Stops Them")
    rows = [
        ("Showing a photo", "A photo cannot blink, turn or open its mouth", "Random challenges"),
        ("Frozen camera picture", "A real camera picture always changes a little", "Frozen-frame check"),
        ("Playing a recorded video", "It was recorded before the challenge was given", "Random challenges"),
        ("Edited video", "The picture jumps suddenly at a cut", "Scene-cut check"),
        ("Changing the person", "The face is lost, or two faces are seen", "Face tracking"),
        ("Trying again and again", "Three failures lock the system for 60 seconds", "Lockout"),
        ("Changing the log", "The code of the changed row no longer matches", "HMAC audit log"),
    ]
    for x, text in ((23, "Attack"), (76, "Why it does not work"), (129, "What stops it")):
        axis.text(x, 75, text, ha="center", fontsize=14, fontweight="bold", color=NAVY)
    y = 63
    for attack, why, control in rows:
        box(axis, 4, y, 38, 7.6, attack, colour=RED, title_size=11.5)
        box(axis, 48, y, 56, 7.6, why, colour=GREY, title_size=10.5)
        box(axis, 110, y, 38, 7.6, control, colour=GREEN, title_size=11.5)
        arrow(axis, (42, y + 3.8), (48, y + 3.8))
        arrow(axis, (104, y + 3.8), (110, y + 3.8))
        y -= 9.4
    axis.text(75, 1.5, "Not covered: advanced live deepfakes, 3-D masks and checking who the person is.",
              ha="center", fontsize=11, color=MUTED)
    save(figure, "04_threat_model.png")


def audit_chain():
    figure, axis = canvas(14, 6.4, "Audit Log Chain (HMAC-SHA256)",
                          "Each code (mac) is made from the secret key, the code before it and the data in the row.")
    x = 6
    for number in (1, 2, 3):
        box(axis, x, 22, 36, 24, "Entry %d" % number,
            ["time, session id, status,", "risk score, challenges, flags", "",
             "prev_mac = %s" % ("000...0" if number == 1 else "mac of entry %d" % (number - 1)),
             "mac = HMAC(key, prev_mac + data)"], BLUE, line_size=8.2)
        if number < 3:
            arrow(axis, (x + 36, 34), (x + 46, 34), "mac", label_offset=(0, 2.4))
        x += 46
    box(axis, 6, 4, 36, 10, "secret.key (256-bit random)\nkept out of the repository", colour=AMBER, title_size=8.6)
    for target in (24, 70, 116):
        arrow(axis, (24, 14), (target, 22), colour=EDGE[AMBER], style="--", rad=0.0)
    box(axis, 52, 4, 82, 10, "Changed row: its code is wrong.\n"
        "Deleted row: the next row does not match.\n"
        "Without the key, nobody can make a correct code.", colour=GREEN, title_size=8.2)
    axis.set_ylim(0, 64)
    save(figure, "05_audit_chain.png")


def measurements():
    figure, axes = plt.subplots(1, 3, figsize=(15, 5.2))
    figure.suptitle("How the Face Is Measured (ratios of landmark distances)", fontsize=16,
                    fontweight="bold", color=NAVY)

    # --- EAR ---------------------------------------------------------------
    axis = axes[0]
    axis.add_patch(Ellipse((0, 0), 8, 3.4, facecolor="#f4f7fa", edgecolor=INK, linewidth=1.5))
    axis.add_patch(Ellipse((0, 0), 2.6, 2.6, facecolor="#9db7d1", edgecolor=INK))
    points = {"p1": (-4, 0), "p2": (-1.5, 1.6), "p3": (1.5, 1.6), "p4": (4, 0), "p5": (1.5, -1.6), "p6": (-1.5, -1.6)}
    for name, (px, py) in points.items():
        axis.plot(px, py, "o", color="#cf4a4a", markersize=8)
        axis.text(px, py + (0.55 if py >= 0 else -0.85), name, ha="center", fontsize=11, color=INK)
    axis.plot([-1.5, -1.5], [1.6, -1.6], "--", color="#2f9e58", linewidth=1.6)
    axis.plot([1.5, 1.5], [1.6, -1.6], "--", color="#2f9e58", linewidth=1.6)
    axis.plot([-4, 4], [0, 0], "--", color="#3b78b8", linewidth=1.6)
    axis.set_title("Eye Aspect Ratio (EAR)", fontsize=12, fontweight="bold", color=INK)
    axis.text(0, -3.9, "EAR = ( |p2-p6| + |p3-p5| ) / ( 2 x |p1-p4| )\nopen eye ~0.30     closed eye ~0.10\n"
              "blink = EAR drops below 72 % of the\nuser's own normal value, then returns",
              ha="center", va="top", fontsize=10, color=INK, linespacing=1.5)
    axis.set_xlim(-6, 6); axis.set_ylim(-8.4, 3.4); axis.axis("off")

    # --- yaw ratio -----------------------------------------------------------
    axis = axes[1]
    for cx, nose, label in ((-3.4, 0.0, "facing camera\nratio = 0.50"), (3.4, -0.95, "turned left\nratio = 0.26")):
        axis.add_patch(Ellipse((cx, 0), 4, 5.2, facecolor="#f4f7fa", edgecolor=INK, linewidth=1.5))
        axis.plot([cx - 2, cx + 2], [0, 0], "--", color="#3b78b8", linewidth=1.3)
        axis.plot([cx - 2, cx + 2], [0, 0], "o", color="#3b78b8", markersize=7)
        axis.plot(cx + nose, 0, "o", color="#cf4a4a", markersize=10)
        axis.text(cx, -4.3, label, ha="center", fontsize=10, color=INK, linespacing=1.4)
    axis.text(-5.9, -0.15, "A", fontsize=10, color=INK); axis.text(-1.15, -0.15, "B", fontsize=10, color=INK)
    axis.text(-3.4, 0.5, "nose", ha="center", fontsize=9, color="#cf4a4a")
    axis.set_title("Head turn (yaw ratio)", fontsize=12, fontweight="bold", color=INK)
    axis.text(0, -5.6, "ratio = (nose.x - A.x) / (B.x - A.x)\nThe nose sticks out, so it moves towards one cheek\n"
              "when the head turns. A flat photo has no depth:\nrotating it leaves the ratio at ~0.50.",
              ha="center", va="top", fontsize=10, color=INK, linespacing=1.5)
    axis.set_xlim(-6.4, 6.4); axis.set_ylim(-9.6, 3.2); axis.axis("off")

    # --- MAR -----------------------------------------------------------------
    axis = axes[2]
    axis.add_patch(Ellipse((0, 0), 7, 3.2, facecolor="#f7dede", edgecolor=INK, linewidth=1.5))
    axis.add_patch(Ellipse((0, 0), 5, 1.9, facecolor="#5b3a3a", edgecolor=INK))
    axis.plot([-2.5, 2.5], [0, 0], "--", color="#3b78b8", linewidth=1.6)
    axis.plot([0, 0], [0.95, -0.95], "--", color="#2f9e58", linewidth=1.6)
    for px, py, name, tx, ty in ((-2.5, 0, "corner", -4.6, 1.9), (2.5, 0, "corner", 4.6, 1.9),
                                 (0, 0.95, "top lip", 0, 2.1), (0, -0.95, "bottom lip", 0, -2.5)):
        axis.plot(px, py, "o", color="#cf4a4a", markersize=8)
        axis.annotate(name, xy=(px, py), xytext=(tx, ty), ha="center", fontsize=9.5, color=INK,
                      arrowprops=dict(arrowstyle="-", color=MUTED, linewidth=0.8))
    axis.set_title("Mouth Aspect Ratio (MAR)", fontsize=12, fontweight="bold", color=INK)
    axis.text(0, -3.6, "MAR = lip gap / mouth width\nclosed ~0.02     open > 0.35\n"
              "must be held for 3 frames in a row",
              ha="center", va="top", fontsize=10, color=INK, linespacing=1.5)
    axis.set_xlim(-6, 6); axis.set_ylim(-8.4, 3.4); axis.axis("off")

    figure.tight_layout(rect=(0, 0, 1, 0.93))
    save(figure, "06_measurements.png")


if __name__ == "__main__":
    architecture()
    session_flow()
    decision_rules()
    threat_model()
    audit_chain()
    measurements()
