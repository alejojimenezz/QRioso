import sys
from pathlib import Path


def resource_path(relative: str) -> Path:
    """Ruta a un recurso, tanto en desarrollo como en el ejecutable."""
    base = getattr(sys, "_MEIPASS", None)
    root = Path(base) if base else Path(__file__).resolve().parent.parent
    return root / relative