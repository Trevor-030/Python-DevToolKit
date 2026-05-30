"""
tools/generators/password_generator.py
"""
import secrets
import string
import customtkinter as ctk
from tools.base_tool import BaseTool
from utils import copy_to_clipboard


class PasswordGenerator(BaseTool):
    TITLE = "Password Generator"
    DESCRIPTION = "Generate strong, secure passwords"
    ICON = "🔒"

    def _build_ui(self):
        self.columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(header, text=f"🔒  {self.TITLE}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")

        # Length slider
        len_frame = ctk.CTkFrame(self, fg_color="transparent")
        len_frame.grid(row=1, column=0, sticky="ew", padx=16, pady=8)
        ctk.CTkLabel(len_frame, text="Length:").pack(side="left", padx=(0, 8))
        self._length_val = ctk.CTkLabel(len_frame, text="20", width=30)
        self._length_val.pack(side="left")
        self._length = ctk.CTkSlider(len_frame, from_=4, to=128, number_of_steps=124,
                                     command=self._update_length)
        self._length.set(20)
        self._length.pack(side="left", fill="x", expand=True, padx=8)

        # Character sets
        chars_frame = ctk.CTkFrame(self, fg_color="transparent")
        chars_frame.grid(row=2, column=0, sticky="ew", padx=16, pady=4)
        ctk.CTkLabel(chars_frame, text="Include:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(0, 12))
        self._use_upper = ctk.BooleanVar(value=True)
        self._use_lower = ctk.BooleanVar(value=True)
        self._use_digits = ctk.BooleanVar(value=True)
        self._use_symbols = ctk.BooleanVar(value=True)
        for text, var in [("Uppercase", self._use_upper), ("Lowercase", self._use_lower),
                           ("Digits", self._use_digits), ("Symbols", self._use_symbols)]:
            ctk.CTkCheckBox(chars_frame, text=text, variable=var).pack(side="left", padx=6)

        # Extra options
        extra_frame = ctk.CTkFrame(self, fg_color="transparent")
        extra_frame.grid(row=3, column=0, sticky="ew", padx=16, pady=4)
        self._exclude_ambig = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(extra_frame, text="Exclude ambiguous (0Ol1I)", variable=self._exclude_ambig).pack(side="left", padx=(0, 16))
        ctk.CTkLabel(extra_frame, text="Custom exclude:").pack(side="left", padx=(0, 4))
        self._custom_exclude = ctk.CTkEntry(extra_frame, placeholder_text="chars to exclude", width=140)
        self._custom_exclude.pack(side="left")

        # Count
        count_frame = ctk.CTkFrame(self, fg_color="transparent")
        count_frame.grid(row=4, column=0, sticky="ew", padx=16, pady=4)
        ctk.CTkLabel(count_frame, text="Generate:").pack(side="left", padx=(0, 4))
        self._count = ctk.StringVar(value="1")
        ctk.CTkOptionMenu(count_frame, values=["1", "5", "10", "20"],
                          variable=self._count, width=70).pack(side="left", padx=4)
        ctk.CTkLabel(count_frame, text="passwords").pack(side="left")

        actions = self.make_action_row(self, [
            ("Generate", self.generate),
            ("Clear", self.clear, "secondary"),
        ])
        actions.grid(row=5, column=0, sticky="w", padx=12, pady=4)

        self.make_section_label(self, "Generated passwords").grid(row=6, column=0, sticky="w", padx=16)
        self.output_box = self.make_output_box(self, height=280)
        self.output_box.grid(row=7, column=0, sticky="ew", padx=16, pady=4)

        # Strength meter
        strength_row = ctk.CTkFrame(self, fg_color="transparent")
        strength_row.grid(row=8, column=0, sticky="ew", padx=16, pady=4)
        ctk.CTkLabel(strength_row, text="Strength:").pack(side="left", padx=(0, 8))
        self._strength_bar = ctk.CTkProgressBar(strength_row, width=200)
        self._strength_bar.set(0)
        self._strength_bar.pack(side="left")
        self._strength_label = ctk.CTkLabel(strength_row, text="")
        self._strength_label.pack(side="left", padx=8)

        status_bar = ctk.CTkFrame(self, fg_color="transparent")
        status_bar.grid(row=9, column=0, sticky="ew", padx=16, pady=(4, 12))
        self._status_label = ctk.CTkLabel(status_bar, text="")
        self._status_label.pack(side="left")
        ctk.CTkButton(status_bar, text="Copy all", width=90,
                      command=lambda: self.copy_output(self.output_box),
                      fg_color="gray30", hover_color="gray20", height=28).pack(side="right")

    def _update_length(self, val):
        self._length_val.configure(text=str(int(val)))

    def _build_charset(self) -> str:
        charset = ""
        if self._use_upper.get():
            charset += string.ascii_uppercase
        if self._use_lower.get():
            charset += string.ascii_lowercase
        if self._use_digits.get():
            charset += string.digits
        if self._use_symbols.get():
            charset += string.punctuation
        if self._exclude_ambig.get():
            for c in "0Ol1I|`":
                charset = charset.replace(c, "")
        for c in self._custom_exclude.get():
            charset = charset.replace(c, "")
        return charset

    def _strength(self, pwd: str) -> tuple:
        import math
        charset_size = len(set(pwd))
        entropy = len(pwd) * math.log2(max(charset_size, 2))
        if entropy < 40:
            return 0.2, "Weak", "#EF4444"
        elif entropy < 60:
            return 0.5, "Fair", "#F59E0B"
        elif entropy < 80:
            return 0.75, "Strong", "#22C55E"
        else:
            return 1.0, "Very Strong", "#16A34A"

    def generate(self):
        charset = self._build_charset()
        if not charset:
            self.show_error("No character set", "Please select at least one character type.")
            return
        length = int(self._length.get())
        count = int(self._count.get())
        passwords = ["".join(secrets.choice(charset) for _ in range(length)) for _ in range(count)]
        self.set_output(self.output_box, "\n".join(passwords))
        # Show strength for first password
        val, label, color = self._strength(passwords[0])
        self._strength_bar.set(val)
        self._strength_bar.configure(progress_color=color)
        self._strength_label.configure(text=label, text_color=color)
        self.show_toast(f"Generated {count} password{'s' if count > 1 else ''}!")

    def clear(self):
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
        self._strength_bar.set(0)
        self._strength_label.configure(text="")
