import pytest

from src.generator.legibility import legibility_warnings
from src.generator.qr_engine import QRGenerator


def test_valores_predeterminados_sin_avisos():
    assert legibility_warnings("#000000", "#FFFFFF", border=4) == []


@pytest.mark.parametrize(
    "modulos, fondo, margen, esperado",
    [
        ("#eeee99", "#ffffff", 4, ["contraste"]),
        ("#ffffff", "#000000", 4, ["invertidos"]),
        ("#000000", "#ffffff", 2, ["Margen"]),
        ("#ffffff", "#eeee99", 0, ["contraste", "invertidos", "Margen"]),
    ],
)
def test_avisos(modulos, fondo, margen, esperado):
    avisos = legibility_warnings(modulos, fondo, margen)
    assert len(avisos) == len(esperado)
    for texto, aviso in zip(esperado, avisos):
        assert texto in aviso


def test_mismo_color_lanza_error():
    with pytest.raises(ValueError, match="mismo color"):
        QRGenerator(fill_color="black", back_color="#000000")