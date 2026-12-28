"""
Builds the diagrams.net (draw.io) source of the analysis diagrams:

    ER diagram, DFD level 0 (context), DFD level 1, Use-case + misuse-case

Output: docs/diagrams/liveguard_diagrams.drawio  (one page per diagram)
        docs/diagrams/drawio_pages/<page>.xml    (one mxGraphModel per page)

Open the .drawio file at https://app.diagrams.net  (File > Open from > Device).
Run:  python docs/diagrams/make_drawio.py
"""

import os
from xml.sax.saxutils import escape, quoteattr

OUT = os.path.dirname(os.path.abspath(__file__))
INK = "fontColor=#1a2530;"
LINE = "strokeColor=#6b7a8c;fontColor=#3b4b5c;labelBackgroundColor=#ffffff;fontSize=11;"


class Page:
    def __init__(self, name):
        self.name = name
        self.cells = []
        self.count = 1

    def _id(self):
        self.count += 1
        return "c%d" % self.count

    def box(self, text, x, y, w, h, style, parent="1"):
        cell_id = self._id()
        self.cells.append('<mxCell id="%s" value=%s style=%s vertex="1" parent="%s">'
                          '<mxGeometry x="%d" y="%d" width="%d" height="%d" as="geometry"/></mxCell>'
                          % (cell_id, quoteattr(text), quoteattr(style), parent, x, y, w, h))
        return cell_id

    def link(self, source, target, text="", style="", points=(), label_at=0.0):
        """points = corners the line must pass; label_at = -1 (start) .. 1 (end)."""
        cell_id = self._id()
        corners = "".join('<mxPoint x="%d" y="%d"/>' % point for point in points)
        if corners:
            corners = '<Array as="points">%s</Array>' % corners
        self.cells.append('<mxCell id="%s" value=%s style=%s edge="1" parent="1" source="%s" target="%s">'
                          '<mxGeometry x="%.2f" relative="1" as="geometry">%s</mxGeometry></mxCell>'
                          % (cell_id, quoteattr(text), quoteattr(LINE + style), source, target,
                             label_at, corners))
        return cell_id

    def model(self):
        return ('<mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" '
                'arrows="1" fold="1" page="1" pageScale="1" pageWidth="1169" pageHeight="827" math="0" shadow="0">'
                '<root><mxCell id="0"/><mxCell id="1" parent="0"/>%s</root></mxGraphModel>' % "".join(self.cells))


def title(page, text, sub=""):
    page.box(text, 40, 10, 1080, 30, "text;html=1;fontSize=20;fontStyle=1;align=center;fontColor=#3b78b8;")
    if sub:
        page.box(sub, 40, 40, 1080, 20, "text;html=1;fontSize=11;align=center;fontColor=#6b7a8c;")


# ---------------------------------------------------------------------------
def er_diagram():
    page = Page("ER Diagram")
    title(page, "LiveGuard - Entity Relationship Diagram",
          "Data handled in one verification session. Stored as CSV files (no images or video).")

    def entity(name, x, y, rows, colour, width=250):
        head = ("swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=28;horizontalStack=0;"
                "resizeParent=1;resizeParentMax=0;resizeLast=0;collapsible=0;marginBottom=0;html=1;"
                "fillColor=%s;strokeColor=#3b4b5c;swimlaneFillColor=#ffffff;fontSize=12;" % colour + INK)
        parent = page.box(name, x, y, width, 28 + 22 * len(rows), head)
        for number, row in enumerate(rows):
            bold = "fontStyle=5;" if row.startswith("PK") else ("fontStyle=2;" if row.startswith("FK") else "")
            page.box(row, 0, 28 + 22 * number, width, 22,
                     "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;spacingLeft=6;"
                     "overflow=hidden;rotatable=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;fontSize=11;"
                     + bold + INK, parent)
        return parent

    session = entity("SESSION  (logs/audit_log.csv)", 460, 250, [
        "PK  seq : integer", "session_id : text (random nonce)", "time : datetime", "epoch : integer",
        "status : PASSED | FAILED | REVIEW", "risk_score : 0..100", "challenges : text summary",
        "flags : text summary", "duration_s : decimal", "FK  prev_mac -> SESSION.mac", "mac : HMAC-SHA256"],
        "#fdecc8")
    challenge = entity("CHALLENGE_RESULT", 60, 90, [
        "PK  session_id + order_no", "type : BLINK | TURN_LEFT | ...", "target : integer (blink count)",
        "delay : random seconds", "passed : boolean", "reason : text", "time_taken : seconds"], "#dcf2e1")
    baseline = entity("BASELINE  (calibration)", 60, 330, [
        "PK  session_id", "ear : normal eye ratio", "ear_threshold : decimal",
        "yaw : normal head ratio", "shape : face height / width"], "#e6defa")
    indicator = entity("VIDEO_INDICATOR", 860, 90, [
        "PK  session_id + name", "kind : temporal | frame", "value : decimal", "limit : decimal",
        "flagged : boolean", "weight : risk points", "strong : boolean"], "#fbdada")
    frame = entity("FRAME_RECORD  (reports/session_id.csv)", 860, 330, [
        "PK  session_id + time", "phase : text", "challenge : text", "face_count : integer",
        "ear, mar, yaw : decimal", "frame_diff : decimal", "sharpness : decimal", "brightness : decimal"],
        "#dbe9f8", 270)
    key = entity("SECRET_KEY  (logs/secret.key)", 460, 90, [
        "PK  key : 256-bit random", "created on first run", "never uploaded to GitHub"], "#eceff2")
    config = entity("CONFIG  (liveguard/config.py)", 60, 540, [
        "thresholds (EAR, yaw, MAR)", "time limits", "indicator limits + weights",
        "risk score limits", "lockout settings"], "#d5f0ef")

    er = "edgeStyle=entityRelationEdgeStyle;html=1;endSize=10;startSize=10;"
    page.link(session, challenge, "has 0..3", er + "startArrow=ERmandOne;endArrow=ERzeroToMany;")
    page.link(session, baseline, "has 0..1", er + "startArrow=ERmandOne;endArrow=ERzeroToOne;")
    page.link(session, indicator, "produces 7", er + "startArrow=ERmandOne;endArrow=ERoneToMany;")
    page.link(session, frame, "records many", er + "startArrow=ERmandOne;endArrow=ERoneToMany;")
    page.link(key, session, "signs", "html=1;startArrow=ERmandOne;endArrow=ERzeroToMany;endSize=10;startSize=10;")
    page.link(config, baseline, "sets limits for", "html=1;dashed=1;endArrow=open;")
    page.box("prev_mac of each row = mac of the row before it (self-relationship = the hash chain)",
             430, 535, 320, 50, "shape=note;whiteSpace=wrap;html=1;size=12;fillColor=#fff8dc;strokeColor=#c98a12;"
             "fontSize=10;" + INK)
    return page


# ---------------------------------------------------------------------------
ENTITY = "rounded=0;whiteSpace=wrap;html=1;fillColor=#eceff2;strokeColor=#3b4b5c;fontStyle=1;fontSize=12;" + INK
PROCESS = "ellipse;whiteSpace=wrap;html=1;fontSize=11;strokeColor=#3b4b5c;" + INK
STORE = ("shape=partialRectangle;whiteSpace=wrap;html=1;left=0;right=0;fillColor=#fff8dc;strokeColor=#c98a12;"
         "fontSize=11;" + INK)
FLOW = "html=1;endArrow=block;endFill=1;rounded=1;"


def dfd_context():
    page = Page("DFD Level 0")
    title(page, "LiveGuard - Data Flow Diagram, Level 0 (Context)",
          "The whole system as one process and the people it exchanges data with.")
    user = page.box("User<br><span style='font-weight:normal'>(person being verified)</span>", 70, 330, 190, 80, ENTITY)
    system = page.box("<b>0</b><br><b>LiveGuard</b><br>Liveness Detection and<br>Video Manipulation<br>Analysis System",
                      470, 250, 240, 240, PROCESS + "fillColor=#dbe9f8;fontSize=13;")
    admin = page.box("Administrator / Reviewer", 910, 330, 200, 80, ENTITY)
    camera = page.box("Webcam / video file", 495, 90, 190, 60, ENTITY)

    page.link(user, system, "start / retry command,<br>facial actions", FLOW + "exitY=0.25;entryY=0.38;entryX=0;")
    page.link(system, user, "instructions, timer, warnings,<br>final status + reasons", FLOW + "exitX=0;exitY=0.62;entryY=0.75;")
    page.link(camera, system, "video frames", FLOW)
    page.link(admin, system, "verify-log request,<br>statistics request, thresholds", FLOW + "exitY=0.25;entryX=1;entryY=0.38;")
    page.link(system, admin, "log integrity result, statistics,<br>manual-review cases", FLOW + "exitX=1;exitY=0.62;entryY=0.75;")
    return page


def dfd_level1():
    page = Page("DFD Level 1")
    title(page, "LiveGuard - Data Flow Diagram, Level 1",
          "Circles = processes (one per module), open boxes = data stores, rectangles = external entities.")
    user = page.box("User", 20, 150, 90, 60, ENTITY)
    admin = page.box("Administrator /<br>Reviewer", 30, 640, 130, 60, ENTITY)

    def process(number, text, x, y, colour):
        return page.box("<b>%s</b><br>%s" % (number, text), x, y, 150, 100, PROCESS + "fillColor=%s;" % colour)

    p1 = process("1.0", "Capture and<br>pre-process frames", 250, 130, "#dbe9f8")
    p2 = process("2.0", "Detect and<br>track face", 480, 130, "#e6defa")
    p3 = process("3.0", "Verify liveness<br>(random challenges)", 760, 130, "#dcf2e1")
    p4 = process("4.0", "Analyse video<br>(passive checks)", 480, 320, "#fbdada")
    p5 = process("5.0", "Assess risk<br>and decide", 760, 360, "#fdecc8")
    p6 = process("6.0", "Display and<br>report", 220, 360, "#d5f0ef")
    p7 = process("7.0", "Log session and<br>enforce lockout", 760, 600, "#eceff2")

    d1 = page.box("D1  Configuration (thresholds)", 980, 250, 170, 36, STORE)
    d2 = page.box("D2  Audit log<br>(HMAC chain)", 1000, 622, 160, 50, STORE)
    d3 = page.box("D3  Session reports (CSV + chart)", 200, 560, 200, 36, STORE)
    d4 = page.box("D4  Secret key", 980, 720, 170, 36, STORE)

    page.link(user, p1, "camera stream,<br>start command", FLOW)
    page.link(p1, p2, "frames", FLOW)
    page.link(p1, p4, "frames", FLOW)
    page.link(p2, p3, "landmarks,<br>tracking status", FLOW)
    page.link(p2, p4, "face box,<br>face count", FLOW, label_at=-0.45)
    page.link(p3, p5, "challenge<br>results", FLOW)
    page.link(p4, p5, "indicators", FLOW)
    page.link(p5, p6, "status, risk score, reasons", FLOW + "exitX=0.15;exitY=0.85;entryX=0.85;entryY=0.85;")
    page.link(p3, p6, "instruction,<br>time left", FLOW + "dashed=1;exitX=0.1;exitY=0.8;entryX=0.8;entryY=0.1;",
              points=[(710, 295), (400, 295)], label_at=-0.35)
    page.link(p6, user, "instructions,<br>result screen", FLOW + "exitX=0;exitY=0.3;")
    page.link(p5, p7, "final decision", FLOW)
    page.link(p7, d2, "signed entry", FLOW + "exitX=0.93;exitY=0.25;entryX=0;entryY=0.1;")
    page.link(d2, p7, "past entries", FLOW + "exitX=0;exitY=0.9;entryX=0.97;entryY=0.67;")
    page.link(d4, p7, "key", FLOW)
    page.link(p7, p6, "lockout time", FLOW + "exitX=0.05;exitY=0.3;entryX=0.6;entryY=1;")
    page.link(p6, d3, "per-frame numbers,<br>chart", FLOW + "exitX=0.3;exitY=1;")
    page.link(d1, p3, "limits", FLOW + "dashed=1;")
    page.link(d1, p5, "weights", FLOW + "dashed=1;")
    page.link(admin, p7, "verify / statistics request", FLOW + "exitX=1;exitY=0.1;entryX=0.02;entryY=0.38;")
    page.link(p7, admin, "integrity result, statistics", FLOW + "exitX=0.1;exitY=0.8;entryX=1;entryY=0.9;")
    return page


# ---------------------------------------------------------------------------
def use_case():
    page = Page("Use Case")
    title(page, "LiveGuard - Use Case and Misuse Case Diagram",
          "White = normal use cases.  Red = misuse cases by an attacker and the use case that mitigates each one.")
    actor = "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fontSize=12;fontStyle=1;"
    case = "ellipse;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#3b4b5c;fontSize=11;" + INK
    inner = "ellipse;whiteSpace=wrap;html=1;fillColor=#dbe9f8;strokeColor=#3b78b8;fontSize=10;" + INK
    misuse = "ellipse;whiteSpace=wrap;html=1;fillColor=#fbdada;strokeColor=#cf4a4a;fontSize=11;" + INK
    use = "html=1;endArrow=none;"
    include = "html=1;dashed=1;endArrow=open;endSize=8;"

    page.box("LiveGuard", 200, 70, 660, 730, "rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;"
             "fontSize=13;fillColor=none;strokeColor=#6b7a8c;fontColor=#6b7a8c;")
    user = page.box("User", 60, 250, 40, 80, actor + "strokeColor=#3b78b8;fontColor=#3b78b8;")
    admin = page.box("Administrator /<br>Reviewer", 60, 600, 40, 80, actor + "strokeColor=#2f9e58;fontColor=#2f9e58;")
    attacker = page.box("Attacker", 1050, 330, 40, 80, actor + "strokeColor=#cf4a4a;fontColor=#cf4a4a;")

    start = page.box("Start verification<br>session", 230, 215, 150, 60, case)
    perform = page.box("Perform random<br>challenges", 230, 110, 150, 60, case)
    view = page.box("View result<br>and reasons", 230, 320, 150, 60, case)
    retry = page.box("Retry after<br>failure", 230, 433, 150, 60, case)
    verify = page.box("Verify audit-log<br>integrity", 230, 540, 150, 60, case)
    stats = page.box("View statistics /<br>session charts", 230, 635, 150, 60, case)
    tune = page.box("Tune thresholds<br>(config.py)", 230, 725, 150, 55, case)

    calibrate = page.box("Calibrate to<br>the user", 460, 221, 130, 44, inner)
    analyse = page.box("Analyse video<br>(passive checks)", 460, 167, 130, 44, inner)
    assess = page.box("Assess risk<br>and decide", 460, 275, 130, 44, inner)
    record = page.box("Record signed<br>audit entry", 460, 329, 130, 44, inner)
    lockout = page.box("Lock out after<br>3 failures", 460, 441, 130, 44, inner)
    camera_error = page.box("Show camera /<br>no-face error", 460, 383, 130, 44, inner)

    photo = page.box("Show a photo<br>or frozen feed", 690, 110, 150, 60, misuse)
    replay = page.box("Replay a recorded<br>or edited video", 690, 215, 150, 60, misuse)
    swap = page.box("Swap person<br>during session", 690, 320, 150, 60, misuse)
    brute = page.box("Retry until<br>challenges match", 690, 433, 150, 60, misuse)
    tamper = page.box("Edit the log to<br>hide a failure", 690, 540, 150, 60, misuse)

    for target in (start, perform, view, retry):
        page.link(user, target, "", use)
    for target in (verify, stats, tune):
        page.link(admin, target, "", use)
    for target in (photo, replay, swap, brute, tamper):
        page.link(attacker, target, "", use + "strokeColor=#cf4a4a;")

    for target in (calibrate, analyse, assess, record):
        page.link(start, target, "&#171;include&#187;", include)
    page.link(camera_error, start, "&#171;extend&#187;", include)
    page.link(lockout, retry, "&#171;extend&#187;", include)

    mitigate = include + "strokeColor=#2f9e58;fontColor=#2f9e58;"
    page.link(perform, photo, "&#171;mitigates&#187;", mitigate + "exitX=0.98;exitY=0.35;entryX=0.02;entryY=0.35;")
    page.link(analyse, photo, "&#171;mitigates&#187;", mitigate + "exitX=0.95;exitY=0.3;entryX=0.15;entryY=0.86;", label_at=-0.15)
    page.link(perform, replay, "&#171;mitigates&#187;", mitigate + "exitX=0.98;exitY=0.65;entryX=0.1;entryY=0.2;",
              points=[(655, 153)], label_at=-0.35)
    page.link(analyse, swap, "&#171;mitigates&#187;", mitigate + "exitX=0.95;exitY=0.75;entryX=0.1;entryY=0.2;")
    page.link(lockout, brute, "&#171;mitigates&#187;", mitigate)
    page.link(verify, tamper, "&#171;mitigates&#187;", mitigate)
    return page


if __name__ == "__main__":
    pages = [er_diagram(), dfd_context(), dfd_level1(), use_case()]
    os.makedirs(os.path.join(OUT, "drawio_pages"), exist_ok=True)
    parts = []
    for number, page in enumerate(pages):
        parts.append('<diagram id="p%d" name=%s>%s</diagram>' % (number, quoteattr(page.name), page.model()))
        name = page.name.lower().replace(" ", "_") + ".xml"
        with open(os.path.join(OUT, "drawio_pages", name), "w", encoding="utf-8") as f:
            f.write(page.model())
        print("%-12s %5d bytes" % (page.name, len(page.model())))
    with open(os.path.join(OUT, "liveguard_diagrams.drawio"), "w", encoding="utf-8") as f:
        f.write('<mxfile host="app.diagrams.net">%s</mxfile>' % "".join(parts))
    print("saved liveguard_diagrams.drawio")
