import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image

from src.generator.config import (
    APP_COLOR_THEME,
    APP_APPEARANCE,
    APP_HEIGHT,
    APP_NAME,
    APP_WIDTH,
    DEFAULT_OUTPUT_DIR,
)
from src.generator.filenames import custom_filename, safe_filename, unique_path
from src.generator.legibility import legibility_warnings
from src.generator.qr_engine import QRGenerator
from src.resources import resource_path
from src.ui.clipboard import copy_image
from src.ui.settings import SettingsPanel

SUCCESS_COLOR    = "#2E7D32"
ERROR_COLOR      = "#C62828"
ERROR_TEXT_COLOR = ("red", "#FF6B6B")
WARNING_COLOR    = ("#B45309", "#FBBF24")
FEEDBACK_MS      = 1500

ctk.set_appearance_mode(APP_APPEARANCE)
ctk.set_default_color_theme(APP_COLOR_THEME)

class QRiosoApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(APP_NAME)
        self.geometry(f"{APP_WIDTH}x{APP_HEIGHT}")
        self.resizable(False, False)
        self._set_icon()

        self._output_dir = DEFAULT_OUTPUT_DIR
        self._preview_job = None

        self._blank_image = ctk.CTkImage(
            Image.new("RGBA", (200, 200), (0, 0, 0, 0)), size=(200, 200)
        )

        self._build_layout()
        self._schedule_preview()

    # Icon
    
    def _set_icon(self):
        try:
            if sys.platform == "win32":
                self.iconbitmap(str(resource_path("assets/icon.ico")))
            else:
                self._icon = tk.PhotoImage(file=str(resource_path("assets/icon.png")))
                self.iconphoto(True, self._icon)
        except tk.TclError:
            pass  # Sin ícono, pero la app abre igual

    # Layout

    def _build_layout(self):
        self.grid_columnconfigure(0, weight=3, uniform="main")
        self.grid_columnconfigure(1, weight=2, uniform="main")
        self.grid_rowconfigure(0, weight=1)

        # Left panel: Settings
        self.settings = SettingsPanel(
            self,
            on_change=self._schedule_preview,
        )
        self.settings.grid(row=0, column=0, sticky="nsew", padx=(16, 8), pady=16)

        # Right panel: preview + output
        self._build_preview_panel()

    def _build_preview_panel(self):
        panel = ctk.CTkFrame(self, fg_color="transparent")
        panel.grid(row=0, column=1, sticky="nsew", padx=(8, 16), pady=16)
        panel.grid_rowconfigure(0, weight=1)
        panel.grid_columnconfigure(0, weight=1)

        # Image container
        self._preview_frame = ctk.CTkFrame(panel, corner_radius=12)
        self._preview_frame.grid(row=0, column=0, sticky="nsew")
        self._preview_frame.grid_rowconfigure(0, weight=1)
        self._preview_frame.grid_columnconfigure(0, weight=1)

        self._preview_label = ctk.CTkLabel(
            self._preview_frame,
            text="",
            image=None,
        )
        self._preview_label.grid(row=0, column=0, padx=16, pady=16)

        self._status_label = ctk.CTkLabel(
            self._preview_frame,
            text="Vista previa",
            text_color=("gray50", "gray60"),
            font=ctk.CTkFont(size=11),
            wraplength=240,
        )
        self._status_label.grid(row=1, column=0, pady=(0, 6))

        self._warning_label = ctk.CTkLabel(
            self._preview_frame,
            text="",
            text_color=WARNING_COLOR,
            font=ctk.CTkFont(size=11),
            wraplength=240,
        )
        self._warning_label.grid(row=2, column=0, padx=8, pady=(0, 8))
        self._warning_label.grid_remove()

        # File name and output path
        path_frame = ctk.CTkFrame(panel, fg_color="transparent")
        path_frame.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        path_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            path_frame,
            text="Nombre del archivo",
            font=ctk.CTkFont(size=11),
            text_color=("gray40", "gray60"),
        ).grid(row=0, column=0, columnspan=2, sticky="w")

        self._name_entry = ctk.CTkEntry(
            path_frame,
            placeholder_text="Automático",
            font=ctk.CTkFont(size=11),
            height=30,
        )
        self._name_entry.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 4))

        ctk.CTkLabel(
            path_frame,
            text="Guardar en",
            font=ctk.CTkFont(size=11),
            text_color=("gray40", "gray60"),
        ).grid(row=2, column=0, columnspan=2, sticky="w")

        self._path_entry = ctk.CTkEntry(
            path_frame,
            font=ctk.CTkFont(size=11),
            height=30,
        )
        self._path_entry.insert(0, str(self._output_dir))
        self._path_entry.configure(state="disabled")
        self._path_entry.grid(row=3, column=0, sticky="ew", padx=(0, 6))

        ctk.CTkButton(
            path_frame,
            text="Examinar...",
            width=70,
            height=30,
            font=ctk.CTkFont(size=11),
            command=self._choose_directory,
        ).grid(row=3, column=1)

        # Action buttons
        self._save_button = ctk.CTkButton(
            panel,
            text="Guardar QR",
            height=38,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._generate_and_save,
        )
        self._save_button.grid(row=2, column=0, sticky="ew", pady=(10, 4))

        self._copy_button = ctk.CTkButton(
            panel,
            text="Copiar imagen (PNG)",
            height=30,
            font=ctk.CTkFont(size=11),
            command=self._copy_to_clipboard,
        )
        self._copy_button.grid(row=3, column=0, sticky="ew", pady=(0, 4))

        ctk.CTkButton(
            panel,
            text="Abrir carpeta",
            height=30,
            font=ctk.CTkFont(size=11),
            fg_color="transparent",
            border_width=1,
            text_color=("gray30", "gray70"),
            command=self._open_output_folder,
        ).grid(row=4, column=0, sticky="ew")

    # Real-time preview

    def _schedule_preview(self, *_):
        if self._preview_job:
            self.after_cancel(self._preview_job)
        self._preview_job = self.after(400, self._render_preview)

    def _render_preview(self):
        self._preview_job = None
        params = self.settings.get_params()

        if not params["data"].strip():
            self._preview_label.configure(image=self._blank_image, text="")
            self._set_status("Escribe un texto o URL")
            self._show_warnings([])
            return

        try:
            img = self._build_generator(params).build_pil_image(params["data"]).get_image()
            img.thumbnail((200, 200), Image.LANCZOS)

            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(200, 200))
            self._preview_label.configure(image=ctk_img, text="")
            self._set_status("Vista previa")
            self._show_warnings(
                legibility_warnings(
                    params["fill_color"], params["back_color"], params["border"]
                )
            )
        except Exception as e:
            self._preview_label.configure(image=self._blank_image, text="")
            self._set_status(str(e), ERROR_TEXT_COLOR)
            self._show_warnings([])

    def _set_status(self, text: str, color=("gray50", "gray60")):
        self._status_label.configure(text=text, text_color=color)

    def _show_warnings(self, warnings: list[str]):
        if warnings:
            self._warning_label.configure(text="\n".join(warnings))
            self._warning_label.grid()
        else:
            self._warning_label.grid_remove()

    # Actions
    @staticmethod
    def _build_generator(params: dict) -> QRGenerator:
        return QRGenerator(
            box_size=params["box_size"],
            border=params["border"],
            dot_style=params["dot_style"],
            eye_style=params["eye_style"],
            error_correction=params["error_correction"],
            fill_color=params["fill_color"],
            back_color=params["back_color"],
        )

    def _generate_and_save(self):
        params = self.settings.get_params()
        try:
            output_path = self._resolve_output_path(params)
            if output_path is None:
                return
            saved = self._build_generator(params).generate(params["data"], output_path)
        except Exception as e:
            self._flash_button(self._save_button, "No se pudo guardar", ERROR_COLOR)
            self._set_status(str(e), ERROR_TEXT_COLOR)
        else:
            self._flash_button(self._save_button, "Guardado", SUCCESS_COLOR)
            self._set_status(f"Guardado como {saved.name}")

    def _resolve_output_path(self, params: dict) -> Path | None:
        """Ruta donde guardar, o None si el usuario cancela."""
        custom_name = custom_filename(self._name_entry.get())
        name = custom_name or safe_filename(params["data"])
        path = self._output_dir / f"{name}.{params['fmt']}"

        if not custom_name or not path.exists():
            return unique_path(path)

        replace = messagebox.askyesnocancel(
            "El archivo ya existe",
            f"Ya existe «{path.name}» en esta carpeta.\n\n"
            "Sí: reemplazarlo\n"
            "No: guardar una copia con otro número",
            icon="warning",
        )
        if replace is None:
            return None
        return path if replace else unique_path(path)

    def _copy_to_clipboard(self):
        params = self.settings.get_params()
        try:
            if not params["data"].strip():
                raise ValueError("Escribe un texto o URL")
            img = self._build_generator(params).build_pil_image(params["data"]).get_image()
            copy_image(img)
        except Exception as e:
            self._flash_button(self._copy_button, "No se pudo copiar", ERROR_COLOR)
            self._set_status(str(e), ERROR_TEXT_COLOR)
        else:
            self._flash_button(self._copy_button, "Copiado al portapapeles", SUCCESS_COLOR)

    def _flash_button(self, button: ctk.CTkButton, text: str, color: str):
        """Muestra el resultado en el botón y luego lo deja como estaba."""
        original_text = button.cget("text")
        original_color = button.cget("fg_color")
        button.configure(
            text=text, fg_color=color, text_color_disabled="white", state="disabled"
        )
        self.after(
            FEEDBACK_MS,
            lambda: button.configure(
                text=original_text, fg_color=original_color, state="normal"
            ),
        )

    def _choose_directory(self):
        chosen = filedialog.askdirectory(
            initialdir=self._output_dir,
            title="Elegir carpeta para guardar QR",
        )
        if chosen:
            self._output_dir = Path(chosen)
            self._path_entry.configure(state="normal")
            self._path_entry.delete(0, "end")
            self._path_entry.insert(0, str(self._output_dir))
            self._path_entry.configure(state="disabled")

    def _open_output_folder(self):
        import subprocess
        self._output_dir.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            subprocess.Popen(["explorer", str(self._output_dir)])
        else:
            subprocess.Popen(["xdg-open", str(self._output_dir)])