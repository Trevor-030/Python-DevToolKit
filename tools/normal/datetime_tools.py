"""
tools/normal/datetime_tools.py
"""
import datetime
import time
import customtkinter as ctk
from tools.base_tool import BaseTool
from utils import copy_to_clipboard

TIMEZONES = [
    ("UTC", 0), ("New York (EST)", -5), ("New York (EDT)", -4),
    ("London (GMT)", 0), ("London (BST)", 1), ("Paris (CET)", 1),
    ("Paris (CEST)", 2), ("Moscow (MSK)", 3), ("Dubai (GST)", 4),
    ("India (IST)", 5.5), ("Bangkok (ICT)", 7), ("Singapore (SGT)", 8),
    ("China (CST)", 8), ("Japan (JST)", 9), ("Sydney (AEST)", 10),
    ("Auckland (NZST)", 12),
]


class DateTimeTools(BaseTool):
    TITLE = "Date & Time"
    DESCRIPTION = "Timestamp converter, date diff, world clock"
    ICON = "🕐"

    def _build_ui(self):
        self.columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(header, text=f"🕐  {self.TITLE}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")

        # Tabs
        self.tabs = ctk.CTkTabview(self)
        self.tabs.grid(row=1, column=0, sticky="nsew", padx=16, pady=4)
        self.rowconfigure(1, weight=1)
        for tab in ["Timestamp", "Date Diff", "Age Calc", "World Clock"]:
            self.tabs.add(tab)

        self._build_timestamp_tab()
        self._build_diff_tab()
        self._build_age_tab()
        self._build_clock_tab()

        self._status_label = ctk.CTkLabel(self, text="")
        self._status_label.grid(row=2, column=0, sticky="w", padx=16, pady=(4, 12))

        # Start world clock ticker
        self._tick()

    # ── Timestamp tab ────────────────────────────────────────────────────────
    def _build_timestamp_tab(self):
        tab = self.tabs.tab("Timestamp")
        tab.columnconfigure(0, weight=1)

        ctk.CTkLabel(tab, text="Unix Timestamp", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=(8, 2))
        ts_row = ctk.CTkFrame(tab, fg_color="transparent")
        ts_row.grid(row=1, column=0, sticky="ew")
        ts_row.columnconfigure(0, weight=1)
        self._ts_entry = ctk.CTkEntry(ts_row, placeholder_text="Enter unix timestamp (seconds)")
        self._ts_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkButton(ts_row, text="Now", width=60, command=self._fill_now).grid(row=0, column=1)

        self._ts_result_box = self.make_output_box(tab, height=140)
        self._ts_result_box.grid(row=2, column=0, sticky="ew", pady=4)

        btns = self.make_action_row(tab, [("Convert", self._convert_ts), ("Now", self._convert_now)])
        btns.grid(row=3, column=0, sticky="w")

    def _fill_now(self):
        self._ts_entry.delete(0, "end")
        self._ts_entry.insert(0, str(int(time.time())))
        self._convert_ts()

    def _convert_ts(self):
        raw = self._ts_entry.get().strip()
        if not raw:
            return
        try:
            ts = float(raw)
            dt_utc = datetime.datetime.utcfromtimestamp(ts)
            dt_local = datetime.datetime.fromtimestamp(ts)
            lines = [
                f"UTC:        {dt_utc.strftime('%Y-%m-%d %H:%M:%S')}",
                f"Local:      {dt_local.strftime('%Y-%m-%d %H:%M:%S')}",
                f"ISO 8601:   {dt_utc.isoformat()}Z",
                f"RFC 2822:   {dt_local.strftime('%a, %d %b %Y %H:%M:%S %z')}",
                f"Relative:   {self._relative_time(ts)}",
            ]
            self.set_output(self._ts_result_box, "\n".join(lines))
        except Exception as e:
            self.show_error("Conversion error", str(e))

    def _convert_now(self):
        now = time.time()
        self._ts_entry.delete(0, "end")
        self._ts_entry.insert(0, str(int(now)))
        self._convert_ts()

    def _relative_time(self, ts: float) -> str:
        diff = time.time() - ts
        if abs(diff) < 60:
            return "just now"
        elif abs(diff) < 3600:
            return f"{int(abs(diff)//60)} minutes {'ago' if diff > 0 else 'from now'}"
        elif abs(diff) < 86400:
            return f"{int(abs(diff)//3600)} hours {'ago' if diff > 0 else 'from now'}"
        else:
            return f"{int(abs(diff)//86400)} days {'ago' if diff > 0 else 'from now'}"

    # ── Date diff tab ────────────────────────────────────────────────────────
    def _build_diff_tab(self):
        tab = self.tabs.tab("Date Diff")
        tab.columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(tab, text="Date A", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=(8, 2), padx=4)
        ctk.CTkLabel(tab, text="Date B", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", pady=(8, 2), padx=4)
        self._date_a = ctk.CTkEntry(tab, placeholder_text="YYYY-MM-DD")
        self._date_a.grid(row=1, column=0, sticky="ew", padx=4)
        self._date_b = ctk.CTkEntry(tab, placeholder_text="YYYY-MM-DD")
        self._date_b.grid(row=1, column=1, sticky="ew", padx=4)

        # Default to today
        today = datetime.date.today().isoformat()
        self._date_a.insert(0, today)
        self._date_b.insert(0, today)

        btns = self.make_action_row(tab, [("Calculate diff", self._calc_diff)])
        btns.grid(row=2, column=0, columnspan=2, sticky="w", pady=4, padx=4)

        self._diff_result = self.make_output_box(tab, height=180)
        self._diff_result.grid(row=3, column=0, columnspan=2, sticky="ew", padx=4, pady=4)

    def _calc_diff(self):
        try:
            a = datetime.date.fromisoformat(self._date_a.get().strip())
            b = datetime.date.fromisoformat(self._date_b.get().strip())
            delta = abs(b - a)
            total_days = delta.days
            years = total_days // 365
            months = (total_days % 365) // 30
            days = (total_days % 365) % 30
            lines = [
                f"Total days:    {total_days:,}",
                f"Weeks:         {total_days // 7:,} weeks, {total_days % 7} days",
                f"Months:        ~{total_days // 30:,}",
                f"Years:         ~{total_days // 365:,}",
                f"Breakdown:     {years}y {months}m {days}d",
                f"Hours:         {total_days * 24:,}",
                f"Minutes:       {total_days * 1440:,}",
                f"Seconds:       {total_days * 86400:,}",
            ]
            self.set_output(self._diff_result, "\n".join(lines))
        except Exception as e:
            self.show_error("Date error", str(e))

    # ── Age calculator tab ───────────────────────────────────────────────────
    def _build_age_tab(self):
        tab = self.tabs.tab("Age Calc")
        tab.columnconfigure(0, weight=1)

        ctk.CTkLabel(tab, text="Date of birth", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", pady=(8, 2))
        self._dob_entry = ctk.CTkEntry(tab, placeholder_text="YYYY-MM-DD")
        self._dob_entry.grid(row=1, column=0, sticky="ew", pady=4)

        btns = self.make_action_row(tab, [("Calculate age", self._calc_age)])
        btns.grid(row=2, column=0, sticky="w")

        self._age_result = self.make_output_box(tab, height=200)
        self._age_result.grid(row=3, column=0, sticky="ew", pady=4)

    def _calc_age(self):
        try:
            dob = datetime.date.fromisoformat(self._dob_entry.get().strip())
            today = datetime.date.today()
            years = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            total_days = (today - dob).days
            lines = [
                f"Age:            {years} years old",
                f"Total days:     {total_days:,}",
                f"Total weeks:    {total_days // 7:,}",
                f"Total months:   ~{total_days // 30:,}",
                f"Next birthday:  {self._next_birthday(dob)}",
            ]
            self.set_output(self._age_result, "\n".join(lines))
        except Exception as e:
            self.show_error("Date error", str(e))

    def _next_birthday(self, dob: datetime.date) -> str:
        today = datetime.date.today()
        try:
            next_bd = dob.replace(year=today.year)
        except ValueError:
            next_bd = dob.replace(year=today.year, day=28)
        if next_bd < today:
            try:
                next_bd = dob.replace(year=today.year + 1)
            except ValueError:
                next_bd = dob.replace(year=today.year + 1, day=28)
        days_until = (next_bd - today).days
        return f"{next_bd.isoformat()} ({days_until} days away)"

    # ── World clock tab ──────────────────────────────────────────────────────
    def _build_clock_tab(self):
        tab = self.tabs.tab("World Clock")
        self._clock_labels = {}
        tab.columnconfigure((0, 1), weight=1)
        for i, (name, offset) in enumerate(TIMEZONES):
            row, col = divmod(i, 2)
            frame = ctk.CTkFrame(tab, corner_radius=8)
            frame.grid(row=row, column=col, padx=6, pady=4, sticky="ew")
            ctk.CTkLabel(frame, text=name, font=ctk.CTkFont(size=11),
                         text_color=("gray40", "gray60")).pack(anchor="w", padx=8, pady=(4, 0))
            lbl = ctk.CTkLabel(frame, text="--:--:--",
                               font=ctk.CTkFont(size=17, weight="bold", family="Courier New"))
            lbl.pack(anchor="w", padx=8, pady=(0, 4))
            self._clock_labels[name] = (lbl, offset)

    def _tick(self):
        now_utc = datetime.datetime.utcnow()
        for name, (lbl, offset) in self._clock_labels.items():
            total_minutes = int(offset * 60)
            tz_time = now_utc + datetime.timedelta(minutes=total_minutes)
            lbl.configure(text=tz_time.strftime("%H:%M:%S"))
        self.after(1000, self._tick)
