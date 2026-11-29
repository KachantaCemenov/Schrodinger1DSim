from pathlib import Path
from datetime import datetime
from uuid import uuid4
import json

"""
This script is for declaring plot styles and a method for saving a pic
"""


COLORS = {
    "CN": "#1764a0",
    "SSF": "#d46a14"
}

METHOD_NAMES = {
    "CN": "Crank–Nicolson",
    "SSF": "SSF"
}

LINE_STYLES = ("-", "--", "-.", ":")
MARKERS = ("o", "s", "^", "D", "v", "P", "X")


def SaveFigure(figure, data, settings, name):
    folder = Path(__file__).resolve().parent / "Figures"

    folder = folder / (f"{name}_{datetime.now():%Y%m%d_%H%M%S}_{uuid4().hex[:6]}")

    folder.mkdir(parents = True, exist_ok = False)

    figure.tight_layout()

    for extension in ("png", "pdf"):
        figure.savefig(folder / f"{name}.{extension}", dpi = 220, bbox_inches = "tight")

    data.to_csv(folder / "plot_data.csv", index = False, na_rep = "N/A")

    with (folder / "settings.json").open("w", encoding = "utf-8") as file:
        json.dump(settings, file, indent = 2)

    print(f"Saved graph and plotted data to: {folder}")

    return folder