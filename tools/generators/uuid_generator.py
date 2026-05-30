"""
tools/generators/uuid_generator.py
"""
import uuid
import customtkinter as ctk
from tools.base_tool import BaseTool
from utils import copy_to_clipboard


class UuidGenerator(BaseTool):
    TITLE = "UUID Generator"
    DESCRIPTION = "Generate UUIDs v1, v4, v5 and more"
    ICON = "ID"

    def _build_ui(self):
        self.columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(header, text=f"🆔  {self.TITLE}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")

        # Options
        opts = ctk.CTkFrame(self, fg_color="transparent")
        opts.grid(row=1, column=0, sticky="ew", padx=16, pady=8)
        ctk.CTkLabel(opts, text="Version:").pack(side="left", padx=(0, 4))
        self._version = ctk.StringVar(value="v4 (random)")
        ctk.CTkOptionMenu(opts, values=["v1 (time-based)", "v4 (random)", "v5 (SHA-1 namespace)"],
                          variable=self._version, width=180).pack(side="left", padx=4)
        ctk.CTkLabel(opts, text="Count:").pack(side="left", padx=(16, 4))
        self._count = ctk.StringVar(value="1")
        ctk.CTkOptionMenu(opts, values=["1", "5", "10", "25", "50", "100"],
                          variable=self._count, width=70).pack(side="left", padx=4)
        self._uppercase = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(opts, text="Uppercase", variable=self._uppercase).pack(side="left", padx=12)
        self._no_hyphens = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(opts, text="No hyphens", variable=self._no_hyphens).pack(side="left", padx=4)

        # v5 namespace (shown conditionally)
        v5_frame = ctk.CTkFrame(self, fg_color="transparent")
        v5_frame.grid(row=2, column=0, sticky="ew", padx=16, pady=4)
        v5_frame.columnconfigure(2, weight=1)
        ctk.CTkLabel(v5_frame, text="Namespace (v5):").pack(side="left", padx=(0, 8))
        self._ns = ctk.StringVar(value="DNS")
        ctk.CTkOptionMenu(v5_frame, values=["DNS", "URL", "OID", "X500"],
                          variable=self._ns, width=80).pack(side="left", padx=4)
        ctk.CTkLabel(v5_frame, text="Name:").pack(side="left", padx=(8, 4))
        self._v5_name = ctk.CTkEntry(v5_frame, placeholder_text="e.g. example.com")
        self._v5_name.pack(side="left", fill="x", expand=True, padx=4)

        actions = self.make_action_row(self, [
            ("Generate", self.generate),
            ("Clear", self.clear, "secondary"),
        ])
        actions.grid(row=3, column=0, sticky="w", padx=12, pady=4)

        self.make_section_label(self, "Generated UUIDs").grid(row=4, column=0, sticky="w", padx=16)
        self.output_box = self.make_output_box(self, height=320)
        self.output_box.grid(row=5, column=0, sticky="ew", padx=16, pady=4)

        status_bar = ctk.CTkFrame(self, fg_color="transparent")
        status_bar.grid(row=6, column=0, sticky="ew", padx=16, pady=(4, 12))
        self._status_label = ctk.CTkLabel(status_bar, text="")
        self._status_label.pack(side="left")
        ctk.CTkButton(status_bar, text="Copy all", width=90,
                      command=lambda: self.copy_output(self.output_box),
                      fg_color="gray30", hover_color="gray20", height=28).pack(side="right")

    def _gen_one(self) -> str:
        ns_map = {
            "DNS": uuid.NAMESPACE_DNS, "URL": uuid.NAMESPACE_URL,
            "OID": uuid.NAMESPACE_OID, "X500": uuid.NAMESPACE_X500,
        }
        ver = self._version.get()
        if ver.startswith("v1"):
            result = str(uuid.uuid1())
        elif ver.startswith("v5"):
            name = self._v5_name.get().strip() or "example.com"
            ns = ns_map.get(self._ns.get(), uuid.NAMESPACE_DNS)
            result = str(uuid.uuid5(ns, name))
        else:
            result = str(uuid.uuid4())
        if self._no_hyphens.get():
            result = result.replace("-", "")
        if self._uppercase.get():
            result = result.upper()
        return result

    def generate(self):
        count = int(self._count.get())
        uuids = [self._gen_one() for _ in range(count)]
        self.set_output(self.output_box, "\n".join(uuids))
        self.show_toast(f"Generated {count} UUID{'s' if count > 1 else ''}!")

    def clear(self):
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
