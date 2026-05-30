"""
tools/dev/jwt_decoder.py
"""
import json
import base64
import customtkinter as ctk
from tools.base_tool import BaseTool


def _b64_decode(data: str) -> str:
    """Decode base64url without padding."""
    data += "=" * (-len(data) % 4)
    decoded = base64.urlsafe_b64decode(data)
    return decoded.decode("utf-8", errors="replace")


class JwtDecoder(BaseTool):
    TITLE = "JWT Decoder"
    DESCRIPTION = "Decode and inspect JSON Web Tokens"
    ICON = "JWT"

    def _build_ui(self):
        self.columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(header, text=f"🔑  {self.TITLE}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")

        # Token input
        self.make_section_label(self, "JWT Token").grid(row=1, column=0, sticky="w", padx=16)
        self.token_box = self.make_input_box(self, height=80)
        self.token_box.grid(row=2, column=0, sticky="ew", padx=16, pady=4)
        self.token_box._textbox.bind("<KeyRelease>", lambda e: self.decode())

        actions = self.make_action_row(self, [
            ("Decode", self.decode),
            ("Clear", self.clear_all, "secondary"),
        ])
        actions.grid(row=3, column=0, sticky="w", padx=12, pady=4)

        # Three-pane output: header | payload | signature
        panes = ctk.CTkFrame(self, fg_color="transparent")
        panes.grid(row=4, column=0, sticky="nsew", padx=16, pady=4)
        panes.columnconfigure((0, 1, 2), weight=1)
        self.rowconfigure(4, weight=1)

        self._header_box = self._make_pane(panes, "Header", 0)
        self._payload_box = self._make_pane(panes, "Payload", 1)
        self._sig_box = self._make_pane(panes, "Signature", 2)

        # Validity indicator
        self._validity_label = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=13))
        self._validity_label.grid(row=5, column=0, sticky="w", padx=16, pady=(4, 4))

        self._status_label = ctk.CTkLabel(self, text="")
        self._status_label.grid(row=6, column=0, sticky="w", padx=16, pady=(0, 12))

    def _make_pane(self, parent, title, col):
        ctk.CTkLabel(parent, text=title,
                     font=ctk.CTkFont(weight="bold")).grid(row=0, column=col, sticky="w", padx=6, pady=(4, 2))
        box = self.make_output_box(parent, height=220)
        box.grid(row=1, column=col, sticky="nsew", padx=6, pady=4)
        return box

    def decode(self):
        token = self.get_input(self.token_box).strip().replace("\n", "").replace(" ", "")
        if not token:
            return
        parts = token.split(".")
        if len(parts) != 3:
            self._validity_label.configure(text="⚠ Not a valid JWT (expected 3 parts)", text_color="#EF4444")
            return
        try:
            header_raw = json.loads(_b64_decode(parts[0]))
            payload_raw = json.loads(_b64_decode(parts[1]))
            sig = parts[2]

            self.set_output(self._header_box, json.dumps(header_raw, indent=2))
            self.set_output(self._payload_box, json.dumps(payload_raw, indent=2))
            self.set_output(self._sig_box, sig)

            # Check expiry if 'exp' present
            import time
            if "exp" in payload_raw:
                exp = payload_raw["exp"]
                now = time.time()
                if now > exp:
                    import datetime
                    exp_dt = datetime.datetime.fromtimestamp(exp).strftime("%Y-%m-%d %H:%M:%S")
                    self._validity_label.configure(
                        text=f"⚠ Token EXPIRED at {exp_dt}", text_color="#EF4444")
                else:
                    import datetime
                    exp_dt = datetime.datetime.fromtimestamp(exp).strftime("%Y-%m-%d %H:%M:%S")
                    self._validity_label.configure(
                        text=f"✅ Token valid · expires {exp_dt}", text_color="#22C55E")
            else:
                self._validity_label.configure(
                    text="✅ Decoded (no expiry claim)", text_color="#22C55E")
        except Exception as e:
            self._validity_label.configure(text=f"⚠ Decode error: {e}", text_color="#EF4444")

    def clear_all(self):
        self.token_box.delete("1.0", "end")
        for box in (self._header_box, self._payload_box, self._sig_box):
            self.set_output(box, "")
        self._validity_label.configure(text="")
