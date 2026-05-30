"""
settings_page.py - Full settings panel
"""
import customtkinter as ctk
from config import save_settings


class SettingsPage(ctk.CTkFrame):
    def __init__(self, master, settings: dict, on_change=None, **kwargs):
        super().__init__(master, corner_radius=0, fg_color="transparent", **kwargs)
        self.settings = settings
        self.on_change = on_change
        self.columnconfigure(0, weight=1)
        self._build()

    def _section(self, text: str, row: int):
        ctk.CTkLabel(self, text=text, font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=0, sticky="w", padx=24, pady=(20, 4))

    def _row(self, parent, label: str, widget_factory, row: int):
        parent.columnconfigure(1, weight=1)
        ctk.CTkLabel(parent, text=label, width=200, anchor="w").grid(row=row, column=0, sticky="w", padx=16, pady=8)
        widget = widget_factory(parent)
        widget.grid(row=row, column=1, sticky="e", padx=16, pady=8)
        return widget

    def _build(self):
        # Header
        ctk.CTkLabel(self, text="⚙  Settings", font=ctk.CTkFont(size=22, weight="bold")
                     ).grid(row=0, column=0, sticky="w", padx=24, pady=(24, 4))
        ctk.CTkLabel(self, text="Customize DevToolbox to your preferences.",
                     text_color=("gray40", "gray60")).grid(row=1, column=0, sticky="w", padx=24, pady=(0, 8))

        # ── Appearance ────────────────────────────────────────────────────────
        self._section("Appearance", 2)
        appearance_frame = ctk.CTkFrame(self, corner_radius=10)
        appearance_frame.grid(row=3, column=0, sticky="ew", padx=16, pady=4)
        appearance_frame.columnconfigure(1, weight=1)

        # Theme
        ctk.CTkLabel(appearance_frame, text="Theme", width=200, anchor="w").grid(row=0, column=0, padx=16, pady=8, sticky="w")
        self._theme_var = ctk.StringVar(value=self.settings.get("theme", "dark").capitalize())
        theme_menu = ctk.CTkSegmentedButton(appearance_frame, values=["Light", "Dark", "System"],
                                             variable=self._theme_var, command=self._apply_theme)
        theme_menu.grid(row=0, column=1, sticky="e", padx=16, pady=8)

        # Accent color
        ctk.CTkLabel(appearance_frame, text="Accent color", width=200, anchor="w").grid(row=1, column=0, padx=16, pady=8, sticky="w")
        self._color_var = ctk.StringVar(value=self.settings.get("color_theme", "blue").capitalize())
        color_menu = ctk.CTkOptionMenu(appearance_frame,
                                        values=["Blue", "Green", "Dark-blue"],
                                        variable=self._color_var,
                                        command=self._apply_color)
        color_menu.grid(row=1, column=1, sticky="e", padx=16, pady=8)

        # ── Editor ────────────────────────────────────────────────────────────
        self._section("Editor", 4)
        editor_frame = ctk.CTkFrame(self, corner_radius=10)
        editor_frame.grid(row=5, column=0, sticky="ew", padx=16, pady=4)
        editor_frame.columnconfigure(1, weight=1)

        ctk.CTkLabel(editor_frame, text="Font size", width=200, anchor="w").grid(row=0, column=0, padx=16, pady=8, sticky="w")
        self._font_size_var = ctk.IntVar(value=self.settings.get("font_size", 13))
        font_size_label = ctk.CTkLabel(editor_frame, textvariable=self._font_size_var)
        font_size_label.grid(row=0, column=1, sticky="e", padx=(0, 60), pady=8)
        font_slider = ctk.CTkSlider(editor_frame, from_=10, to=22, number_of_steps=12,
                                     variable=self._font_size_var, command=self._apply_font_size)
        font_slider.grid(row=0, column=1, sticky="e", padx=16, pady=8)

        ctk.CTkLabel(editor_frame, text="Code font", width=200, anchor="w").grid(row=1, column=0, padx=16, pady=8, sticky="w")
        self._code_font_var = ctk.StringVar(value=self.settings.get("code_font", "Courier New"))
        ctk.CTkOptionMenu(editor_frame,
                           values=["Courier New", "Consolas", "Menlo", "Monaco", "Lucida Console"],
                           variable=self._code_font_var).grid(row=1, column=1, sticky="e", padx=16, pady=8)

        # ── Window ────────────────────────────────────────────────────────────
        self._section("Window", 6)
        window_frame = ctk.CTkFrame(self, corner_radius=10)
        window_frame.grid(row=7, column=0, sticky="ew", padx=16, pady=4)
        window_frame.columnconfigure(1, weight=1)

        ctk.CTkLabel(window_frame, text="Sidebar width", width=200, anchor="w").grid(row=0, column=0, padx=16, pady=8, sticky="w")
        self._sidebar_width_var = ctk.IntVar(value=self.settings.get("sidebar_width", 220))
        ctk.CTkSlider(window_frame, from_=160, to=320, number_of_steps=16,
                       variable=self._sidebar_width_var).grid(row=0, column=1, sticky="e", padx=16, pady=8)

        # ── Save ──────────────────────────────────────────────────────────────
        save_frame = ctk.CTkFrame(self, fg_color="transparent")
        save_frame.grid(row=8, column=0, sticky="e", padx=16, pady=16)
        ctk.CTkButton(save_frame, text="Save settings", command=self._save,
                      height=36).pack(side="right", padx=4)
        ctk.CTkButton(save_frame, text="Reset to defaults", command=self._reset,
                      fg_color="gray30", hover_color="gray20", height=36).pack(side="right", padx=4)

        self._status_label = ctk.CTkLabel(self, text="")
        self._status_label.grid(row=9, column=0, sticky="w", padx=24, pady=(0, 16))

    def _apply_theme(self, value: str):
        ctk.set_appearance_mode(value.lower())

    def _apply_color(self, value: str):
        ctk.set_default_color_theme(value.lower())

    def _apply_font_size(self, value):
        pass  # Live preview could be added

    def _save(self):
        self.settings.update({
            "theme": self._theme_var.get().lower(),
            "color_theme": self._color_var.get().lower(),
            "font_size": self._font_size_var.get(),
            "code_font": self._code_font_var.get(),
            "sidebar_width": self._sidebar_width_var.get(),
        })
        save_settings(self.settings)
        self._status_label.configure(text="✓ Settings saved!", text_color="#22C55E")
        self.after(2500, lambda: self._status_label.configure(text=""))
        if self.on_change:
            self.on_change(self.settings)

    def _reset(self):
        from config.settings import DEFAULT_SETTINGS
        self.settings.update(DEFAULT_SETTINGS)
        save_settings(self.settings)
        self._status_label.configure(text="✓ Reset to defaults!", text_color="#F59E0B")
        self.after(2500, lambda: self._status_label.configure(text=""))
