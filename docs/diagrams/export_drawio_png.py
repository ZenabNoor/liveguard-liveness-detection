"""
Turns every page of liveguard_diagrams.drawio into a PNG for the report.

It opens each page with the official draw.io viewer (viewer.diagrams.net) in
Microsoft Edge running without a window, and takes a high-resolution picture.
Needs: internet, Microsoft Edge, and  pip install pillow

Run:  python docs/diagrams/export_drawio_png.py
"""

import html
import json
import os
import re
import subprocess
import tempfile

from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
VIEWER = "https://viewer.diagrams.net/js/viewer-static.min.js"


def crop_white(path, margin=30):
    image = Image.open(path).convert("RGB")
    box = ImageChops.difference(image, Image.new("RGB", image.size, "white")).getbbox()
    if box is None:
        raise RuntimeError("the picture is empty - no internet connection?")
    box = (max(box[0] - margin, 0), max(box[1] - margin, 0),
           min(box[2] + margin, image.width), min(box[3] + margin, image.height))
    image.crop(box).save(path, optimize=True)
    return Image.open(path).size


with open(os.path.join(HERE, "liveguard_diagrams.drawio"), encoding="utf-8") as f:
    drawio = f.read()

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work:
    for number, name in enumerate(re.findall(r'<diagram id="[^"]*" name="([^"]*)"', drawio)):
        settings = {"xml": drawio, "page": number, "toolbar": None, "nav": False, "resize": False,
                    "lightbox": False, "border": 10, "dark-mode": "light"}
        page = os.path.join(work, "page%d.html" % number)
        with open(page, "w", encoding="utf-8") as f:
            f.write('<!DOCTYPE html><meta charset="utf-8"><body style="margin:0;background:#fff">'
                    '<div class="mxgraph" data-mxgraph="%s"></div><script src="%s"></script></body>'
                    % (html.escape(json.dumps(settings), quote=True), VIEWER))
        target = os.path.join(HERE, "drawio_%s.png" % name.lower().replace(" ", "_"))
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        "--user-data-dir=" + os.path.join(work, "profile"),
                        "--window-size=1300,950", "--force-device-scale-factor=2",
                        "--virtual-time-budget=15000", "--screenshot=" + target,
                        "file:///" + page.replace("\\", "/")],
                       check=True, capture_output=True, timeout=90)
        print("%-12s -> %s %s" % (name, os.path.basename(target), crop_white(target)))
