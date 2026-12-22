# Atlas Earnings Calculator

A Python-based desktop application for calculating and visualizing projected Atlas Earth parcel earnings through an interactive graphical interface.

## Features

- Configurable parcel counts and rental rates by rarity
- Adjustable rent multipliers and daily boost duration
- Real-time earnings calculations across multiple time scales
- Interactive inputs with automatic output updates
- Matplotlib visualization of projected cumulative earnings

## How to Use

Enter the number of parcels you own by rarity in the Plots section. Select the current rent multiplier (30× or 50×) and the number of hours per day your rent is boosted. Earnings projections and visualizations update automatically as inputs change.

## Technologies

- Python
- Tkinter / ttk — graphical user interface
- Matplotlib — data visualization

## Installation

Clone the repository and install the dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python main.py
```

## Implementation

The application separates earnings calculations from GUI logic, uses an object-oriented application structure, and implements event-driven updates through Tkinter variable tracing.

## Future Development

- Passport badge bonuses and other in-game modifiers
- Inverse calculations to determine the parcel counts and boost duration required to reach a target income
- Probabilistic parcel acquisition modeling
- Comparative analysis of purchasing strategies
- Advanced statistical visualizations and reinvestment projections
- Persistent user settings

## Disclaimer

This is an independent project and is not affiliated with Atlas Earth.


