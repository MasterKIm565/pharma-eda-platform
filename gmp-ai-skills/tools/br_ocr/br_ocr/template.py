"""Form template: one executed batch record page (synthetic, generic layout).

Each field has a fixed box on the page (template-based zonal OCR). Boxes are in pixels
for a 1240 x 1754 page (A4 at 150 dpi).
"""
PAGE_W, PAGE_H = 1240, 1754

# name: (label, x, y, w, h, type, unit, low, high)
FIELDS = {
    "batch_no":     ("Batch No.",                 380, 260, 420, 70, "text",  "",    None,  None),
    "exec_date":    ("Execution date",            380, 350, 420, 70, "date",  "",    None,  None),
    "temp_start":   ("Mixing temp. start",        380, 470, 260, 70, "num",   "°C", 18.0,  25.0),
    "temp_end":     ("Mixing temp. end",          380, 560, 260, 70, "num",   "°C", 18.0,  25.0),
    "mix_time":     ("Mixing time",               380, 650, 260, 70, "num",   "min", 28.0, 32.0),
    "input_kg":     ("Input (API + excipients)",  380, 770, 260, 70, "num",   "kg",  None,  None),
    "output_kg":    ("Output (bulk)",             380, 860, 260, 70, "num",   "kg",  None,  None),
    "yield_pct":    ("Yield (recorded)",          380, 950, 260, 70, "num",   "%",  95.0, 101.0),
    "performed_by": ("Performed by / date",       380, 1110, 420, 70, "sign", "",    None,  None),
    "checked_by":   ("Checked by / date",         380, 1200, 420, 70, "sign", "",    None,  None),
}

# Fields that a GMP reviewer must see filled; empty = missing entry finding
REQUIRED = ["batch_no", "exec_date", "temp_start", "temp_end", "mix_time",
            "input_kg", "output_kg", "yield_pct", "performed_by", "checked_by"]
