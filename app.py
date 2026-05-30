"""
app.py - Main DevToolbox application window
"""
import customtkinter as ctk
from config import load_settings, save_settings
from settings_page import SettingsPage

# Tool imports
from tools.dev import JsonFormatter, RegexTester, HashGenerator, JwtDecoder, HttpClient
from tools.text import TextSorter, DiffViewer, MarkdownPreview
from tools.generators import UuidGenerator, PasswordGenerator, CronBuilder
from tools.normal import Calculator, UnitConverter, DateTimeTools

try:
    from CTkMenuBar import CTkMenuBar, CustomDropdownMenu
    HAS_MENUBAR = True
except ImportError:
    HAS_MENUBAR = False

# ── Tool registry ─────────────────────────────────────────────────────────────
TOOL_REGISTRY = [
    {
        "category": "Dev Tools",
        "icon": "⚡",
        "tools": [
            ("JSON Formatter",   "{ }",  JsonFormatter),
            ("Regex Tester",     ".*",   RegexTester),
            ("Hash Generator",   "#",    HashGenerator),
            ("JWT Decoder",      "🔑",   JwtDecoder),
            ("HTTP Client",      "🌐",   HttpClient),
        ],
    },
    {
        "category": "Text Tools",
        "icon": "📝",
        "tools": [
            ("Text Sorter",      "⇅",   TextSorter),
            ("Diff Viewer",      "⟺",   DiffViewer),
            ("Markdown Preview", "MD",   MarkdownPreview),
        ],
    },
    {
        "category": "Generators",
        "icon": "✨",
        "tools": [
            ("UUID Generator",   "🆔",   UuidGenerator),
            ("Password Gen",     "🔒",   PasswordGenerator),
            ("Cron Builder",     "⏰",   CronBuilder),
        ],
    },
    {
        "category": "Normal Tools",
        "icon": "🛠",
        "tools": [
            ("Calculator",       "🔢",   Calculator),
            ("Unit Converter",   "⇄",   UnitConverter),
            ("Date & Time",      "🕐",   DateTimeTools),
        ],
    },
]


class DevToolboxApp(ctk.CTk):
    def __init__(self):
        self.settings = load_settings()
        ctk.set_appearance_mode(self.settings.get("theme", "dark"))
        ctk.set_default_color_theme(self.settings.get("color_theme", "blue"))
        super().__init__()

        self.title("DevToolbox")
        self.geometry(self.settings.get("window_geometry", "1280x800"))
        self.minsize(900, 600)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self._tool_instances: dict = {}
        self._active_btn = None
        self._active_frame = None
        self._favorites: list = self.settings.get("favorites", [])

        self._build_layout()
        self._build_menu()
        self._build_sidebar()
        self._build_statusbar()

        # Load last used tool
        last = self.settings.get("last_tool", "JSON Formatter")
        self._navigate_to(last)

    # ── Layout skeleton ──────────────────────────────────────────────────────
    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=self.settings.get("sidebar_width", 220),
                                     corner_radius=0)
        self.sidebar.grid(row=0, column=0, rowspan=3, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_rowconfigure(3, weight=1)

        # CTkMenuBar uses pack() internally, so it must live inside its own
        # frame that is grid-managed — mixing pack and grid on the same parent crashes.
        self.menu_container = ctk.CTkFrame(self, corner_radius=0, height=36,
                                            fg_color=("gray90", "gray15"))
        self.menu_container.grid(row=0, column=1, sticky="ew")
        self.menu_container.grid_propagate(False)

        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color=("gray95", "gray10"))
        self.main_frame.grid(row=1, column=1, sticky="nsew", padx=0, pady=0)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)

    # ── Menu bar ─────────────────────────────────────────────────────────────
    def _build_menu(self):
        if not HAS_MENUBAR:
            return
        # Parent CTkMenuBar to menu_container (a pack-safe frame), not the root window
        menu = CTkMenuBar(self.menu_container)

        file_btn = menu.add_cascade("File")
        file_menu = CustomDropdownMenu(widget=file_btn)
        file_menu.add_option("Settings", command=lambda: self._navigate_to("Settings"))
        file_menu.add_separator()
        file_menu.add_option("Exit", command=self._on_close)

        tools_btn = menu.add_cascade("Tools")
        tools_menu = CustomDropdownMenu(widget=tools_btn)
        for cat in TOOL_REGISTRY:
            tools_menu.add_option(cat["category"])

        help_btn = menu.add_cascade("Help")
        help_menu = CustomDropdownMenu(widget=help_btn)
        help_menu.add_option("About DevToolbox", command=self._show_about)
        help_menu.add_option("GitHub", command=lambda: self._open_url("https://github.com"))

    # ── Sidebar ──────────────────────────────────────────────────────────────
    def _build_sidebar(self):
        # Logo
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, sticky="ew", padx=12, pady=(16, 8))
        ctk.CTkLabel(logo_frame, text="⚒ DevToolbox",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(side="left")

        # Search
        search_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        search_frame.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 8))
        self._search_var = ctk.StringVar()
        self._search_var.trace("w", self._filter_sidebar)
        ctk.CTkEntry(search_frame, placeholder_text="🔍 Search tools...",
                     textvariable=self._search_var).pack(fill="x")

        # Scrollable nav area
        self._nav_scroll = ctk.CTkScrollableFrame(self.sidebar, fg_color="transparent")
        self._nav_scroll.grid(row=3, column=0, sticky="nsew", padx=4, pady=4)
        self.sidebar.grid_rowconfigure(3, weight=1)
        self._nav_scroll.columnconfigure(0, weight=1)

        self._sidebar_btns: dict[str, ctk.CTkButton] = {}
        self._sidebar_sections: dict[str, list] = {}
        self._category_labels: dict[str, ctk.CTkLabel] = {}

        # Favorites section
        self._fav_label = ctk.CTkLabel(self._nav_scroll, text="⭐ Favorites",
                                        font=ctk.CTkFont(size=11, weight="bold"),
                                        text_color=("gray40", "gray60"))
        self._fav_btns: list[ctk.CTkButton] = []
        self._render_favorites()

        # Tool categories
        for cat_data in TOOL_REGISTRY:
            cat_name = cat_data["category"]
            icon = cat_data["icon"]
            lbl = ctk.CTkLabel(self._nav_scroll, text=f"{icon} {cat_name}",
                               font=ctk.CTkFont(size=11, weight="bold"),
                               text_color=("gray40", "gray60"))
            lbl.pack(fill="x", padx=8, pady=(12, 2))
            self._category_labels[cat_name] = lbl
            self._sidebar_sections[cat_name] = []

            for tool_name, tool_icon, tool_cls in cat_data["tools"]:
                btn = self._make_nav_btn(tool_name, tool_icon)
                btn.pack(fill="x", padx=4, pady=1)
                self._sidebar_btns[tool_name] = btn
                self._sidebar_sections[cat_name].append(btn)

        # Separator
        ctk.CTkFrame(self._nav_scroll, height=1, fg_color=("gray80", "gray30")).pack(fill="x", padx=8, pady=8)

        # Settings button
        settings_btn = self._make_nav_btn("Settings", "⚙")
        settings_btn.pack(fill="x", padx=4, pady=1)
        self._sidebar_btns["Settings"] = settings_btn

    def _make_nav_btn(self, name: str, icon: str) -> ctk.CTkButton:
        return ctk.CTkButton(
            self._nav_scroll,
            text=f"  {icon}  {name}",
            anchor="w",
            height=34,
            corner_radius=6,
            fg_color="transparent",
            hover_color=("gray75", "gray25"),
            text_color=("gray10", "gray90"),
            font=ctk.CTkFont(size=13),
            command=lambda n=name: self._navigate_to(n),
        )

    def _render_favorites(self):
        for btn in self._fav_btns:
            btn.destroy()
        self._fav_btns.clear()
        if not self._favorites:
            return
        self._fav_label.pack(fill="x", padx=8, pady=(8, 2))
        for tool_name in self._favorites:
            # Find icon
            icon = "★"
            for cat in TOOL_REGISTRY:
                for tname, ticon, _ in cat["tools"]:
                    if tname == tool_name:
                        icon = ticon
            btn = self._make_nav_btn(tool_name, icon)
            btn.pack(fill="x", padx=4, pady=1)
            self._fav_btns.append(btn)

    def _filter_sidebar(self, *_):
        query = self._search_var.get().lower()
        for name, btn in self._sidebar_btns.items():
            if query == "" or query in name.lower():
                btn.pack(fill="x", padx=4, pady=1)
            else:
                btn.pack_forget()

    # ── Navigation ───────────────────────────────────────────────────────────
    def _navigate_to(self, tool_name: str):
        # Deactivate old button
        if self._active_btn and self._active_btn.winfo_exists():
            self._active_btn.configure(fg_color="transparent")

        btn = self._sidebar_btns.get(tool_name)
        if btn:
            btn.configure(fg_color=("gray70", "gray30"))
            self._active_btn = btn

        # Hide current frame
        if self._active_frame and self._active_frame.winfo_exists():
            self._active_frame.grid_remove()

        # Settings page
        if tool_name == "Settings":
            if "Settings" not in self._tool_instances:
                self._tool_instances["Settings"] = SettingsPage(
                    self.main_frame, self.settings, on_change=self._on_settings_change)
                self._tool_instances["Settings"].grid(row=0, column=0, sticky="nsew")
            else:
                self._tool_instances["Settings"].grid()
            self._active_frame = self._tool_instances["Settings"]
            self.settings["last_tool"] = tool_name
            self._update_status(f"Settings")
            return

        # Find and load tool
        tool_cls = None
        for cat in TOOL_REGISTRY:
            for tname, _, tcls in cat["tools"]:
                if tname == tool_name:
                    tool_cls = tcls
                    break

        if tool_cls is None:
            return

        if tool_name not in self._tool_instances:
            instance = tool_cls(self.main_frame, self.settings)
            instance.grid(row=0, column=0, sticky="nsew")
            self._tool_instances[tool_name] = instance
        else:
            self._tool_instances[tool_name].grid()

        self._active_frame = self._tool_instances[tool_name]
        self.settings["last_tool"] = tool_name
        self._update_status(tool_name)

    # ── Status bar ───────────────────────────────────────────────────────────
    def _build_statusbar(self):
        self.statusbar = ctk.CTkFrame(self, height=28, corner_radius=0,
                                       fg_color=("gray88", "gray15"))
        self.statusbar.grid(row=2, column=1, sticky="ew")
        self._status_tool_label = ctk.CTkLabel(self.statusbar, text="",
                                                font=ctk.CTkFont(size=11),
                                                text_color=("gray40", "gray60"))
        self._status_tool_label.pack(side="left", padx=12)

        # Theme switcher in status bar
        self._theme_seg = ctk.CTkSegmentedButton(
            self.statusbar, values=["Light", "Dark", "System"],
            font=ctk.CTkFont(size=11), height=20,
            command=lambda v: ctk.set_appearance_mode(v.lower()))
        self._theme_seg.set(self.settings.get("theme", "dark").capitalize())
        self._theme_seg.pack(side="right", padx=12, pady=4)

        import datetime
        self._clock_label = ctk.CTkLabel(self.statusbar, text="",
                                          font=ctk.CTkFont(size=11),
                                          text_color=("gray40", "gray60"))
        self._clock_label.pack(side="right", padx=12)
        self._tick_clock()

    def _tick_clock(self):
        import datetime
        self._clock_label.configure(text=datetime.datetime.now().strftime("%H:%M:%S"))
        self.after(1000, self._tick_clock)

    def _update_status(self, tool_name: str):
        self._status_tool_label.configure(text=f"⚒ DevToolbox  ›  {tool_name}")

    # ── Event handlers ───────────────────────────────────────────────────────
    def _on_settings_change(self, new_settings: dict):
        self.settings = new_settings

    def _on_close(self):
        self.settings["window_geometry"] = self.geometry()
        save_settings(self.settings)
        self.destroy()

    def _show_about(self):
        from CTkMessagebox import CTkMessagebox
        CTkMessagebox(
            title="About DevToolbox",
            message="DevToolbox v1.0\n\nA powerful developer and general purpose toolbox\nbuilt with CustomTkinter.\n\nBuilt with ❤ using Python.",
            icon="info"
        )

    def _open_url(self, url: str):
        import webbrowser
        webbrowser.open(url)
