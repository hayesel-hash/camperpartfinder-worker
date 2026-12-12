import importlib.util
import os
import pathlib
import shutil

import pytest

_p = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "aftermarket_pdf" / "tess_cli.py"
_spec = importlib.util.spec_from_file_location("tess_cli", _p)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


def test_load_gives_image_to_string():
    assert callable(m.load().image_to_string)


@pytest.mark.skipif(shutil.which("tesseract") is None, reason="tesseract not on PATH")
def test_reads_rendered_digits():
    pymupdf = pytest.importorskip("pymupdf")
    from PIL import Image
    import io
    doc = pymupdf.open()
    page = doc.new_page(width=200, height=40)
    page.insert_text((10, 28), "1224334", fontsize=20)
    pix = page.get_pixmap(dpi=300, colorspace=pymupdf.csGRAY)
    img = Image.open(io.BytesIO(pix.tobytes("png")))
    got = m.image_to_string(img, config="--psm 7 -c tessedit_char_whitelist=0123456789")
    assert got.strip() == "1224334"
