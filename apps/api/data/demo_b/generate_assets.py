"""Generate the Demo B assets (WBS 4.1.1) deterministically.

Owner: Member 4. Run from apps/api:

    python data/demo_b/generate_assets.py            # everything except the video
    python data/demo_b/generate_assets.py --video    # also invoice_routine.mp4 (~5 min)

All assets are SYNTHETIC: fictional suppliers, no personal data. The screenshots and video
are drawn mock-ups of the routine so the pipeline can be built and tested from Day 1; the
team replaces them with a real recording of the routine (no personal data) when available.

Outputs (next to this file):
    task.txt
    invoices/INV-1001.pdf … INV-1010.pdf     10 invoices, Hijri date + total
    expected.xlsx                            invoice_number | invoice_date (Gregorian) | total
    ground_truth.json                        invoice fields + the 6 labelled routine steps
    screenshots/01_outlook.png … 05_excel_total.png
    invoice_routine.mp4                      (with --video) 11 × 6-step loop, ~5:02
    invoice_routine.labels.json              (with --video) step timestamps for evals
"""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
W, H = 1920, 1080

TASK = (
    "Every day, an employee receives PDF invoices and manually copies the invoice date, "
    "invoice number, and total amount into Excel.\n"
    "Tools: Outlook, Adobe Reader, Excel\n"
    "Frequency: 120 invoices per day, 5 working days per week\n"
    "Manual duration: about 25 seconds per invoice\n"
)

SUPPLIERS = [
    "Rawabi Office Supplies Co.",
    "Najd Printing Est.",
    "Al-Waha Cleaning Services",
    "Tihama IT Solutions",
    "Asir Catering Co.",
    "Qassim Medical Supplies",
    "Jazan Logistics Est.",
    "Hail Maintenance Co.",
    "Tabuk Stationery Est.",
    "Sharqiya Water Co.",
]

STEPS = [
    ("Outlook", "Open next invoice PDF attachment"),
    ("Adobe Reader", "Copy invoice number"),
    ("Excel", "Paste invoice number into column B"),
    ("Adobe Reader", "Copy invoice date (Hijri)"),
    ("Excel", "Copy total and paste into column D"),
    ("Adobe Reader", "Save and close the PDF"),
]


def invoices() -> list[dict]:
    from hijridate import Gregorian

    rows = []
    for i in range(10):
        g = date(2024, 11, 3 + i * 2)
        h = Gregorian(g.year, g.month, g.day).to_hijri()
        items = [(f"Item {k + 1}", 2 + (i + k) % 5, 150 + 37.5 * ((i * 3 + k) % 7)) for k in range(3)]
        subtotal = round(sum(q * p for _, q, p in items), 2)
        vat = round(subtotal * 0.15, 2)
        rows.append(
            {
                "invoice_number": f"INV-{1001 + i}",
                "supplier": SUPPLIERS[i],
                "hijri_date": f"{h.year}/{h.month:02d}/{h.day:02d}",
                "invoice_date": g.isoformat(),
                "items": items,
                "subtotal": subtotal,
                "vat": vat,
                "total": round(subtotal + vat, 2),
                # Invoice 7 uses a different label so a naive script misses it (target is 9/10).
                "total_label": "Amount Due" if i == 6 else "Total",
            }
        )
    return rows


def write_pdfs(rows: list[dict]) -> None:
    from fpdf import FPDF

    out = HERE / "invoices"
    out.mkdir(exist_ok=True)
    for r in rows:
        pdf = FPDF(format="A4")
        pdf.set_creator("Tali'a Demo B generator (synthetic)")
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 18)
        pdf.cell(0, 12, "TAX INVOICE", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 7, r["supplier"], new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 7, "VAT No. 300000000000003 (sample)", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)
        pdf.cell(0, 7, f"Invoice Number: {r['invoice_number']}", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 7, f"Invoice Date: {r['hijri_date']} H", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 7, "Bill to: Finance Department (sample)", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(6)
        pdf.set_font("Helvetica", "B", 11)
        for head, w in (("Description", 90), ("Qty", 25), ("Unit price", 35), ("Amount", 35)):
            pdf.cell(w, 8, head, border=1)
        pdf.ln()
        pdf.set_font("Helvetica", "", 11)
        for name, q, p in r["items"]:
            for val, w in ((name, 90), (str(q), 25), (f"{p:,.2f}", 35), (f"{q * p:,.2f}", 35)):
                pdf.cell(w, 8, val, border=1)
            pdf.ln()
        pdf.ln(4)
        pdf.cell(150, 7, "Subtotal (SAR)")
        pdf.cell(35, 7, f"{r['subtotal']:,.2f}", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(150, 7, "VAT 15% (SAR)")
        pdf.cell(35, 7, f"{r['vat']:,.2f}", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(150, 8, f"{r['total_label']} (SAR)")
        pdf.cell(35, 8, f"{r['total']:,.2f}", new_x="LMARGIN", new_y="NEXT")
        pdf.output(str(out / f"{r['invoice_number']}.pdf"))


def write_expected(rows: list[dict]) -> None:
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.title = "Invoices"
    ws.append(["invoice_number", "invoice_date", "total"])
    for r in rows:
        ws.append([r["invoice_number"], date.fromisoformat(r["invoice_date"]), r["total"]])
    for row in ws.iter_rows(min_row=2, min_col=2, max_col=2):
        row[0].number_format = "yyyy-mm-dd"
    wb.save(HERE / "expected.xlsx")


# ------------------------------------------------------------------ mock screens


def _font(size: int):
    from PIL import ImageFont

    for name in ("arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _window(title: str, app_color: str):
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), "#F3F3F3")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 56], fill=app_color)
    d.text((24, 14), title, fill="white", font=_font(26))
    d.rectangle([0, H - 40, W, H], fill="#202020")
    d.text((W - 360, H - 32), "SYNTHETIC MOCK-UP · Tali'a Demo B", fill="#AAAAAA", font=_font(18))
    return img, d


def screen_outlook(inv: dict, selected: int = 0):
    img, d = _window("Outlook — Inbox", "#0F6CBD")
    f = _font(24)
    d.rectangle([0, 56, 420, H - 40], fill="#FFFFFF")
    for k, s in enumerate(SUPPLIERS[:8]):
        y = 80 + k * 90
        if k == selected:
            d.rectangle([0, y - 10, 420, y + 70], fill="#CFE4FA")
        d.text((24, y), s, fill="#111", font=f)
        d.text((24, y + 34), "Invoice attached", fill="#666", font=_font(20))
    d.text((460, 90), f"From: {inv['supplier']}", fill="#111", font=_font(28))
    d.text((460, 140), f"Subject: Invoice {inv['invoice_number']}", fill="#111", font=f)
    d.rectangle([460, 200, 900, 260], outline="#0F6CBD", width=3, fill="#FFFFFF")
    d.text((480, 215), f"{inv['invoice_number']}.pdf  (88 KB)", fill="#0F6CBD", font=f)
    return img


def screen_pdf(inv: dict, highlight: str | None = None):
    img, d = _window(f"Adobe Acrobat Reader — {inv['invoice_number']}.pdf", "#B30B00")
    f = _font(28)
    d.rectangle([460, 90, 1460, H - 70], fill="#FFFFFF", outline="#CCC")
    lines = [
        ("title", "TAX INVOICE"),
        ("supplier", inv["supplier"]),
        ("number", f"Invoice Number: {inv['invoice_number']}"),
        ("date", f"Invoice Date: {inv['hijri_date']} H"),
        ("total", f"{inv['total_label']} (SAR): {inv['total']:,.2f}"),
    ]
    for k, (key, text) in enumerate(lines):
        y = 140 + k * 90 + (300 if key == "total" else 0)
        if key == highlight:
            d.rectangle([500, y - 8, 1300, y + 40], fill="#9CC3F5")
        d.text((520, y), text, fill="#111", font=_font(40) if key == "title" else f)
    return img


def screen_excel(rows: list[dict], upto: int, active_row: int, show_total: bool):
    img, d = _window("Excel — invoices_register.xlsx", "#107C41")
    f = _font(22)
    cols = [("A", 80), ("B", 300), ("C", 300), ("D", 260)]
    x0, y0, rh = 80, 120, 44
    x = x0
    for name, w in cols:
        d.rectangle([x, y0, x + w, y0 + rh], fill="#E6E6E6", outline="#BBB")
        d.text((x + 10, y0 + 10), name, fill="#333", font=f)
        x += w
    headers = ["#", "invoice_number", "invoice_date", "total"]
    for r in range(0, 20):
        y = y0 + rh * (r + 1)
        x = x0
        for c, (_, w) in enumerate(cols):
            fill = "#FFFFFF"
            if r + 1 == active_row and c in (1, 3):
                fill = "#D9F2E3"
            d.rectangle([x, y, x + w, y + rh], fill=fill, outline="#DDD")
            if r == 0:
                txt = headers[c]
            elif c == 0:
                txt = str(r + 1)
            elif r - 1 < upto:
                row = rows[(r - 1) % len(rows)]
                txt = [None, row["invoice_number"], row["invoice_date"], f"{row['total']:,.2f}"][c]
                if c == 3 and r + 1 == active_row and not show_total:
                    txt = ""
            else:
                txt = ""
            if txt:
                d.text((x + 10, y + 10), txt, fill="#111", font=f)
            x += w
    return img


def write_screenshots(rows: list[dict]) -> None:
    out = HERE / "screenshots"
    out.mkdir(exist_ok=True)
    inv = rows[0]
    screen_outlook(inv).save(out / "01_outlook.png", optimize=True)
    screen_pdf(inv).save(out / "02_invoice_open.png", optimize=True)
    screen_pdf(inv, "number").save(out / "03_invoice_number_selected.png", optimize=True)
    screen_excel(rows, upto=16, active_row=17, show_total=False).save(
        out / "04_excel_row17.png", optimize=True
    )
    screen_excel(rows, upto=16, active_row=17, show_total=True).save(
        out / "05_excel_total.png", optimize=True
    )


def write_video(rows: list[dict], fps: int = 2, loops: int = 11, seconds_per_loop: float = 27.5) -> None:
    """Draw the routine frame by frame: 11 loops × 6 steps, ~27.5 s per loop (~5:02)."""
    import cv2
    import numpy as np

    path = HERE / "invoice_routine.mp4"
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))
    labels, t = [], 0.0
    step_secs = [4.0, 4.5, 4.0, 5.0, 6.0, 4.0]  # sums to 27.5
    assert abs(sum(step_secs) - seconds_per_loop) < 1e-6

    def frames(img, secs):
        arr = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR)
        for _ in range(int(round(secs * fps))):
            vw.write(arr)

    t = 0.0  # 11 × 27.5 s = 302.5 s ≈ 5:02
    for k in range(loops):
        inv = rows[k % len(rows)]
        row_no = 7 + k
        screens = [
            screen_outlook(inv, selected=k % 8),
            screen_pdf(inv, "number"),
            screen_excel(rows, upto=k + 5, active_row=row_no, show_total=False),
            screen_pdf(inv, "date"),
            screen_excel(rows, upto=k + 6, active_row=row_no, show_total=True),
            screen_pdf(inv),
        ]
        for j, (img, secs) in enumerate(zip(screens, step_secs, strict=False)):
            labels.append(
                {
                    "loop": k + 1,
                    "step": j + 1,
                    "application": STEPS[j][0],
                    "description": STEPS[j][1],
                    "startSec": round(t, 1),
                    "endSec": round(t + secs, 1),
                }
            )
            frames(img, secs)
            t += secs
    vw.release()
    (HERE / "invoice_routine.labels.json").write_text(
        json.dumps(
            {"fps": fps, "durationSec": round(t, 1), "loops": loops, "loopLength": 6, "steps": labels},
            indent=2,
        ),
        encoding="utf-8",
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", action="store_true", help="also render invoice_routine.mp4")
    args = ap.parse_args()

    rows = invoices()
    (HERE / "task.txt").write_text(TASK, encoding="utf-8")
    write_pdfs(rows)
    write_expected(rows)
    write_screenshots(rows)
    (HERE / "ground_truth.json").write_text(
        json.dumps(
            {
                "invoices": [{k: v for k, v in r.items() if k != "items"} for r in rows],
                "steps": [
                    {"order": i + 1, "application": a, "description": d} for i, (a, d) in enumerate(STEPS)
                ],
                "inferredSteps": [4, 6],
                "frequencyPerDay": 120,
                "secondsPerRun": 25,
                "workingDaysPerWeek": 5,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    if args.video:
        write_video(rows)
    print("Demo B assets written to", HERE)


if __name__ == "__main__":
    main()
