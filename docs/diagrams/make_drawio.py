"""
Builds the diagrams.net (draw.io) source of the analysis diagrams:

    ER diagram, DFD level 0 (context), DFD level 1, Use case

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
    title(page, "LiveGuard - ER Diagram", "The data of one verification session. No pictures are stored.")

    def entity(name, x, y, rows, colour, width=220):
        head = ("swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=32;horizontalStack=0;"
                "resizeParent=1;resizeParentMax=0;resizeLast=0;collapsible=0;marginBottom=0;html=1;"
                "fillColor=%s;strokeColor=#3b4b5c;swimlaneFillColor=#ffffff;fontSize=14;" % colour + INK)
        parent = page.box(name, x, y, width, 32 + 26 * len(rows), head)
        for number, row in enumerate(rows):
            bold = "fontStyle=5;" if row.startswith("PK") else ("fontStyle=2;" if row.startswith("FK") else "")
            page.box(row, 0, 32 + 26 * number, width, 26,
                     "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;spacingLeft=8;"
                     "overflow=hidden;rotatable=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;fontSize=13;"
                     + bold + INK, parent)
        return parent

    session = entity("SESSION", 475, 100, [
        "PK  session_id", "time", "status", "risk_score", "duration", "prev_mac", "mac"], "#fdecc8")
    challenge = entity("CHALLENGE", 80, 113, [
        "PK, FK  session_id", "PK  challenge_no", "type", "passed", "reason", "time_taken"], "#dcf2e1")
    indicator = entity("VIDEO CHECK", 870, 113, [
        "PK, FK  session_id", "PK  check_name", "value", "limit", "flagged", "weight"], "#fbdada")
    frame = entity("FRAME", 475, 430, [
        "PK, FK  session_id", "PK  time", "eye ratio (EAR)", "mouth ratio (MAR)", "head turn (yaw)"], "#dbe9f8")

    many = "html=1;endSize=12;startSize=12;fontSize=13;startArrow=ERmandOne;"
    page.link(session, challenge, "has", many + "endArrow=ERzeroToMany;")
    page.link(session, indicator, "has", many + "endArrow=ERoneToMany;")
    page.link(session, frame, "has", many + "endArrow=ERoneToMany;")
    return page


# ---------------------------------------------------------------------------
ENTITY = "rounded=0;whiteSpace=wrap;html=1;fillColor=#eceff2;strokeColor=#3b4b5c;fontStyle=1;fontSize=13;" + INK
PROCESS = "ellipse;whiteSpace=wrap;html=1;fontSize=13;strokeColor=#3b4b5c;" + INK
STORE = ("shape=partialRectangle;whiteSpace=wrap;html=1;left=0;right=0;fillColor=#fff8dc;strokeColor=#c98a12;"
         "fontSize=13;" + INK)
FLOW = "html=1;endArrow=block;endFill=1;rounded=1;fontSize=12;"


def dfd_context():
    page = Page("DFD Level 0")
    title(page, "LiveGuard - Data Flow Diagram, Level 0", "The whole system as one process.")
    user = page.box("User", 90, 200, 160, 80, ENTITY)
    system = page.box("<b>0</b><br><b>LiveGuard</b><br>Liveness Detection<br>System", 490, 140, 200, 200,
                      PROCESS + "fillColor=#dbe9f8;fontSize=14;")
    admin = page.box("Administrator", 930, 200, 160, 80, ENTITY)

    page.link(user, system, "face video, commands", FLOW + "exitX=1;exitY=0.25;entryX=0.02;entryY=0.4;")
    page.link(system, user, "instructions, result", FLOW + "exitX=0.02;exitY=0.6;entryX=1;entryY=0.75;")
    page.link(admin, system, "check request", FLOW + "exitX=0;exitY=0.25;entryX=0.98;entryY=0.4;")
    page.link(system, admin, "log check, statistics", FLOW + "exitX=0.98;exitY=0.6;entryX=0;entryY=0.75;")
    return page


def dfd_level1():
    page = Page("DFD Level 1")
    title(page, "LiveGuard - Data Flow Diagram, Level 1", "The system divided into five processes.")
    user = page.box("User", 40, 180, 110, 60, ENTITY)
    admin = page.box("Administrator", 40, 580, 120, 60, ENTITY)

    def process(number, text, x, y, colour):
        return page.box("<b>%s</b><br>%s" % (number, text), x, y, 150, 100, PROCESS + "fillColor=%s;" % colour)

    p1 = process("1.0", "Capture video,<br>find face", 260, 160, "#dbe9f8")
    p2 = process("2.0", "Check<br>challenges", 510, 160, "#dcf2e1")
    p3 = process("3.0", "Check video<br>for faking", 510, 340, "#fbdada")
    p4 = process("4.0", "Decide<br>result", 760, 250, "#fdecc8")
    p5 = process("5.0", "Save and<br>check records", 760, 560, "#eceff2")
    d1 = page.box("D1  Audit log", 1010, 530, 140, 45, STORE)
    d2 = page.box("D2  Session reports", 1010, 660, 140, 45, STORE)

    page.link(user, p1, "face video,<br>commands", FLOW)
    page.link(p1, p2, "face points", FLOW)
    page.link(p1, p3, "frames", FLOW)
    page.link(p2, user, "instructions", FLOW + "exitX=0.5;exitY=0;entryX=0.5;entryY=0;", points=[(585, 105), (95, 105)])
    page.link(p2, p4, "challenge<br>results", FLOW)
    page.link(p3, p4, "warning<br>signs", FLOW)
    page.link(p4, user, "result", FLOW + "exitX=0.3;exitY=0.96;entryX=0.5;entryY=1;", points=[(805, 490), (95, 490)])
    page.link(p4, p5, "result", FLOW + "exitX=0.6;exitY=0.99;entryX=0.6;entryY=0.01;")
    page.link(p5, d1, "new entry", FLOW + "exitX=0.86;exitY=0.15;entryX=0;entryY=0.15;")
    page.link(d1, p5, "old entries", FLOW + "exitX=0;exitY=0.85;entryX=0.99;entryY=0.42;")
    page.link(p5, d2, "chart, numbers", FLOW + "exitX=0.93;exitY=0.75;entryX=0;entryY=0.5;")
    page.link(admin, p5, "check request", FLOW + "exitX=1;exitY=0.25;entryX=0.02;entryY=0.4;")
    page.link(p5, admin, "log check, statistics", FLOW + "exitX=0.03;exitY=0.65;entryX=1;entryY=0.75;")
    return page


# ---------------------------------------------------------------------------
def use_case():
    page = Page("Use Case")
    title(page, "LiveGuard - Use Case Diagram", "Red = what an attacker may try.  Green arrow = the part of the system that stops it.")
    actor = "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fontSize=14;fontStyle=1;"
    case = "ellipse;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#3b4b5c;fontSize=13;" + INK
    inner = "ellipse;whiteSpace=wrap;html=1;fillColor=#dbe9f8;strokeColor=#3b78b8;fontSize=12;" + INK
    misuse = "ellipse;whiteSpace=wrap;html=1;fillColor=#fbdada;strokeColor=#cf4a4a;fontSize=13;" + INK
    use = "html=1;endArrow=none;"
    include = "html=1;dashed=1;endArrow=open;endSize=8;fontSize=12;"

    page.box("LiveGuard", 200, 70, 670, 630, "rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;"
             "fontSize=14;fillColor=none;strokeColor=#6b7a8c;fontColor=#6b7a8c;")
    user = page.box("User", 60, 240, 40, 80, actor + "strokeColor=#3b78b8;fontColor=#3b78b8;")
    admin = page.box("Administrator", 60, 540, 40, 80, actor + "strokeColor=#2f9e58;fontColor=#2f9e58;")
    attacker = page.box("Attacker", 1000, 300, 40, 80, actor + "strokeColor=#cf4a4a;fontColor=#cf4a4a;")

    perform = page.box("Do random<br>challenges", 230, 110, 150, 60, case)
    start = page.box("Start<br>verification", 230, 250, 150, 60, case)
    view = page.box("See result<br>and reasons", 230, 390, 150, 60, case)
    verify = page.box("Check the<br>audit log", 230, 500, 150, 60, case)
    stats = page.box("See<br>statistics", 230, 610, 150, 60, case)

    analyse = page.box("Check video<br>for faking", 470, 190, 130, 50, inner)
    record = page.box("Save result<br>in log", 470, 255, 130, 50, inner)
    lockout = page.box("Lock after<br>3 failures", 470, 330, 130, 50, inner)

    photo = page.box("Show a<br>photo", 700, 100, 150, 60, misuse)
    replay = page.box("Play a recorded<br>video", 700, 185, 150, 60, misuse)
    brute = page.box("Keep trying<br>again", 700, 325, 150, 60, misuse)
    tamper = page.box("Change<br>the log", 700, 500, 150, 60, misuse)

    for target in (perform, start, view):
        page.link(user, target, "", use)
    for target in (verify, stats):
        page.link(admin, target, "", use)
    for target in (photo, replay, brute, tamper):
        page.link(attacker, target, "", use + "strokeColor=#cf4a4a;")

    page.link(start, analyse, "&#171;include&#187;", include)
    page.link(start, record, "&#171;include&#187;", include)
    page.link(lockout, start, "&#171;extend&#187;", include)

    stops = include + "strokeColor=#2f9e58;fontColor=#2f9e58;"
    page.link(perform, photo, "stops", stops + "exitX=0.98;exitY=0.4;entryX=0.02;entryY=0.4;")
    page.link(perform, replay, "stops", stops + "exitX=0.96;exitY=0.7;entryX=0.05;entryY=0.28;")
    page.link(analyse, replay, "stops", stops)
    page.link(lockout, brute, "stops", stops)
    page.link(verify, tamper, "stops", stops)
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
