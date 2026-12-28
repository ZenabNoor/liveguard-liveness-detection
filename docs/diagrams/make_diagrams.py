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
    figure, axis = canvas(15, 9.6, "LiveGuard - System Architecture",
                          "Six modules, one job each. Arrows show the data passed between them.")
    box(axis, 2, 55, 16, 14, "User", ["person being", "verified"], GREY)
    box(axis, 25, 52, 30, 20, "1. Input Module", ["open webcam / video file", "capture frames",
                                                  "resize to 640 px, mirror", "camera error handling"], BLUE)
    box(axis, 64, 52, 32, 20, "2. Face Detection and Tracking", ["MediaPipe Face Landmarker",
                                                                 "478 landmark points", "face box, face count",
                                                                 "tracking-lost detection"], PURPLE, title_size=9.8)
    box(axis, 106, 52, 32, 20, "3. Liveness Verification", ["random challenges (secrets)",
                                                            "EAR blink / yaw turn / MAR mouth",
                                                            "time limit, wrong-action rules",
                                                            "per-user calibration"], GREEN)
    box(axis, 64, 22, 32, 18, "4. Video Analysis", ["temporal: frozen frames, cuts,",
                                                    "face lost, second face",
                                                    "frame: blur, glare, moire (FFT)"], RED)
    box(axis, 106, 20, 32, 20, "5. Risk Assessment", ["transparent decision rules",
                                                      "risk score 0-100 and level",
                                                      "PASSED / FAILED / MANUAL REVIEW",
                                                      "reason for every check"], AMBER)
    box(axis, 25, 20, 30, 20, "6. User Interface and Reporting", ["camera view, instruction, timer",
                                                                  "result screen with reasons",
                                                                  "session chart (matplotlib)",
                                                                  "statistics (pandas)"], TEAL, title_size=9.8)
    box(axis, 141, 20, 8, 20, "Audit\nLog", colour=GREY, title_size=9)

    arrow(axis, (18, 62), (25, 62), "starts,\nacts", label_offset=(0, 4.4))
    arrow(axis, (55, 62), (64, 62), "frames", label_offset=(0, 2))
    arrow(axis, (96, 62), (106, 62), "landmarks,\nstatus", label_offset=(0, 4.4))
    arrow(axis, (48, 52), (68, 40), "frames", label_offset=(-5, 1.5))
    arrow(axis, (80, 52), (80, 40), "face box,\nface count", label_offset=(8.5, 0))
    arrow(axis, (122, 52), (122, 40), "challenge\nresults", label_offset=(8, 0))
    arrow(axis, (96, 31), (106, 31), "indicators", label_offset=(0, 2))
    arrow(axis, (138, 30), (141, 30))
    polyline(axis, [(122, 20), (122, 13), (40, 13), (40, 20)], "status, risk score, reasons", (81, 13))
    arrow(axis, (25, 34), (10, 55), "instructions,\nresult", label_offset=(-7, 0))
    axis.text(145, 17, "HMAC chain,\nlockout", ha="center", va="top", fontsize=7.6, color=MUTED)

    box(axis, 25, 1, 113, 6.5, "session.py - state machine that connects modules 2 to 5:   "
        "FIND FACE  >  CALIBRATE  >  ( GET READY  >  CHALLENGE ) x 3  >  DONE", colour=GREY,
        title_size=9.2)
    save(figure, "01_architecture.png")

def session_flow():
    figure, axis = canvas(11, 14.6, "Flow of One Verification Session")
    cx = 42

    def step(y, text, colour=BLUE, h=8, w=44):
        box(axis, cx - w / 2, y, w, h, text, colour=colour, title_size=9.6)
        return y

    y = 128; step(y, "User presses SPACE", GREY, h=6)
    diamond(axis, cx, 116, 40, 12, "Locked out?\n(3 failures in a row)")
    step(98, "Open session\nrandom session id + 3 random challenges", GREEN)
    diamond(axis, cx, 86, 40, 12, "One face found\nwithin 10 s?")
    step(68, "CALIBRATE (2 s)\nlearn normal EAR / yaw - head must be still", PURPLE)
    step(55, "GET READY\nface camera + random 0.6-1.8 s delay", BLUE)
    step(42, "CHALLENGE\nshow instruction, start 7 s timer", GREEN)
    diamond(axis, cx, 30, 44, 12, "Correct action\nin time?")
    diamond(axis, cx, 15, 44, 11, "All 3 challenges\ndone?")

    for a, b in [(128, 122), (110, 106), (98, 92), (80, 76), (68, 63), (55, 50), (42, 36), (24, 20.5)]:
        arrow(axis, (cx, a), (cx, b))
    axis.text(cx + 2, 108, "no", fontsize=8, color=MUTED)
    axis.text(cx + 2, 78, "yes", fontsize=8, color=MUTED)
    axis.text(cx + 2, 22, "yes", fontsize=8, color=MUTED)

    # right-hand side: failures
    box(axis, 80, 112, 26, 8, "Show wait time\n(no session)", colour=RED, title_size=9)
    arrow(axis, (62, 116), (80, 116), "yes")
    box(axis, 80, 60, 26, 30, "Session ends early", ["no face found", "head not still (calibration)", "face lost > 2 s",
                                                     "did not face camera", "wrong action", "time limit",
                                                     "camera stopped"], RED)
    arrow(axis, (62, 86), (80, 82), "no")
    arrow(axis, (64, 30), (86, 60), "no", rad=0.2, label_offset=(6, -4))

    # loop back for the next challenge
    axis.plot([20, 8, 8], [15, 15, 59], color=INK, linewidth=1.4)
    arrow(axis, (8, 59), (20, 59))
    axis.text(9.5, 37, "no - next\nchallenge", fontsize=8, color=MUTED)

    # bottom: analysis + decision
    box(axis, 14, -6, 56, 9, "Video analysis summary  +  Risk assessment rules", colour=AMBER, title_size=9.6)
    arrow(axis, (cx, 9.5), (cx, 3), "yes", label_offset=(3, 0))
    polyline(axis, [(93, 60), (93, -1.5), (70, -1.5)])
    box(axis, 2, -22, 24, 9, "VERIFICATION\nPASSED", colour=GREEN, title_size=9.4)
    box(axis, 30, -22, 24, 9, "MANUAL REVIEW\nREQUIRED", colour=AMBER, title_size=9.4)
    box(axis, 58, -22, 24, 9, "VERIFICATION\nFAILED", colour=RED, title_size=9.4)
    for x in (14, 42, 70):
        arrow(axis, (42, -6), (x, -13))
    box(axis, 14, -36, 56, 8, "Write audit-log entry (HMAC chain) + save session chart", colour=GREY,
        title_size=9.2)
    for x in (14, 42, 70):
        arrow(axis, (x, -22), (42 + (x - 42) * 0.5, -28))
    axis.set_ylim(-40, 146)
    save(figure, "02_session_flow.png")


def decision_rules():
    figure, axis = canvas(12, 9.4, "Risk Assessment - Decision Rules",
                          "The rules are checked from top to bottom. The first rule that matches decides.")
    rows = [
        ("Rule 1", "Session error?\n(no face, tracking lost, camera stopped)", "FAILED", RED),
        ("Rule 2", "Any challenge failed, timed out\nor not attempted?", "FAILED", RED),
        ("Rule 3", "Strong video indicator flagged?\n(frozen feed, second face)", "FAILED", RED),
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
    axis.text(60, 4, "Risk score = 60 if the liveness part failed  +  weight of every flagged video indicator "
              "(frozen 50, second face 40, cut 30,\nface lost 20, blur 15, moire 15, glare 10), capped at 100.  "
              "It is a rule-based score, not a probability.", ha="center", va="center", fontsize=8.8, color=MUTED)
    axis.set_ylim(0, 94)
    save(figure, "03_decision_rules.png")


def threat_model():
    figure, axis = canvas(15, 9.6, "Threat Model - Attacks and the Controls That Answer Them")
    rows = [
        ("Printed photo / photo on a phone", "Cannot blink or open the mouth. A flat photo has no\nnose depth, so turning it does not change the yaw ratio.",
         "Blink, mouth and turn challenges\nPhoto-tilt guard (face shape)"),
        ("Still image as video /\nfrozen virtual camera", "Consecutive frames are identical\n(a real camera always has sensor noise).",
         "Frozen-frame indicator (strong) -> FAILED"),
        ("Replay of a recorded video", "Cannot know the random order, blink count or delay. Wrong or\nunrequested actions fail; calibration needs a still head.",
         "Random challenge-response (CSPRNG)\nWrong-action rules, time limit"),
        ("Edited / spliced clip", "A cut changes the whole picture or moves the face\nsuddenly in one frame.",
         "Scene-cut / face-jump indicator -> REVIEW"),
        ("Swap person after a challenge", "The face must stay in view; a 2 s gap ends the session.\nA second face in view fails the session.",
         "Tracking-loss timeout\nSecond-face indicator (strong)"),
        ("Retry until the random challenges match", "Three failures in a row lock the system for 60 s.",
         "Lockout read from the audit log"),
        ("Edit the log to hide a failure", "Every entry carries an HMAC that depends on the previous entry.",
         "HMAC-SHA256 chain + verify command"),
        ("Leak of biometric data", "No image or video is written to disk, only numbers.",
         "Data minimisation (privacy by design)"),
    ]
    axis.text(22, 82, "Attack", ha="center", fontsize=11, fontweight="bold", color=NAVY)
    axis.text(75, 82, "Why it fails", ha="center", fontsize=11, fontweight="bold", color=NAVY)
    axis.text(127, 82, "Control in LiveGuard", ha="center", fontsize=11, fontweight="bold", color=NAVY)
    y = 70
    for attack, why, control in rows:
        box(axis, 2, y, 40, 8.6, attack, colour=RED, title_size=8.8)
        box(axis, 46, y, 58, 8.6, why, colour=GREY, title_size=7.9)
        box(axis, 108, y, 40, 8.6, control, colour=GREEN, title_size=8.3)
        arrow(axis, (42, y + 4.3), (46, y + 4.3))
        arrow(axis, (104, y + 4.3), (108, y + 4.3))
        y -= 10
    axis.text(75, -5, "Not covered (out of scope): high-quality real-time deepfakes, 3-D masks, camera-injection "
              "malware, matching the face to an identity.", ha="center", fontsize=9, color=MUTED)
    axis.set_ylim(-8, 96)
    save(figure, "04_threat_model.png")


def audit_chain():
    figure, axis = canvas(14, 6.4, "Tamper-Evident Audit Log (HMAC-SHA256 chain)",
                          "Each entry's code is calculated from the secret key, the previous code and the entry's own data.")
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
    box(axis, 52, 4, 82, 10, "verify: recalculate every mac.  Edited row -> its mac is wrong.\n"
        "Deleted row -> prev_mac of the next row does not match.\n"
        "Without the key an attacker cannot produce valid codes.", colour=GREEN, title_size=8.2)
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
