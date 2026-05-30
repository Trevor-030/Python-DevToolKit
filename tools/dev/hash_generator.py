"""
tools/dev/hash_generator.py
"""
import hashlib
import hmac
import customtkinter as ctk
from tools.base_tool import BaseTool
from utils import copy_to_clipboard


ALGORITHMS = ["MD5", "SHA-1", "SHA-256", "SHA-384", "SHA-512", "SHA3-256", "BLAKE2b"]


class HashGenerator(BaseTool):
    TITLE = "Hash Generator"
    DESCRIPTION = "Generate cryptographic hashes from text or files"
    ICON = "#"

    def _build_ui(self):
        self.columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(header, text=f"{self.ICON}  {self.TITLE}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")

        # Input
        self.make_section_label(self, "Input Text").grid(row=1, column=0, sticky="w", padx=16)
        self.input_box = self.make_input_box(self, height=120)
        self.input_box.grid(row=2, column=0, sticky="ew", padx=16, pady=4)
        self.input_box._textbox.bind("<KeyRelease>", lambda e: self.hash_all())

        # HMAC secret (optional)
        hmac_row = ctk.CTkFrame(self, fg_color="transparent")
        hmac_row.grid(row=3, column=0, sticky="ew", padx=16, pady=4)
        hmac_row.columnconfigure(1, weight=1)
        ctk.CTkLabel(hmac_row, text="HMAC Secret (optional):", width=170).grid(row=0, column=0)
        self.hmac_entry = ctk.CTkEntry(hmac_row, placeholder_text="Leave blank for plain hash")
        self.hmac_entry.grid(row=0, column=1, sticky="ew", padx=(8, 0))
        self.hmac_entry.bind("<KeyRelease>", lambda e: self.hash_all())

        # Encoding
        enc_row = ctk.CTkFrame(self, fg_color="transparent")
        enc_row.grid(row=4, column=0, sticky="ew", padx=16, pady=4)
        ctk.CTkLabel(enc_row, text="Encoding:").pack(side="left", padx=(0, 8))
        self._encoding = ctk.StringVar(value="UTF-8")
        ctk.CTkOptionMenu(enc_row, values=["UTF-8", "ASCII", "Latin-1"],
                          variable=self._encoding, width=100,
                          command=lambda _: self.hash_all()).pack(side="left")
        ctk.CTkButton(enc_row, text="Hash", command=self.hash_all, height=32).pack(side="right")

        # Results — one row per algorithm
        self.make_section_label(self, "Hashes").grid(row=5, column=0, sticky="w", padx=16, pady=(8, 0))
        results_frame = ctk.CTkScrollableFrame(self, height=280)
        results_frame.grid(row=6, column=0, sticky="ew", padx=16, pady=4)
        results_frame.columnconfigure(1, weight=1)

        self._hash_vars = {}
        for i, algo in enumerate(ALGORITHMS):
            ctk.CTkLabel(results_frame, text=algo, width=90,
                         font=ctk.CTkFont(weight="bold")).grid(row=i, column=0, sticky="w", padx=(4, 8), pady=3)
            var = ctk.StringVar(value="—")
            entry = ctk.CTkEntry(results_frame, textvariable=var, state="readonly")
            entry.grid(row=i, column=1, sticky="ew", padx=(0, 4), pady=3)
            copy_btn = ctk.CTkButton(results_frame, text="Copy", width=55, height=26,
                                     fg_color="gray30", hover_color="gray20",
                                     command=lambda v=var: copy_to_clipboard(self, v.get()))
            copy_btn.grid(row=i, column=2, padx=4, pady=3)
            self._hash_vars[algo] = var

        # Status
        self._status_label = ctk.CTkLabel(self, text="")
        self._status_label.grid(row=7, column=0, sticky="w", padx=16, pady=(4, 12))

    def hash_all(self):
        raw = self.get_input(self.input_box)
        if not raw:
            for var in self._hash_vars.values():
                var.set("—")
            return
        secret = self.hmac_entry.get().strip()
        try:
            enc = self._encoding.get().lower().replace("-", "")
            data = raw.encode(enc)
        except (LookupError, UnicodeEncodeError) as e:
            self.show_error("Encoding error", str(e))
            return

        def compute(algo: str) -> str:
            name = algo.lower().replace("-", "").replace("3", "3_")
            # normalise
            name_map = {"md5": "md5", "sha1": "sha1", "sha256": "sha256",
                        "sha384": "sha384", "sha512": "sha512",
                        "sha3_256": "sha3_256", "blake2b": "blake2b"}
            key = algo.lower().replace("-", "").replace("3-", "3_")
            hname = name_map.get(key, key)
            if secret:
                h = hmac.new(secret.encode(), data, hname)
                return h.hexdigest()
            else:
                return hashlib.new(hname, data).hexdigest()

        algo_map = {
            "MD5": "md5", "SHA-1": "sha1", "SHA-256": "sha256",
            "SHA-384": "sha384", "SHA-512": "sha512",
            "SHA3-256": "sha3_256", "BLAKE2b": "blake2b",
        }
        for algo, hname in algo_map.items():
            try:
                if secret:
                    result = hmac.new(secret.encode(), data, hname).hexdigest()
                else:
                    result = hashlib.new(hname, data).hexdigest()
                self._hash_vars[algo].set(result)
            except Exception as e:
                self._hash_vars[algo].set(f"Error: {e}")
        self.show_toast("Hashes computed!")
