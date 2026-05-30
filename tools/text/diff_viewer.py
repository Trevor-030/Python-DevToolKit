"""
tools/text/diff_viewer.py
"""
import difflib
import customtkinter as ctk
from tools.base_tool import BaseTool


class DiffViewer(BaseTool):
    TITLE = "Diff Viewer"
    DESCRIPTION = "Compare two texts side by side"
    ICON = "⟺"

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)
        self.rowconfigure(4, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(header, text=f"{self.ICON}  {self.TITLE}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")

        # Two input panes
        inputs = ctk.CTkFrame(self, fg_color="transparent")
        inputs.grid(row=1, column=0, sticky="ew", padx=16, pady=4)
        inputs.columnconfigure((0, 1), weight=1)
        ctk.CTkLabel(inputs, text="Text A", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", padx=4)
        ctk.CTkLabel(inputs, text="Text B", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", padx=4)

        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.grid(row=2, column=0, sticky="nsew", padx=16, pady=4)
        input_frame.columnconfigure((0, 1), weight=1)
        input_frame.rowconfigure(0, weight=1)

        self.left_box = self.make_input_box(input_frame, height=180)
        self.left_box.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
        self.right_box = self.make_input_box(input_frame, height=180)
        self.right_box.grid(row=0, column=1, sticky="nsew", padx=(4, 0))

        # Options
        opts = ctk.CTkFrame(self, fg_color="transparent")
        opts.grid(row=3, column=0, sticky="ew", padx=16, pady=4)
        self._mode = ctk.StringVar(value="Unified")
        ctk.CTkLabel(opts, text="Mode:").pack(side="left", padx=(0, 4))
        ctk.CTkOptionMenu(opts, values=["Unified", "Context", "ndiff"],
                          variable=self._mode, width=100).pack(side="left", padx=4)
        self._context_lines = ctk.IntVar(value=3)
        ctk.CTkLabel(opts, text="Context lines:").pack(side="left", padx=(12, 4))
        ctk.CTkOptionMenu(opts, values=["1", "2", "3", "5", "10"],
                          command=lambda v: self._context_lines.set(int(v)),
                          width=60).pack(side="left")
        actions = self.make_action_row(opts, [("Compare", self.compare), ("Clear", self.clear, "secondary")])
        actions.pack(side="right")

        # Output
        self.make_section_label(self, "Diff output").grid(row=3, column=0, sticky="w", padx=16, pady=(54, 0))
        self.output_box = self.make_output_box(self, height=200)
        self.output_box.grid(row=4, column=0, sticky="nsew", padx=16, pady=4)

        status_bar = ctk.CTkFrame(self, fg_color="transparent")
        status_bar.grid(row=5, column=0, sticky="ew", padx=16, pady=(4, 12))
        self._status_label = ctk.CTkLabel(status_bar, text="")
        self._status_label.pack(side="left")
        ctk.CTkButton(status_bar, text="Copy diff", width=90,
                      command=lambda: self.copy_output(self.output_box),
                      fg_color="gray30", hover_color="gray20", height=28).pack(side="right")

    def compare(self):
        a = self.get_input(self.left_box).splitlines(keepends=True)
        b = self.get_input(self.right_box).splitlines(keepends=True)
        if not a and not b:
            self.show_error("Empty input", "Please enter text in both panes.")
            return
        mode = self._mode.get()
        n = self._context_lines.get()
        if mode == "Unified":
            diff = list(difflib.unified_diff(a, b, fromfile="Text A", tofile="Text B", n=n))
        elif mode == "Context":
            diff = list(difflib.context_diff(a, b, fromfile="Text A", tofile="Text B", n=n))
        else:
            diff = list(difflib.ndiff(a, b))

        if not diff:
            self.set_output(self.output_box, "✅ Texts are identical — no differences found.")
            self.show_toast("No differences!")
        else:
            result = "".join(diff)
            self.set_output(self.output_box, result)
            adds = sum(1 for l in diff if l.startswith("+") and not l.startswith("+++"))
            dels = sum(1 for l in diff if l.startswith("-") and not l.startswith("---"))
            self.show_toast(f"+{adds} additions, -{dels} deletions")

    def clear(self):
        for box in (self.left_box, self.right_box, self.output_box):
            box.configure(state="normal")
            box.delete("1.0", "end")
