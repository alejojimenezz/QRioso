import pytest

from src.generator.filenames import MAX_NAME_LENGTH, safe_filename, custom_filename, unique_path
from src.resources import resource_path


@pytest.mark.parametrize(
    "contenido, esperado",
    [
        ("https://example.com/a?b=1", "example_com_a_b=1"),
        ("linea 1\nlinea 2", "linea_1_linea_2"),
        ("   ", "qr_code"),
        ("CON", "qr_CON"),
    ],
)
def test_nombre_valido(contenido, esperado):
    assert safe_filename(contenido) == esperado


def test_nombre_tiene_limite():
    assert len(safe_filename("a" * 500)) == MAX_NAME_LENGTH


def test_no_sobrescribe(tmp_path):
    path = tmp_path / "qr.png"
    assert unique_path(path) == path
    path.touch()
    assert unique_path(path) == tmp_path / "qr_2.png"
    (tmp_path / "qr_2.png").touch()
    assert unique_path(path) == tmp_path / "qr_3.png"


@pytest.mark.parametrize("icono", ["assets/icon.ico", "assets/icon.png"])
def test_icono_existe_desde_cualquier_carpeta(icono, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert resource_path(icono).is_file()

@pytest.mark.parametrize(
    "escrito, esperado",
    [
        ("Menú mesa 1.2", "Menú mesa 1.2"),
        ("tarjeta.PNG", "tarjeta"),
        ("a/b:c", "a_b_c"),
        ("con", "qr_con"),
        ("con.menu", "qr_con.menu"),
        ("   ", ""),
        ("..", ""),
    ],
)
def test_nombre_personalizado(escrito, esperado):
    assert custom_filename(escrito) == esperado