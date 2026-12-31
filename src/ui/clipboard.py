import io
import subprocess
import sys

from PIL import Image


def copy_image(image: Image.Image) -> None:
    if sys.platform == "win32":
        _copy_windows(image)
    else:
        _copy_linux(image)


def _copy_windows(image: Image.Image) -> None:
    import win32clipboard

    buffer = io.BytesIO()
    image.convert("RGB").save(buffer, "BMP")
    data = buffer.getvalue()[14:]  # Windows espera el BMP sin su encabezado

    win32clipboard.OpenClipboard()
    try:
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
    finally:
        win32clipboard.CloseClipboard()


def _copy_linux(image: Image.Image) -> None:
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    try:
        subprocess.run(
            ["xclip", "-selection", "clipboard", "-t", "image/png"],
            input=buffer.getvalue(),
            check=True,
        )
    except FileNotFoundError:
        raise RuntimeError("Instala xclip para copiar imágenes.") from None