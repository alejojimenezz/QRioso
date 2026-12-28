import io

import pytest
import resvg_py
import zxingcpp
from PIL import Image

from src.generator.qr_engine import (
    EYE_STYLES,
    PNG_DOT_STYLES,
    SVG_DOT_STYLES,
    QRGenerator,
)

URL = "https://www.example.com"


def abrir(path):
    if path.suffix == ".svg":
        svg = path.read_text(encoding="utf-8")
        png = bytes(resvg_py.svg_to_bytes(
            svg_string=svg, width=400, dpi=96, background="white"
        ))
        return Image.open(io.BytesIO(png)).convert("RGB")
    return Image.open(path).convert("RGB")


def leer(path):
    return [r.text for r in zxingcpp.read_barcodes(abrir(path))]


@pytest.mark.parametrize("ojos", EYE_STYLES)
@pytest.mark.parametrize("puntos", PNG_DOT_STYLES)
def test_png_se_puede_leer(tmp_path, puntos, ojos):
    path = tmp_path / "qr.png"
    QRGenerator(dot_style=puntos, eye_style=ojos).generate(URL, path)
    assert leer(path) == [URL]


@pytest.mark.parametrize("ojos", EYE_STYLES)
@pytest.mark.parametrize("puntos", SVG_DOT_STYLES)
def test_svg_se_puede_leer(tmp_path, puntos, ojos):
    path = tmp_path / "qr.svg"
    QRGenerator(dot_style=puntos, eye_style=ojos).generate(URL, path)
    assert leer(path) == [URL]


@pytest.mark.parametrize("ojos", EYE_STYLES)
def test_svg_usa_los_colores_elegidos(tmp_path, ojos):
    path = tmp_path / "qr.svg"
    QRGenerator(
        eye_style=ojos, fill_color="#1a237e", back_color="#e3f2fd"
    ).generate(URL, path)

    colores = {color for _, color in abrir(path).getcolors(maxcolors=100_000)}
    assert (0x1A, 0x23, 0x7E) in colores
    assert (0xE3, 0xF2, 0xFD) in colores
    assert (0, 0, 0) not in colores
    assert leer(path) == [URL]


def test_conserva_tildes_y_emojis(tmp_path):
    texto = "Año nuevo, ¿sí? 🎉"
    path = tmp_path / "qr.png"
    QRGenerator().generate(texto, path)
    assert leer(path) == [texto]


def test_limite_de_contenido(tmp_path):
    QRGenerator().generate("a" * 2331, tmp_path / "cabe.png")
    with pytest.raises(ValueError, match="demasiado largo"):
        QRGenerator().generate("a" * 2332, tmp_path / "no_cabe.png")