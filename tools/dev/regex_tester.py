"""
tools/dev/regex_tester.py
"""
import re
import customtkinter as ctk
from tools.base_tool import BaseTool


class RegexTester(BaseTool):
    TITLE = "Regex Tester"
    DESCRIPTION = "Test regular expressions with live match highlighting"
    ICON = ".*"

    def _build_ui(self):
        self.columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(header, text=f"{self.ICON}  {self.TITLE}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")

        # Pattern input
        pattern_row = ctk.CTkFrame(self, fg_color="transparent")
        pattern_row.grid(row=1, column=0, sticky="ew", padx=16, pady=4)
        pattern_row.columnconfigure(1, weight=1)
        ctk.CTkLabel(pattern_row, text="Pattern:", width=70).grid(row=0, column=0, padx=(0, 8))
        self.pattern_entry = ctk.CTkEntry(pattern_row, placeholder_text="Enter regex pattern...")
        self.pattern_entry.grid(row=0, column=1, sticky="ew")
        self.pattern_entry.bind("<KeyRelease>", lambda e: self.run_match())

        # Flags
        flags_row = ctk.CTkFrame(self, fg_color="transparent")
        flags_row.grid(row=2, column=0, sticky="ew", padx=16, pady=4)
        ctk.CTkLabel(flags_row, text="Flags:").pack(side="left", padx=(0, 8))
        self._flag_ignore = ctk.BooleanVar(value=False)
        self._flag_multi = ctk.BooleanVar(value=True)
        self._flag_dot = ctk.BooleanVar(value=False)
        for label, var in [("Ignore case", self._flag_ignore), ("Multiline", self._flag_multi), ("Dot-all", self._flag_dot)]:
            ctk.CTkCheckBox(flags_row, text=label, variable=var,
                            command=self.run_match).pack(side="left", padx=8)

        # Test string
        self.make_section_label(self, "Test String").grid(row=3, column=0, sticky="w", padx=16, pady=(8, 0))
        self.test_box = self.make_input_box(self, height=160)
        self.test_box.grid(row=4, column=0, sticky="ew", padx=16, pady=4)
        self.test_box._textbox.bind("<KeyRelease>", lambda e: self.run_match())

        # Match results
        self.make_section_label(self, "Matches").grid(row=5, column=0, sticky="w", padx=16, pady=(8, 0))
        self.result_box = self.make_output_box(self, height=200)
        self.result_box.grid(row=6, column=0, sticky="ew", padx=16, pady=4)

        # Status
        status_bar = ctk.CTkFrame(self, fg_color="transparent")
        status_bar.grid(row=7, column=0, sticky="ew", padx=16, pady=(4, 12))
        self._status_label = ctk.CTkLabel(status_bar, text="")
        self._status_label.pack(side="left")
        self._match_count_label = ctk.CTkLabel(status_bar, text="", text_color=("gray40", "gray60"))
        self._match_count_label.pack(side="right")

    def _get_flags(self):
        flags = 0
        if self._flag_ignore.get():
            flags |= re.IGNORECASE
        if self._flag_multi.get():
            flags |= re.MULTILINE
        if self._flag_dot.get():
            flags |= re.DOTALL
        return flags

    def run_match(self):
        pattern = self.pattern_entry.get().strip()
        test_str = self.get_input(self.test_box)
        if not pattern or not test_str:
            self.set_output(self.result_box, "")
            self._match_count_label.configure(text="")
            return
        try:
            regex = re.compile(pattern, self._get_flags())
            matches = list(regex.finditer(test_str))
            if not matches:
                self.set_output(self.result_box, "No matches found.")
                self._match_count_label.configure(text="0 matches")
                return
            lines = [f"{'─'*40}", f"  {len(matches)} match{'es' if len(matches) != 1 else ''} found", f"{'─'*40}"]
            for i, m in enumerate(matches, 1):
                lines.append(f"\nMatch {i}: \"{m.group()}\"")
                lines.append(f"  Span: {m.start()}–{m.end()}")
                if m.groups():
                    for j, g in enumerate(m.groups(), 1):
                        lines.append(f"  Group {j}: {g!r}")
                if m.groupdict():
                    for name, val in m.groupdict().items():
                        lines.append(f"  Named '{name}': {val!r}")
            self.set_output(self.result_box, "\n".join(lines))
            self._match_count_label.configure(text=f"{len(matches)} match{'es' if len(matches)!=1 else ''}")
        except re.error as e:
            self.set_output(self.result_box, f"⚠ Regex error: {e}")
            self._match_count_label.configure(text="Error")
