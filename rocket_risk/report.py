"""One-page recovery summary, built entirely from a completed batch."""
from io import BytesIO

from reportlab.pdfgen.canvas import Canvas

from .units import METRIC
from .failures import REASONS, convergence

INK, MUTED, TEAL, RED = "#132f43", "#435f70", "#08786d", "#bd4633"
PALE, GRID = "#f1f6f7", "#cbdadd"


def build_pdf(df, summary, *, mass_g, diameter_cm, cd, import_warnings=0, units=METRIC):
    output = BytesIO()
    c = Canvas(output, pagesize=(612, 792))
    c.setTitle("Rocket Risk Analyzer | Recovery report")

    def text(x, y, value, size=10, color=INK, bold=False, width=530):
        font = "Helvetica-Bold" if bold else "Helvetica"
        value = " ".join(str(value).split())
        if c.stringWidth(value, font, size) > width:
            value = value[:200]
            while value and c.stringWidth(value+"...", font, size) > width:
                value = value[:-1]
            value += "..."
        c.setFillColor(color)
        c.setFont(font, size)
        c.drawString(x, y, value)

    def box(x, y, w, h, color):
        c.setFillColor(color)
        c.rect(x, y, w, h, fill=1, stroke=0)

    n = len(df)
    radius = summary["Radius (m)"]
    limit = summary["Limit (m/s)"]
    passed = (df.drift <= radius) & (df.speed <= limit)
    _, rate, low, high = convergence(passed)
    box(0, 680, 612, 112, INK)
    text(38, 762, "ROCKET RISK ANALYZER    /    RECOVERY REPORT", 10, "#87ded1", True)
    text(38, 723, summary["Design"], 24, "#ffffff", True)
    text(38, 700, f'{summary["File"]}   /   {summary["Simulation"]}', 11, "#dcebf2")
    box(38, 589, 536, 73, PALE)
    for x, title, value, sub in [
        (50, "WITHIN BOTH LIMITS", f"{rate[-1]:.1%}", f"{passed.sum():,} of {n:,} trials"),
        (221, "95% WILSON INTERVAL", f"{low[-1]:.1%} - {high[-1]:.1%}", "Sampling uncertainty only"),
        (435, "FAILED TRIALS", f"{summary['Failed']:,}", "One or both limits")]:
        text(x, 645, title, 8, MUTED, True)
        text(x, 620, value, 17, TEAL if x == 50 else INK, True)
        text(x, 601, sub, 9, MUTED)

    text(38, 558, "Landing positions", 15, INK, True)
    text(318, 558, "Failure breakdown", 15, INK, True)
    box(38, 316, 245, 228, PALE)
    cx, cy = 160, 433
    scale = 93 / max(radius, df.drift.max())
    c.setLineWidth(.75)
    c.setStrokeColor(GRID)
    c.line(cx-99, cy, cx+99, cy)
    c.line(cx, cy-99, cx, cy+99)
    c.setStrokeColor(INK)
    c.circle(cx, cy, radius*scale)
    for ok, color in [(True, TEAL), (False, RED)]:
        c.setFillColor(color)
        for x, y in df.loc[passed == ok, ["x", "y"]].itertuples(index=False, name=None):
            c.circle(cx+x*scale, cy+y*scale, 1.7, stroke=0, fill=1)
    c.setLineWidth(2)
    c.line(cx-4, cy, cx+4, cy)
    c.line(cx, cy-4, cx, cy+4)
    text(49, 528, "N", 9, INK, True)
    text(38, 299, "Pass", 10, TEAL, True)
    text(77, 299, "Fail", 10, RED, True)
    text(112, 299, f"+ Launch    /    {units.length.format(radius)} radius", 9, MUTED)
    for i, reason in enumerate(REASONS):
        count = int((df.reason == reason).sum())
        y = 528 - 39*i
        text(318, y, reason)
        text(490, y, f"{count:,}  ({count/n:.1%})", 10, INK, True)
        box(318, y-14, 252, 6, PALE)
        box(318, y-14, 252*count/n, 6, RED)
    text(318, 408, "Each bar shows a share of all trials.", 9, MUTED)
    text(318, 375, "Batch averages", 14, INK, True)
    for i, (label, key) in enumerate([("Apogee", "Mean apogee (m)"),
                                     ("Impact speed", "Mean impact (m/s)"),
                                     ("Drift", "Mean drift (m)")]):
        y = 353 - 23*i
        text(318, y, label, 10, MUTED)
        unit = units.speed if i == 1 else units.length
        text(464, y, unit.format(summary[key]), 11, INK, True)

    box(38, 278, 536, 1, GRID)
    text(38, 252, "Configuration and assumptions", 15, INK, True)
    canopy = "None" if cd is None else f'{summary["Parachute"]} / {units.diameter.format(diameter_cm/100)} / Cd {cd:g}'
    fields = [
        ("Structure without motors", units.mass.format(mass_g/1000)),
        ("Selected parachute", canopy),
        ("Mass variation", f"+/- {summary['Mass ± (%)']:g}%"),
        ("Drag coefficient variation", f"+/- {summary['Cd ± (%)']:g}%"),
        ("Launch wind range" if summary.get("Wind levels") else "Mean wind range",
         f"{units.wind(summary['Min wind (m/s)']):.2f} - {units.wind.format(summary['Max wind (m/s)'])}"),
        ("Maximum impact speed", units.speed.format(limit)),
        ("Recovery radius", f"{units.length.format(radius)}"),
        ("Sampling seed", summary["Seed"])]
    for i, (label, value) in enumerate(fields):
        x, y = 38 + (i//4)*280, 230 - (i%4)*22
        text(x, y, label, 9, MUTED)
        text(x+120, y, value, 9, INK, True, 136)
    if summary.get("Wind levels"):
        levels = summary["Wind levels"]
        text(38, 137, f"{summary['Wind mode']} / {len(levels)} level(s), launch wind from {levels[0][2]:g}°"
             f" / speeds vary together +/- {summary['Wind ± (%)']:g}%. See trial CSV for levels.", 10)
    else:
        text(38, 137, "Wind, structural mass and parachute Cd use independent uniform draws within the stated ranges.", 10)
    flagged = int(df.warnings.astype(bool).sum())
    text(38, 115, f"Import warnings: {import_warnings}     /     Trials with warnings: {flagged:,} of {n:,}. Review warnings in the dashboard.",
         10, RED if flagged or import_warnings else MUTED, True)
    box(0, 0, 612, 90, PALE)
    text(38, 62, "Scope of this estimate", 11, INK, True)
    text(38, 43, "Only recovery distance and impact speed are checked. The interval excludes errors in inputs and models.", 10)
    text(38, 26, "These simulations cannot establish flight safety or certification eligibility.", 10)
    c.save()
    return output.getvalue()
