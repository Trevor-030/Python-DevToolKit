"""
tools/base_tool.py - Base class every tool panel inherits from
"""
import customtkinter as ctk
from CTkMessagebox import CTkMessagebox
from utils import copy_to_clipboard, get_textbox_content, set_textbox_content, make_code_font, bind_ctrl_a


class BaseTool(ctk.CTkFrame):
    """
    Every tool is a CTkFrame subclass.
    Provides shared helpers: input/output boxes, action buttons, status bar.
    """
    TITLE = "Tool"
    DESCRIPTION = "Tool description"
    ICON = "🔧"

    def __init__(self, master, settings: dict, **kwargs):
        super().__init__(master, corner_radius=0, fg_color="transparent", **kwargs)
        self.settings = settings
        self._build_ui()

    def _build_ui(self):
        """Override in subclass to build the tool UI."""
        raise NotImplementedError

    # ── Shared helpers ────────────────────────────────────────────────────────

    def make_input_box(self, parent, height=180, placeholder="Paste input here...") -> ctk.CTkTextbox:
        box = ctk.CTkTextbox(
            parent, height=height,
            font=make_code_font(self.settings.get("font_size", 13)),
            wrap="none"
        )
        box.insert("1.0", "")
        bind_ctrl_a(box)
        return box

    def make_output_box(self, parent, height=180) -> ctk.CTkTextbox:
        box = ctk.CTkTextbox(
            parent, height=height,
            font=make_code_font(self.settings.get("font_size", 13)),
            wrap="none"
        )
        bind_ctrl_a(box)
        return box

    def make_action_row(self, parent, buttons: list) -> ctk.CTkFrame:
        """
        buttons: list of (label, command, [style])
        style: 'primary' | 'secondary' | 'danger'
        """
        row = ctk.CTkFrame(parent, fg_color="transparent")
        colors = {
            "primary": ("#2563EB", "#1D4ED8"),
            "secondary": ("gray70", "gray30"),
            "danger": ("#DC2626", "#B91C1C"),
        }
        for item in buttons:
            label, cmd = item[0], item[1]
            style = item[2] if len(item) > 2 else "primary"
            fg, hover = colors.get(style, colors["primary"])
            ctk.CTkButton(
                row, text=label, command=cmd,
                fg_color=fg, hover_color=hover,
                height=32, corner_radius=6
            ).pack(side="left", padx=4, pady=4)
        return row

    def make_section_label(self, parent, text: str) -> ctk.CTkLabel:
        return ctk.CTkLabel(
            parent, text=text,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=("gray40", "gray60")
        )

    def copy_output(self, textbox: ctk.CTkTextbox):
        text = get_textbox_content(textbox)
        if text.strip():
            copy_to_clipboard(self, text)
            self.show_toast("Copied to clipboard!")

    def show_toast(self, message: str):
        """Brief status message — uses a non-blocking label flash."""
        if hasattr(self, "_status_label"):
            self._status_label.configure(text=f"✓ {message}", text_color="#22C55E")
            self.after(2500, lambda: self._status_label.configure(text=""))

    def show_error(self, title: str, message: str):
        CTkMessagebox(title=title, message=message, icon="cancel")

    def show_confirm(self, title: str, message: str) -> bool:
        msg = CTkMessagebox(title=title, message=message, icon="question", option_1="Yes", option_2="No")
        return msg.get() == "Yes"

    def get_input(self, textbox: ctk.CTkTextbox) -> str:
        return get_textbox_content(textbox)

    def set_output(self, textbox: ctk.CTkTextbox, text: str):
        set_textbox_content(textbox, text)
