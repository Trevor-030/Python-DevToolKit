"""
tools/dev/http_client.py
"""
import json
import threading
import customtkinter as ctk
from tools.base_tool import BaseTool

try:
    import httpx
    HAS_HTTPX = True
except ImportError:
    HAS_HTTPX = False

METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"]
STATUS_COLORS = {
    2: "#22C55E",   # 2xx green
    3: "#F59E0B",   # 3xx amber
    4: "#EF4444",   # 4xx red
    5: "#DC2626",   # 5xx dark red
}


class HttpClient(BaseTool):
    TITLE = "HTTP Client"
    DESCRIPTION = "Send HTTP requests and inspect responses"
    ICON = "HTTP"

    def _build_ui(self):
        self.columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(header, text=f"🌐  {self.TITLE}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")
        if not HAS_HTTPX:
            ctk.CTkLabel(header, text="⚠ httpx not installed — pip install httpx",
                         text_color="#EF4444").pack(side="left", padx=12)

        # URL bar
        url_row = ctk.CTkFrame(self, fg_color="transparent")
        url_row.grid(row=1, column=0, sticky="ew", padx=16, pady=4)
        url_row.columnconfigure(1, weight=1)

        self._method = ctk.StringVar(value="GET")
        ctk.CTkOptionMenu(url_row, values=METHODS, variable=self._method,
                          width=90).grid(row=0, column=0, padx=(0, 8))
        self.url_entry = ctk.CTkEntry(url_row, placeholder_text="https://api.example.com/endpoint")
        self.url_entry.grid(row=0, column=1, sticky="ew")
        self._send_btn = ctk.CTkButton(url_row, text="Send", width=80, command=self.send_request)
        self._send_btn.grid(row=0, column=2, padx=(8, 0))

        # Tabs: Headers / Body
        self.tabs = ctk.CTkTabview(self, height=160)
        self.tabs.grid(row=2, column=0, sticky="ew", padx=16, pady=4)
        self.tabs.add("Headers")
        self.tabs.add("Body")
        self.tabs.add("Auth")

        self.headers_box = self.make_input_box(self.tabs.tab("Headers"), height=110,
                                               placeholder='Content-Type: application/json\nAuthorization: Bearer <token>')
        self.headers_box.pack(fill="both", expand=True)

        self.body_box = self.make_input_box(self.tabs.tab("Body"), height=110,
                                            placeholder='{"key": "value"}')
        self.body_box.pack(fill="both", expand=True)

        auth_frame = self.tabs.tab("Auth")
        auth_frame.columnconfigure(1, weight=1)
        ctk.CTkLabel(auth_frame, text="Bearer token:").grid(row=0, column=0, padx=8, pady=8)
        self._auth_entry = ctk.CTkEntry(auth_frame, placeholder_text="Paste token here")
        self._auth_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=8)

        # Response area
        resp_header = ctk.CTkFrame(self, fg_color="transparent")
        resp_header.grid(row=3, column=0, sticky="ew", padx=16, pady=(8, 0))
        self.make_section_label(resp_header, "Response").pack(side="left")
        self._status_badge = ctk.CTkLabel(resp_header, text="", font=ctk.CTkFont(weight="bold"))
        self._status_badge.pack(side="left", padx=12)
        self._time_label = ctk.CTkLabel(resp_header, text="", text_color=("gray40", "gray60"))
        self._time_label.pack(side="right")

        self.response_tabs = ctk.CTkTabview(self, height=220)
        self.response_tabs.grid(row=4, column=0, sticky="nsew", padx=16, pady=4)
        self.rowconfigure(4, weight=1)
        self.response_tabs.add("Body")
        self.response_tabs.add("Headers")

        self.resp_body_box = self.make_output_box(self.response_tabs.tab("Body"), height=180)
        self.resp_body_box.pack(fill="both", expand=True)
        self.resp_headers_box = self.make_output_box(self.response_tabs.tab("Headers"), height=180)
        self.resp_headers_box.pack(fill="both", expand=True)

        # Status
        status_bar = ctk.CTkFrame(self, fg_color="transparent")
        status_bar.grid(row=5, column=0, sticky="ew", padx=16, pady=(4, 12))
        self._status_label = ctk.CTkLabel(status_bar, text="")
        self._status_label.pack(side="left")
        ctk.CTkButton(status_bar, text="Copy response", width=110,
                      command=lambda: self.copy_output(self.resp_body_box),
                      fg_color="gray30", hover_color="gray20", height=28).pack(side="right")

    def _parse_headers(self) -> dict:
        headers = {}
        raw = self.get_input(self.headers_box)
        for line in raw.splitlines():
            if ":" in line:
                k, _, v = line.partition(":")
                headers[k.strip()] = v.strip()
        token = self._auth_entry.get().strip()
        if token:
            headers["Authorization"] = f"Bearer {token}"
        return headers

    def send_request(self):
        if not HAS_HTTPX:
            self.show_error("Missing library", "Please run: pip install httpx")
            return
        url = self.url_entry.get().strip()
        if not url:
            self.show_error("No URL", "Please enter a URL.")
            return
        self._send_btn.configure(state="disabled", text="Sending...")
        self.set_output(self.resp_body_box, "⏳ Waiting for response...")
        threading.Thread(target=self._do_request, args=(url,), daemon=True).start()

    def _do_request(self, url: str):
        import time
        method = self._method.get()
        headers = self._parse_headers()
        body = self.get_input(self.body_box).strip() or None
        try:
            t0 = time.time()
            with httpx.Client(timeout=15) as client:
                resp = client.request(method, url, headers=headers,
                                      content=body.encode() if body else None)
            elapsed = (time.time() - t0) * 1000
            self.after(0, lambda: self._show_response(resp, elapsed))
        except Exception as e:
            self.after(0, lambda: self._show_error_response(str(e)))

    def _show_response(self, resp, elapsed_ms: float):
        # Status badge
        color = STATUS_COLORS.get(resp.status_code // 100, "gray")
        self._status_badge.configure(text=f"{resp.status_code} {resp.reason_phrase}", text_color=color)
        self._time_label.configure(text=f"{elapsed_ms:.0f} ms")

        # Body — pretty print if JSON
        try:
            body = json.dumps(resp.json(), indent=2, ensure_ascii=False)
        except Exception:
            body = resp.text

        self.set_output(self.resp_body_box, body)

        # Response headers
        hdrs = "\n".join(f"{k}: {v}" for k, v in resp.headers.items())
        self.set_output(self.resp_headers_box, hdrs)

        self._send_btn.configure(state="normal", text="Send")
        self.show_toast(f"{resp.status_code} received in {elapsed_ms:.0f}ms")

    def _show_error_response(self, error: str):
        self._status_badge.configure(text="Error", text_color="#EF4444")
        self.set_output(self.resp_body_box, f"❌ Request failed:\n{error}")
        self._send_btn.configure(state="normal", text="Send")
