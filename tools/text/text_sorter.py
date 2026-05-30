"""
tools/text/text_sorter.py
"""
import customtkinter as ctk
from tools.base_tool import BaseTool


class TextSorter(BaseTool):
    TITLE = "Text Sorter"
    DESCRIPTION = "Sort, deduplicate and clean lists of text"
    ICON = "⇅"

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self.rowconfigure(4, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(header, text=f"{self.ICON}  {self.TITLE}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")

        self.make_section_label(self, "Input (one item per line)").grid(row=0, column=0, sticky="w", padx=16, pady=(50, 0))
        self.input_box = self.make_input_box(self, height=200)
        self.input_box.grid(row=1, column=0, sticky="nsew", padx=16, pady=4)

        # Options
        opts = ctk.CTkFrame(self, fg_color="transparent")
        opts.grid(row=2, column=0, sticky="ew", padx=16, pady=4)
        self._sort_order = ctk.StringVar(value="A → Z")
        ctk.CTkLabel(opts, text="Sort:").pack(side="left", padx=(0, 4))
        ctk.CTkOptionMenu(opts, values=["A → Z", "Z → A", "Shortest first", "Longest first", "Random"],
                          variable=self._sort_order, width=140).pack(side="left", padx=4)

        self._dedup = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(opts, text="Remove duplicates", variable=self._dedup).pack(side="left", padx=12)
        self._strip = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(opts, text="Trim whitespace", variable=self._strip).pack(side="left", padx=4)
        self._ignore_case = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(opts, text="Ignore case", variable=self._ignore_case).pack(side="left", padx=4)

        actions = self.make_action_row(self, [
            ("Sort", self.do_sort),
            ("Reverse", self.do_reverse),
            ("Clear", self.clear, "secondary"),
        ])
        actions.grid(row=3, column=0, sticky="w", padx=12)

        self.make_section_label(self, "Output").grid(row=3, column=0, sticky="w", padx=16, pady=(40, 0))
        self.output_box = self.make_output_box(self, height=200)
        self.output_box.grid(row=4, column=0, sticky="nsew", padx=16, pady=4)

        status_bar = ctk.CTkFrame(self, fg_color="transparent")
        status_bar.grid(row=5, column=0, sticky="ew", padx=16, pady=(4, 12))
        self._status_label = ctk.CTkLabel(status_bar, text="")
        self._status_label.pack(side="left")
        self._count_label = ctk.CTkLabel(status_bar, text="", text_color=("gray40", "gray60"))
        self._count_label.pack(side="left", padx=12)
        ctk.CTkButton(status_bar, text="Copy output", width=100,
                      command=lambda: self.copy_output(self.output_box),
                      fg_color="gray30", hover_color="gray20", height=28).pack(side="right")

    def _get_lines(self):
        raw = self.get_input(self.input_box)
        lines = raw.splitlines()
        if self._strip.get():
            lines = [l.strip() for l in lines]
        lines = [l for l in lines if l]
        return lines

    def do_sort(self):
        import random
        lines = self._get_lines()
        if not lines:
            return
        key_fn = (lambda x: x.lower()) if self._ignore_case.get() else (lambda x: x)
        order = self._sort_order.get()
        if order == "A → Z":
            lines.sort(key=key_fn)
        elif order == "Z → A":
            lines.sort(key=key_fn, reverse=True)
        elif order == "Shortest first":
            lines.sort(key=len)
        elif order == "Longest first":
            lines.sort(key=len, reverse=True)
        elif order == "Random":
            random.shuffle(lines)

        if self._dedup.get():
            seen = set()
            deduped = []
            for l in lines:
                k = l.lower() if self._ignore_case.get() else l
                if k not in seen:
                    seen.add(k)
                    deduped.append(l)
            removed = len(lines) - len(deduped)
            lines = deduped
            if removed:
                self.show_toast(f"Sorted — {removed} duplicate(s) removed")

        self.set_output(self.output_box, "\n".join(lines))
        self._count_label.configure(text=f"{len(lines)} lines")
        if not self._dedup.get():
            self.show_toast(f"Sorted {len(lines)} lines!")

    def do_reverse(self):
        lines = self._get_lines()
        lines.reverse()
        self.set_output(self.output_box, "\n".join(lines))
        self._count_label.configure(text=f"{len(lines)} lines")
        self.show_toast("Reversed!")

    def clear(self):
        self.input_box.delete("1.0", "end")
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
        self._count_label.configure(text="")
