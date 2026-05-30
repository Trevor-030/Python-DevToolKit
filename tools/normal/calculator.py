"""
tools/normal/calculator.py
"""
import customtkinter as ctk
from tools.base_tool import BaseTool


class Calculator(BaseTool):
    TITLE = "Calculator"
    DESCRIPTION = "Scientific calculator with expression evaluator"
    ICON = "🔢"

    _BUTTONS = [
        ["C", "±", "%", "÷"],
        ["7", "8", "9", "×"],
        ["4", "5", "6", "−"],
        ["1", "2", "3", "+"],
        ["0", ".", "⌫", "="],
        ["sin(", "cos(", "tan(", "√("],
        ["log(", "ln(", "π", "e"],
        ["(", ")", "^", "!"],
    ]

    def _build_ui(self):
        self.columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(header, text=f"🔢  {self.TITLE}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")

        # Display
        disp_frame = ctk.CTkFrame(self, corner_radius=10)
        disp_frame.grid(row=1, column=0, sticky="ew", padx=16, pady=8)
        disp_frame.columnconfigure(0, weight=1)

        self._expr_var = ctk.StringVar(value="")
        self._expr_display = ctk.CTkLabel(disp_frame, textvariable=self._expr_var,
                                          text_color=("gray40", "gray60"), anchor="e",
                                          font=ctk.CTkFont(size=13))
        self._expr_display.grid(row=0, column=0, sticky="ew", padx=12, pady=(8, 0))

        self._result_var = ctk.StringVar(value="0")
        self._result_display = ctk.CTkLabel(disp_frame, textvariable=self._result_var,
                                            anchor="e", font=ctk.CTkFont(size=32, weight="bold"))
        self._result_display.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 12))

        # History entry (type raw expression)
        entry_row = ctk.CTkFrame(self, fg_color="transparent")
        entry_row.grid(row=2, column=0, sticky="ew", padx=16, pady=4)
        entry_row.columnconfigure(0, weight=1)
        self._raw_entry = ctk.CTkEntry(entry_row, placeholder_text="Type expression e.g. sin(30)*2^3")
        self._raw_entry.grid(row=0, column=0, sticky="ew")
        self._raw_entry.bind("<Return>", lambda e: self._eval_raw())

        # Buttons grid
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=3, column=0, sticky="ew", padx=16, pady=8)
        for col in range(4):
            btn_frame.columnconfigure(col, weight=1)

        special_colors = {
            "=": ("#2563EB", "#1D4ED8"),
            "C": ("#DC2626", "#B91C1C"),
            "⌫": ("#F59E0B", "#D97706"),
        }
        for r, row in enumerate(self._BUTTONS):
            for c, label in enumerate(row):
                fg, hover = special_colors.get(label, ("gray25", "gray20"))
                ctk.CTkButton(
                    btn_frame, text=label, height=44,
                    fg_color=fg, hover_color=hover,
                    font=ctk.CTkFont(size=15),
                    command=lambda l=label: self._btn_press(l)
                ).grid(row=r, column=c, padx=2, pady=2, sticky="ew")

        # History
        self.make_section_label(self, "History").grid(row=4, column=0, sticky="w", padx=16, pady=(8, 0))
        self.history_box = self.make_output_box(self, height=120)
        self.history_box.grid(row=5, column=0, sticky="ew", padx=16, pady=4)

        self._status_label = ctk.CTkLabel(self, text="")
        self._status_label.grid(row=6, column=0, sticky="w", padx=16, pady=(4, 12))

        self._expression = ""

    def _btn_press(self, label: str):
        symbol_map = {"×": "*", "÷": "/", "−": "-", "^": "**"}
        if label == "C":
            self._expression = ""
            self._result_var.set("0")
            self._expr_var.set("")
        elif label == "⌫":
            self._expression = self._expression[:-1]
        elif label == "=":
            self._calculate()
            return
        elif label == "±":
            if self._expression:
                self._expression = f"-({self._expression})"
        elif label == "√(":
            self._expression += "sqrt("
        elif label == "π":
            self._expression += "3.14159265358979"
        elif label == "e":
            self._expression += "2.71828182845904"
        elif label == "!":
            self._expression += "factorial("
        else:
            self._expression += symbol_map.get(label, label)
        self._expr_var.set(self._expression)

    def _calculate(self):
        expr = self._expression or self._raw_entry.get().strip()
        if not expr:
            return
        try:
            import math
            safe_env = {
                "sin": lambda x: math.sin(math.radians(x)),
                "cos": lambda x: math.cos(math.radians(x)),
                "tan": lambda x: math.tan(math.radians(x)),
                "sqrt": math.sqrt, "log": math.log10, "ln": math.log,
                "factorial": math.factorial, "abs": abs, "round": round,
                "pi": math.pi, "e": math.e,
            }
            result = eval(expr, {"__builtins__": {}}, safe_env)
            formatted = f"{result:,.10g}"
            self._result_var.set(formatted)
            self._expr_var.set(expr + " =")
            # Add to history
            self.history_box.configure(state="normal")
            self.history_box.insert("end", f"{expr} = {formatted}\n")
            self.history_box.see("end")
            self._expression = formatted
        except ZeroDivisionError:
            self._result_var.set("÷ by zero")
        except Exception as e:
            self._result_var.set("Error")

    def _eval_raw(self):
        self._expression = self._raw_entry.get().strip()
        self._calculate()
        self._raw_entry.delete(0, "end")
