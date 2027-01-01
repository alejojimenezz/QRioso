import sys

import pytest
from PIL import ImageGrab

from src.generator.qr_engine import QRGenerator
from src.ui.clipboard import copy_image


@pytest.mark.skipif(sys.platform != "win32", reason="Usa el portapapeles de Windows")
def test_copia_la_imagen():
    img = QRGenerator().build_pil_image("https://example.com").get_image()
    copy_image(img)

    copiada = ImageGrab.grabclipboard()
    assert copiada.size == img.size
    assert copiada.convert("RGB").tobytes() == img.convert("RGB").tobytes()