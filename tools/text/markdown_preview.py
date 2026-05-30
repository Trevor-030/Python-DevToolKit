"""
tools/text/markdown_preview.py
"""
import tkinter as tk
import customtkinter as ctk
from tools.base_tool import BaseTool


class MarkdownPreview(BaseTool):
    TITLE = "Markdown Preview"
    DESCRIPTION = "Write and preview Markdown in real time"
    ICON = "MD"

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(header, text=f"📝  {self.TITLE}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")

        # Toolbar
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(row=1, column=0, sticky="ew", padx=16, pady=4)
        for label, insert in [
            ("B", "**bold**"), ("I", "_italic_"), ("H1", "# Heading"),
            ("Link", "[text](url)"), ("Code", "`code`"), ("Block", "```\ncode\n```"),
        ]:
            ctk.CTkButton(toolbar, text=label, width=50, height=28,
                          fg_color="gray30", hover_color="gray20",
                          command=lambda t=insert: self._insert_snippet(t)
                          ).pack(side="left", padx=2)

        # Split pane: editor left, preview right
        panes = ctk.CTkFrame(self, fg_color="transparent")
        panes.grid(row=2, column=0, sticky="nsew", padx=16, pady=4)
        panes.columnconfigure((0, 1), weight=1)
        panes.rowconfigure(1, weight=1)

        ctk.CTkLabel(panes, text="Editor", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", padx=4)
        ctk.CTkLabel(panes, text="Preview", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", padx=4)

        self.editor = self.make_input_box(panes, height=400)
        self.editor.grid(row=1, column=0, sticky="nsew", padx=(0, 4))
        self.editor._textbox.bind("<KeyRelease>", lambda e: self._update_preview())

        self.preview = self.make_output_box(panes, height=400)
        self.preview.grid(row=1, column=1, sticky="nsew", padx=(4, 0))

        # Insert sample
        sample = "# Hello, DevToolbox!\n\nThis is **bold** and _italic_ text.\n\n- Item 1\n- Item 2\n\n`inline code`\n\n```python\nprint('Hello World')\n```\n"
        self.editor.insert("1.0", sample)
        self._update_preview()

        status_bar = ctk.CTkFrame(self, fg_color="transparent")
        status_bar.grid(row=3, column=0, sticky="ew", padx=16, pady=(4, 12))
        self._status_label = ctk.CTkLabel(status_bar, text="")
        self._status_label.pack(side="left")
        ctk.CTkButton(status_bar, text="Copy markdown", width=115,
                      command=lambda: self.copy_output(self.editor),
                      fg_color="gray30", hover_color="gray20", height=28).pack(side="right")

    def _insert_snippet(self, text: str):
        self.editor._textbox.insert(tk.INSERT, text)
        self._update_preview()

    def _update_preview(self):
        """Simple markdown → plain text renderer (no external deps)."""
        raw = self.get_input(self.editor)
        rendered = self._render(raw)
        self.set_output(self.preview, rendered)

    def _render(self, md: str) -> str:
        """Lightweight Markdown → readable text conversion."""
        import re
        lines = []
        in_code_block = False
        for line in md.splitlines():
            if line.startswith("```"):
                in_code_block = not in_code_block
                lines.append("─" * 40 if in_code_block else "─" * 40)
                continue
            if in_code_block:
                lines.append("  " + line)
                continue
            # Headings
            if line.startswith("### "):
                lines.append(f"▸ {line[4:].upper()}")
            elif line.startswith("## "):
                lines.append(f"◈ {line[3:].upper()}")
            elif line.startswith("# "):
                lines.append(f"◆ {line[2:].upper()}")
            # Horizontal rule
            elif re.match(r"^[-*_]{3,}$", line.strip()):
                lines.append("═" * 40)
            # Blockquote
            elif line.startswith("> "):
                lines.append(f"│ {line[2:]}")
            # List items
            elif re.match(r"^[-*+] ", line):
                lines.append(f"  • {line[2:]}")
            elif re.match(r"^\d+\. ", line):
                lines.append(f"  {line}")
            else:
                # Inline: bold, italic, code, links
                processed = line
                processed = re.sub(r"\*\*(.+?)\*\*", lambda m: m.group(1).upper(), processed)
                processed = re.sub(r"__(.+?)__", lambda m: m.group(1).upper(), processed)
                processed = re.sub(r"\*(.+?)\*", lambda m: f"/{m.group(1)}/", processed)
                processed = re.sub(r"_(.+?)_", lambda m: f"/{m.group(1)}/", processed)
                processed = re.sub(r"`(.+?)`", lambda m: f"[{m.group(1)}]", processed)
                processed = re.sub(r"\[(.+?)\]\((.+?)\)", lambda m: f"{m.group(1)} ({m.group(2)})", processed)
                lines.append(processed)
        return "\n".join(lines)
