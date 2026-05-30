"""
tools/generators/cron_builder.py
"""
import customtkinter as ctk
from tools.base_tool import BaseTool

try:
    from croniter import croniter
    HAS_CRONITER = True
except ImportError:
    HAS_CRONITER = False

PRESETS = {
    "Every minute": "* * * * *",
    "Every 5 minutes": "*/5 * * * *",
    "Every hour": "0 * * * *",
    "Every day at midnight": "0 0 * * *",
    "Every day at noon": "0 12 * * *",
    "Every Monday 9am": "0 9 * * 1",
    "Every weekday 8am": "0 8 * * 1-5",
    "Every Sunday midnight": "0 0 * * 0",
    "1st of every month": "0 0 1 * *",
    "Every quarter": "0 0 1 */3 *",
    "Every year Jan 1": "0 0 1 1 *",
}


class CronBuilder(BaseTool):
    TITLE = "Cron Builder"
    DESCRIPTION = "Build and preview cron expressions"
    ICON = "⏰"

    def _build_ui(self):
        self.columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(header, text=f"⏰  {self.TITLE}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")
        if not HAS_CRONITER:
            ctk.CTkLabel(header, text="⚠ pip install croniter for next-run preview",
                         text_color="#F59E0B").pack(side="left", padx=12)

        # Presets
        preset_row = ctk.CTkFrame(self, fg_color="transparent")
        preset_row.grid(row=1, column=0, sticky="ew", padx=16, pady=4)
        ctk.CTkLabel(preset_row, text="Presets:").pack(side="left", padx=(0, 8))
        ctk.CTkOptionMenu(preset_row, values=list(PRESETS.keys()),
                          command=self._load_preset, width=220).pack(side="left")

        # Five field entries
        fields_frame = ctk.CTkFrame(self, fg_color="transparent")
        fields_frame.grid(row=2, column=0, sticky="ew", padx=16, pady=8)
        for col, (label, placeholder, default) in enumerate([
            ("Minute", "0-59", "*"), ("Hour", "0-23", "*"),
            ("Day", "1-31", "*"), ("Month", "1-12", "*"), ("Weekday", "0-6", "*"),
        ]):
            fields_frame.columnconfigure(col * 2, weight=0)
            fields_frame.columnconfigure(col * 2 + 1, weight=1)
            sub = ctk.CTkFrame(fields_frame, fg_color="transparent")
            sub.grid(row=0, column=col, padx=6)
            ctk.CTkLabel(sub, text=label, font=ctk.CTkFont(weight="bold")).pack()
            entry = ctk.CTkEntry(sub, width=80, placeholder_text=placeholder)
            entry.insert(0, default)
            entry.pack()
            entry.bind("<KeyRelease>", lambda e: self._update_expression())
            setattr(self, f"_field_{label.lower()}", entry)

        # Expression display
        expr_row = ctk.CTkFrame(self, fg_color="transparent")
        expr_row.grid(row=3, column=0, sticky="ew", padx=16, pady=4)
        expr_row.columnconfigure(1, weight=1)
        ctk.CTkLabel(expr_row, text="Expression:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=(0, 8))
        self._expr_var = ctk.StringVar(value="* * * * *")
        expr_entry = ctk.CTkEntry(expr_row, textvariable=self._expr_var, font=ctk.CTkFont(family="Courier New", size=15))
        expr_entry.grid(row=0, column=1, sticky="ew")
        expr_entry.bind("<KeyRelease>", lambda e: self._parse_manual())
        ctk.CTkButton(expr_row, text="Copy", width=70, height=30,
                      command=lambda: self._copy_expr()).grid(row=0, column=2, padx=(8, 0))

        # Human-readable description
        self._desc_label = ctk.CTkLabel(self, text="", wraplength=600,
                                        text_color=("gray30", "gray70"),
                                        font=ctk.CTkFont(size=13, slant="italic"))
        self._desc_label.grid(row=4, column=0, sticky="w", padx=16, pady=4)

        # Next runs
        self.make_section_label(self, "Next 10 scheduled runs").grid(row=5, column=0, sticky="w", padx=16, pady=(8, 0))
        self.next_runs_box = self.make_output_box(self, height=220)
        self.next_runs_box.grid(row=6, column=0, sticky="ew", padx=16, pady=4)

        self._status_label = ctk.CTkLabel(self, text="")
        self._status_label.grid(row=7, column=0, sticky="w", padx=16, pady=(4, 12))

        self._update_expression()

    def _load_preset(self, name: str):
        expr = PRESETS[name]
        parts = expr.split()
        for label, val in zip(["minute", "hour", "day", "month", "weekday"], parts):
            field = getattr(self, f"_field_{label}")
            field.delete(0, "end")
            field.insert(0, val)
        self._expr_var.set(expr)
        self._show_next_runs(expr)

    def _update_expression(self):
        parts = []
        for label in ["minute", "hour", "day", "month", "weekday"]:
            val = getattr(self, f"_field_{label}").get().strip() or "*"
            parts.append(val)
        expr = " ".join(parts)
        self._expr_var.set(expr)
        self._show_next_runs(expr)

    def _parse_manual(self):
        expr = self._expr_var.get().strip()
        parts = expr.split()
        if len(parts) == 5:
            for label, val in zip(["minute", "hour", "day", "month", "weekday"], parts):
                field = getattr(self, f"_field_{label}")
                field.delete(0, "end")
                field.insert(0, val)
        self._show_next_runs(expr)

    def _show_next_runs(self, expr: str):
        if not HAS_CRONITER:
            self.set_output(self.next_runs_box, "Install croniter to see next runs:\npip install croniter")
            return
        try:
            import datetime
            base = datetime.datetime.now()
            cron = croniter(expr, base)
            runs = []
            for _ in range(10):
                runs.append(cron.get_next(datetime.datetime).strftime("%Y-%m-%d %H:%M:%S  (%A)"))
            self.set_output(self.next_runs_box, "\n".join(runs))
            self._desc_label.configure(text=f"✅ Valid expression: {expr}")
        except Exception as e:
            self.set_output(self.next_runs_box, f"Invalid expression: {e}")
            self._desc_label.configure(text=f"⚠ {e}")

    def _copy_expr(self):
        from utils import copy_to_clipboard
        copy_to_clipboard(self, self._expr_var.get())
        self.show_toast("Expression copied!")
