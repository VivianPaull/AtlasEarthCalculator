import tkinter as tk
from tkinter import ttk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

#colors from Atlas Earth Logo
light_green = "#A3EF4F"
medium_green = "#69C34E"
dark_green = "#006F2A"
light_gold = "#FEE837"
medium_gold = "#E6A222"
dark_gold = "#AB510B"
light_blue = "#85EFFF"
medium_blue = "#27BADC"
dark_blue = "#1C596B"


#Parcels come in four rarities. Value is the cent earned per secon and chance is the probability of pulling said parcel when buying one, respectively.
DEFAULT_CONSTANTS = {
    "Common": {
        "value": 0.0000000011,
        "chance": 0.5,
    },
    "Rare": {
        "value": 0.0000000016,
        "chance": 0.3,
    },
    "Epic": {
        "value": 0.0000000022,
        "chance": 0.15,
    },
    "Legendary": {
        "value": 0.0000000044,
        "chance": 0.05,
    },
}

#Dictionary of time unit conversions in seconds for easier dimensional analysis
SECONDS_PER_UNIT = {
    "second": 1,
    "minute": 60,
    "hour": 60 * 60,
    "day": 60 * 60 * 24,
    "week": 60 * 60 * 24 * 7,
    "year": 60 * 60 * 24 * 365,
}

#Fail-safe validation for float conversion.
def safe_float(value, default=0.0):
    """Return (number, is_valid)."""
    try:
        return float(value)#, True
    except ValueError:
        return default#, False


#Function to calculate total money per second user is earning from all their plots
#Plot counts is a dictionary of format "rarity":count
#constants is a dictionary of format "rarity":dict["value","chance"]
#Returns the total money per second from all plots as a float.
def calculate_money_per_second(plot_counts: dict[str, float], constants: dict[str, dict[str, float]]) -> float:
    return sum(
        constants[rarity]["value"] * count
        for rarity, count in plot_counts.items()
    )




class AtlasCalculatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Atlas Earnings Calculator")
        self.root.geometry("1400x800")
        self.root.configure(bg="#f7ecff")

        self.count_vars = {}
        self.value_vars = {}
        self.output_vars = {}

        self.rent_boost_var = tk.IntVar(value=30)
        self.n_boost_var = tk.IntVar(value=2)

        self.setup_style()
        self.build_ui()
        self.connect_live_updates()
        self.update_outputs()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            #app background
            "App.TFrame",
            background=medium_blue,
        )

        style.configure(
            "App.TRadiobutton",
            background=light_green,
            foreground=dark_green,
        )

        style.map(
            "App.TRadiobutton",
            background=[("active", medium_green)],
        )

        style.configure(
            "Card.TFrame",
            background=light_green,
            relief="flat",
        )

        style.configure(
            "App.TLabel",
            background=light_gold,
            font=("Segoe UI", 10),
        )

        style.configure(
            "Title.TLabel",
            background=light_green,
            foreground=dark_green,
            font=("Segoe UI", 18, "bold"),
        )

        style.configure(
            "Card.TLabel",
            background=light_green,
            foreground=dark_green,
            font=("Segoe UI", 10),
        )

        style.configure(
            "Output.TLabel",
            background=light_gold,
            foreground=dark_gold,
            font=("Consolas", 10),
        )

        style.configure(
            "App.TEntry",
            fieldbackground=light_gold,
            foreground=dark_gold,
            padding=4,
        )

    def build_ui(self):
        main = ttk.Frame(self.root, padding=18, style="App.TFrame")
        main.pack(fill="both", expand=True)

        title = ttk.Label(
            main,
            text="Atlas Earnings Calculator",
            style="Title.TLabel",
        )
        title.pack(anchor="w", pady=(0, 14))

        left_panel = ttk.Frame(main, style="App.TFrame")
        left_panel.pack(side="left", fill="y", padx=(0, 12))

        right_panel = ttk.Frame(main, style="App.TFrame")
        right_panel.pack(side="right", fill="both", expand=True)

        boosts_card = ttk.Frame(left_panel, padding=12, style="Card.TFrame")
        boosts_card.pack(fill="x", pady=(0, 12))

        ttk.Label(
            boosts_card,
            text="Boost Settings",
            style="Card.TLabel",
            font=("Segoe UI", 11, "bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        self.add_labeled_entry(
            boosts_card,
            kind = "radio",
            row=1,
            label="Rent boost",
            variable=self.rent_boost_var,
            options=[("30×", 30), ("50×", 50)]
        )

        self.add_labeled_entry(
            boosts_card,
            kind = "scale",
            row=2,
            label="Number of boosts",
            variable=self.n_boost_var,
            options = (0, 24)
        )

        plots_card = ttk.Frame(left_panel, padding=12, style="Card.TFrame")
        plots_card.pack(fill="x", pady=(0, 12))

        ttk.Label(
            plots_card,
            text="Plots",
            style="Card.TLabel",
            font=("Segoe UI", 11, "bold"),
        ).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 8))

        ttk.Label(plots_card, text="Rarity", style="Card.TLabel").grid(row=1, column=0, sticky="w")
        ttk.Label(plots_card, text="Count", style="Card.TLabel").grid(row=1, column=1, sticky="w")
        ttk.Label(plots_card, text="Value/sec", style="Card.TLabel").grid(row=1, column=2, sticky="w")

        default_counts = {
            "Common": "250",
            "Rare": "0",
            "Epic": "0",
            "Legendary": "0",
        }

        for i, rarity in enumerate(DEFAULT_CONSTANTS, start=2):
            count_var = tk.StringVar(value=default_counts[rarity])
            value_var = tk.StringVar(value=str(DEFAULT_CONSTANTS[rarity]["value"]))

            self.count_vars[rarity] = count_var
            self.value_vars[rarity] = value_var

            ttk.Label(plots_card, text=rarity, style="Card.TLabel").grid(
                row=i,
                column=0,
                sticky="w",
                padx=(0, 10),
                pady=3,
            )

            ttk.Entry(
                plots_card,
                textvariable=count_var,
                width=10,
                style="App.TEntry",
            ).grid(row=i, column=1, sticky="w", padx=(0, 10), pady=3)

            ttk.Entry(
                plots_card,
                textvariable=value_var,
                width=18,
                style="App.TEntry",
            ).grid(row=i, column=2, sticky="w", pady=3)

        output_card = ttk.Frame(left_panel, padding=12, style="Card.TFrame")
        output_card.pack(fill="both", expand=True)

        ttk.Label(
            output_card,
            text="Outputs",
            style="Card.TLabel",
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w", pady=(0, 8))

        for unit in SECONDS_PER_UNIT:
            output_var = tk.StringVar()
            self.output_vars[unit] = output_var

            ttk.Label(
                output_card,
                textvariable=output_var,
                style="Output.TLabel",
            ).pack(anchor="w", pady=2)

        graph_card = ttk.Frame(right_panel, padding=12, style="Card.TFrame")
        graph_card.pack(fill="both", expand=True, pady=(12, 0))

        self.figure = Figure(figsize=(6, 3), dpi=100)
        self.ax = self.figure.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.figure, master=graph_card)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    #for more complex fields
    def add_labeled_entry(self, parent, *, row, label, kind, variable, options=()):
        ttk.Label(parent, text=label, style="Card.TLabel").grid(
        row=row, column=0, sticky="w", padx=(0, 10), pady=4)
        if kind == "scale":
            minimum, maximum = options
            widget = tk.Scale(
                parent, variable=variable, from_=minimum, to=maximum,
                resolution=1, orient="horizontal", showvalue=True, background=light_green, foreground=dark_green, troughcolor=light_gold, activebackground=medium_green
            )
        elif kind == "radio":
            widget = ttk.Frame(parent, style="Card.TFrame")

            for column, (text, value) in enumerate(options):
                button = ttk.Radiobutton(widget, text=text, variable=variable, value=value, style="App.TRadiobutton")
                button.grid(row=0, column=column, sticky="w", padx=(0, 8))
        else:
            raise ValueError(f"Unknown input kind: {kind}")

        widget.grid(row=row, column=1, sticky="w", pady=4)

    def connect_live_updates(self):
        watched_vars = [
            self.rent_boost_var,
            self.n_boost_var,
            *self.count_vars.values(),
            *self.value_vars.values(),
        ]

        for var in watched_vars:
            var.trace_add("write", self.update_outputs)

    def update_outputs(self, *args):
        rent_boost = safe_float(self.rent_boost_var.get())
        n_boost = safe_float(self.n_boost_var.get())

        boost_multiplier = 1 + (rent_boost - 1) * (n_boost / 24)

        plot_counts = {
            rarity: safe_float(var.get())
            for rarity, var in self.count_vars.items()
        }

        constants = {
            rarity: {
                "value": safe_float(self.value_vars[rarity].get()),
            }
            for rarity in self.value_vars
        }

        money_per_second = calculate_money_per_second(plot_counts, constants)

        for unit, seconds in SECONDS_PER_UNIT.items():
            base_money = money_per_second * seconds
            boosted_money = base_money * boost_multiplier
            bonus_money = boosted_money - base_money

            self.output_vars[unit].set(
                f"Money/{unit:<6} base: ${base_money:.10f} | "
                f"boosted: ${boosted_money:.10f} | "
                f"bonus: ${bonus_money:.10f}"
            )

        self.update_graph(money_per_second, boost_multiplier)

    def update_graph(self, money_per_second, boost_multiplier):
        days = list(range(31))

        base = [
            money_per_second * day * SECONDS_PER_UNIT["day"]
            for day in days
        ]

        boosted = [
            money * boost_multiplier
            for money in base
        ]

        self.ax.clear()

        self.ax.plot(days, base, label="Base", color=dark_green)
        self.ax.plot(days, boosted, label="Boosted", color=medium_gold)

        self.ax.set_xlabel("Days")
        self.ax.set_ylabel("Earnings ($)")
        self.ax.legend()

        self.figure.tight_layout()
        self.canvas.draw_idle()


if __name__ == "__main__":
    root = tk.Tk()
    app = AtlasCalculatorApp(root)
    root.mainloop()