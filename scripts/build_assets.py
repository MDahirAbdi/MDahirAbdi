#!/usr/bin/env python3
"""Regenerate every static SVG in assets/. Run: python3 scripts/build_assets.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import write
import assets_a
try:
    import assets_b
except ImportError:
    assets_b = None

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
jobs = {"hero": assets_a.hero, "terminal": assets_a.terminal, "footer": assets_a.footer}
if assets_b:
    jobs.update(assets_b.JOBS)
for name, fn in jobs.items():
    for suffix, mob in (("", False), ("-mobile", True)):
        write(os.path.join(OUT, f"{name}{suffix}.svg"), fn(mobile=mob))
for label, ic, w in (("LinkedIn", "linkedin", 138), ("CodePen", "codepen", 130), ("X", "x", 84), ("Email", "gmail", 114)):
    write(os.path.join(OUT, f"link-{label.lower()}.svg"), assets_a.button(label, ic, w))
print("assets written to", os.path.normpath(OUT))
