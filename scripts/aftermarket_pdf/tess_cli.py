"""Minimal stand-in for `pytesseract.image_to_string` that calls the tesseract command line.

Used when the `pytesseract` package is not installed (Michael's Mac venv, Dec 2026). Needs `tesseract` on PATH
(e.g. PATH=/opt/local/bin:$PATH). Only the call shape the readers use is supported:
image_to_string(pil_image, config="--psm 7 ...", lang="eng").
"""
import os
import shlex
import subprocess
import tempfile


def image_to_string(img, config="", lang="eng"):
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "in.png")
        img.save(src)
        cmd = ["tesseract", src, "stdout", "-l", lang] + shlex.split(config)
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return res.stdout


def load():
    """pytesseract if installed, else this module."""
    try:
        import pytesseract
        return pytesseract
    except ImportError:
        import types
        return types.SimpleNamespace(image_to_string=image_to_string)
