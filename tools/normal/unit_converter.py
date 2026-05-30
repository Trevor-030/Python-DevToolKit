"""
tools/normal/unit_converter.py
"""
import customtkinter as ctk
from tools.base_tool import BaseTool

CONVERSIONS = {
    "Length": {
        "Meter": 1, "Kilometer": 1000, "Centimeter": 0.01, "Millimeter": 0.001,
        "Mile": 1609.344, "Yard": 0.9144, "Foot": 0.3048, "Inch": 0.0254,
        "Nautical Mile": 1852, "Light Year": 9.461e15,
    },
    "Weight": {
        "Kilogram": 1, "Gram": 0.001, "Milligram": 1e-6, "Tonne": 1000,
        "Pound": 0.453592, "Ounce": 0.0283495, "Stone": 6.35029,
    },
    "Temperature": {
        "Celsius": "C", "Fahrenheit": "F", "Kelvin": "K",
    },
    "Speed": {
        "m/s": 1, "km/h": 0.277778, "mph": 0.44704, "Knot": 0.514444, "ft/s": 0.3048,
    },
    "Area": {
        "m²": 1, "km²": 1e6, "cm²": 0.0001, "Hectare": 10000,
        "Acre": 4046.86, "ft²": 0.092903, "in²": 0.00064516,
    },
    "Volume": {
        "Liter": 1, "Milliliter": 0.001, "Cubic meter": 1000, "Gallon (US)": 3.78541,
        "Quart": 0.946353, "Pint": 0.473176, "Cup": 0.236588, "Fluid oz": 0.0295735,
    },
    "Data": {
        "Byte": 1, "Kilobyte": 1024, "Megabyte": 1048576, "Gigabyte": 1073741824,
        "Terabyte": 1099511627776, "Bit": 0.125, "Kilobit": 128, "Megabit": 131072,
    },
    "Time": {
        "Second": 1, "Minute": 60, "Hour": 3600, "Day": 86400,
        "Week": 604800, "Month (avg)": 2629800, "Year": 31557600,
    },
}


def _convert_temperature(value, from_unit, to_unit):
    if from_unit == to_unit:
        return value
    # Convert to Celsius first
    if from_unit == "Fahrenheit":
        celsius = (value - 32) * 5 / 9
    elif from_unit == "Kelvin":
        celsius = value - 273.15
    else:
        celsius = value
    # Convert from Celsius to target
    if to_unit == "Fahrenheit":
        return celsius * 9 / 5 + 32
    elif to_unit == "Kelvin":
        return celsius + 273.15
    return celsius


class UnitConverter(BaseTool):
    TITLE = "Unit Converter"
    DESCRIPTION = "Convert between units across 8 categories"
    ICON = "⇄"

    def _build_ui(self):
        self.columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(header, text=f"⇄  {self.TITLE}",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")

        # Category
        cat_row = ctk.CTkFrame(self, fg_color="transparent")
        cat_row.grid(row=1, column=0, sticky="ew", padx=16, pady=8)
        ctk.CTkLabel(cat_row, text="Category:").pack(side="left", padx=(0, 8))
        self._category = ctk.StringVar(value="Length")
        ctk.CTkOptionMenu(cat_row, values=list(CONVERSIONS.keys()),
                          variable=self._category, width=160,
                          command=self._update_units).pack(side="left")

        # From/To
        conv_row = ctk.CTkFrame(self, fg_color="transparent")
        conv_row.grid(row=2, column=0, sticky="ew", padx=16, pady=8)
        conv_row.columnconfigure((0, 2), weight=1)

        from_col = ctk.CTkFrame(conv_row, fg_color="transparent")
        from_col.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(from_col, text="From").pack()
        self._from_unit = ctk.StringVar(value="Meter")
        self._from_menu = ctk.CTkOptionMenu(from_col, variable=self._from_unit,
                                             values=list(CONVERSIONS["Length"].keys()),
                                             width=150, command=lambda _: self.convert())
        self._from_menu.pack(pady=4)
        self._from_entry = ctk.CTkEntry(from_col, width=150,
                                         font=ctk.CTkFont(size=18, weight="bold"),
                                         placeholder_text="Enter value")
        self._from_entry.pack(pady=4)
        self._from_entry.bind("<KeyRelease>", lambda e: self.convert())

        # Swap button
        ctk.CTkButton(conv_row, text="⇄", width=48, height=48,
                      command=self._swap, font=ctk.CTkFont(size=20)).grid(row=0, column=1, padx=16)

        to_col = ctk.CTkFrame(conv_row, fg_color="transparent")
        to_col.grid(row=0, column=2, sticky="ew")
        ctk.CTkLabel(to_col, text="To").pack()
        self._to_unit = ctk.StringVar(value="Kilometer")
        self._to_menu = ctk.CTkOptionMenu(to_col, variable=self._to_unit,
                                           values=list(CONVERSIONS["Length"].keys()),
                                           width=150, command=lambda _: self.convert())
        self._to_menu.pack(pady=4)
        self._result_label = ctk.CTkLabel(to_col, text="—",
                                           font=ctk.CTkFont(size=22, weight="bold"))
        self._result_label.pack(pady=4)

        # Formula display
        self._formula_label = ctk.CTkLabel(self, text="",
                                            text_color=("gray40", "gray60"),
                                            font=ctk.CTkFont(size=12, slant="italic"))
        self._formula_label.grid(row=3, column=0, padx=16, pady=4)

        # All conversions table
        self.make_section_label(self, "All conversions for entered value").grid(row=4, column=0, sticky="w", padx=16, pady=(8, 0))
        self.table_box = self.make_output_box(self, height=240)
        self.table_box.grid(row=5, column=0, sticky="ew", padx=16, pady=4)

        self._status_label = ctk.CTkLabel(self, text="")
        self._status_label.grid(row=6, column=0, sticky="w", padx=16, pady=(4, 12))

    def _update_units(self, category: str):
        units = list(CONVERSIONS[category].keys())
        self._from_menu.configure(values=units)
        self._to_menu.configure(values=units)
        self._from_unit.set(units[0])
        self._to_unit.set(units[1] if len(units) > 1 else units[0])
        self.convert()

    def _swap(self):
        f, t = self._from_unit.get(), self._to_unit.get()
        self._from_unit.set(t)
        self._to_unit.set(f)
        self.convert()

    def convert(self):
        raw = self._from_entry.get().strip()
        if not raw:
            self._result_label.configure(text="—")
            return
        try:
            value = float(raw)
        except ValueError:
            self._result_label.configure(text="?")
            return

        cat = self._category.get()
        from_u = self._from_unit.get()
        to_u = self._to_unit.get()

        if cat == "Temperature":
            result = _convert_temperature(value, from_u, to_u)
            self._result_label.configure(text=f"{result:,.6g} {to_u}")
            self._formula_label.configure(text=f"{value} {from_u} → {result:.6g} {to_u}")
            # All temps
            lines = []
            for unit in CONVERSIONS["Temperature"]:
                r = _convert_temperature(value, from_u, unit)
                lines.append(f"{unit:<20} {r:,.6g}")
            self.set_output(self.table_box, "\n".join(lines))
        else:
            units_dict = CONVERSIONS[cat]
            base = value * units_dict[from_u]
            result = base / units_dict[to_u]
            self._result_label.configure(text=f"{result:,.6g} {to_u}")
            self._formula_label.configure(text=f"{value} {from_u} = {result:.6g} {to_u}")
            lines = []
            for unit, factor in units_dict.items():
                r = base / factor
                lines.append(f"{unit:<25} {r:,.6g}")
            self.set_output(self.table_box, "\n".join(lines))
