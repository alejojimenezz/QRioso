from PIL import ImageColor

RECOMMENDED_BORDER = 4
MIN_CONTRAST = 0.4  # 0 = mismo tono, 1 = negro sobre blanco


def _luminance(color: str) -> float:
    """Brillo percibido de un color: 0 es negro y 1 es blanco."""
    channels = []
    for value in ImageColor.getrgb(color)[:3]:
        c = value / 255
        channels.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = channels
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def legibility_warnings(fill_color: str, back_color: str, border: int) -> list[str]:
    """Problemas que pueden impedir que el QR se lea."""
    warnings = []
    contrast = _luminance(back_color) - _luminance(fill_color)

    if abs(contrast) < MIN_CONTRAST:
        warnings.append("Poco contraste entre los módulos y el fondo.")
    if contrast < 0:
        warnings.append("Colores invertidos: usa módulos oscuros y fondo claro.")
    if border < RECOMMENDED_BORDER:
        warnings.append(f"Margen pequeño: se recomienda {RECOMMENDED_BORDER} o más.")
    return warnings