"""
tools/dev/json_formatter.py
"""
import json
import customtkinter as ctk
from tools.base_tool import BaseTool


class JsonFormatter(BaseTool):
    TITLE = "JSON Formatter"
    DESCRIPTION = "Format, validate and minify JSON"
    ICON = "{ }"

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self.rowconfigure(3, weight=1)

        # ── Header ────────────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 4))
        ctk.CTkLabel(header, text=f"{self.ICON}  {self.TITLE}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")
        ctk.CTkLabel(header, text=self.DESCRIPTION,
                     text_color=("gray40", "gray60")).pack(side="left", padx=12)

        # ── Input ─────────────────────────────────────────────────────────────
        self.make_section_label(self, "Input JSON").grid(row=0, column=0, sticky="w", padx=16, pady=(60, 0))
        self.input_box = self.make_input_box(self, height=200, placeholder='{"key": "value"}')
        self.input_box.grid(row=1, column=0, sticky="nsew", padx=16, pady=4)

        # ── Options + Actions ─────────────────────────────────────────────────
        opts = ctk.CTkFrame(self, fg_color="transparent")
        opts.grid(row=2, column=0, sticky="ew", padx=16, pady=4)

        ctk.CTkLabel(opts, text="Indent:").pack(side="left", padx=(0, 4))
        self.indent_var = ctk.StringVar(value="2")
        ctk.CTkOptionMenu(opts, values=["2", "4", "Tab"], variable=self.indent_var,
                          width=70).pack(side="left", padx=4)
        ctk.CTkSwitch(opts, text="Sort keys", variable=ctk.BooleanVar(value=False),
                      onvalue=True, offvalue=False,
                      command=self._on_sort_toggle).pack(side="left", padx=12)
        self._sort_keys = False

        row = self.make_action_row(opts, [
            ("Format", self.format_json),
            ("Minify", self.minify_json),
            ("Validate", self.validate_json),
            ("Clear", self.clear, "secondary"),
        ])
        row.pack(side="right")

        # ── Output ────────────────────────────────────────────────────────────
        self.make_section_label(self, "Output").grid(row=2, column=0, sticky="w", padx=16, pady=(44, 0))
        self.output_box = self.make_output_box(self, height=200)
        self.output_box.grid(row=3, column=0, sticky="nsew", padx=16, pady=4)

        # ── Status bar ────────────────────────────────────────────────────────
        status_bar = ctk.CTkFrame(self, fg_color="transparent")
        status_bar.grid(row=4, column=0, sticky="ew", padx=16, pady=(4, 12))
        self._status_label = ctk.CTkLabel(status_bar, text="")
        self._status_label.pack(side="left")
        ctk.CTkButton(status_bar, text="Copy output", width=100,
                      command=lambda: self.copy_output(self.output_box),
                      fg_color="gray30", hover_color="gray20",
                      height=28).pack(side="right")

    def _on_sort_toggle(self):
        self._sort_keys = not self._sort_keys

    def _parse_input(self):
        raw = self.get_input(self.input_box).strip()
        if not raw:
            self.show_error("Empty input", "Please paste some JSON first.")
            return None
        try:
            return json.loads(raw)
        except json.JSONDecodeError as e:
            self.show_error("Invalid JSON", str(e))
            return None

    def _get_indent(self):
        v = self.indent_var.get()
        return "\t" if v == "Tab" else int(v)

    def format_json(self):
        data = self._parse_input()
        if data is None:
            return
        result = json.dumps(data, indent=self._get_indent(), sort_keys=self._sort_keys, ensure_ascii=False)
        self.set_output(self.output_box, result)
        self.show_toast("Formatted!")

    def minify_json(self):
        data = self._parse_input()
        if data is None:
            return
        result = json.dumps(data, separators=(",", ":"), sort_keys=self._sort_keys, ensure_ascii=False)
        self.set_output(self.output_box, result)
        self.show_toast("Minified!")

    def validate_json(self):
        data = self._parse_input()
        if data is None:
            return
        keys = len(data) if isinstance(data, dict) else len(data) if isinstance(data, list) else "N/A"
        self.set_output(self.output_box, f"✅ Valid JSON\nType: {type(data).__name__}\nTop-level keys/items: {keys}")
        self.show_toast("Valid JSON!")

    def clear(self):
        self.input_box.delete("1.0", "end")
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
