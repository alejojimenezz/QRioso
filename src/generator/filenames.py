import re
from pathlib import Path

MAX_NAME_LENGTH = 80

RESERVED_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}

def safe_filename(data: str, max_len: int = MAX_NAME_LENGTH) -> str:
    name = re.sub(r"^https?://", "", data.strip())
    name = re.sub(r'[\\/:*?"<>|.\s\x00-\x1f]+', "_", name)
    name = name[:max_len].strip("_") or "qr_code"
    return _avoid_reserved(name)

def custom_filename(text: str, max_len: int = MAX_NAME_LENGTH) -> str:
    """Limpia el nombre escrito por el usuario. Vacío si no queda nada útil."""
    name = re.sub(r'[\\/:*?"<>|\x00-\x1f]+', "_", text.strip())
    name = re.sub(r"\.(png|svg)$", "", name, flags=re.IGNORECASE)
    name = name[:max_len].strip(" .")
    return _avoid_reserved(name)

def _avoid_reserved(name: str) -> str:
    if name.split(".")[0].strip().upper() in RESERVED_NAMES:
        return f"qr_{name}"
    return name

def unique_path(path: Path) -> Path:
    candidate = path
    counter = 2
    while candidate.exists():
        candidate = path.with_name(f"{path.stem}_{counter}{path.suffix}")
        counter += 1
    return candidate