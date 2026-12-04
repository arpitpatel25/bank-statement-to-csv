"""Makes sample-statement.pdf: a made-up bank statement (no real bank or person) to try the script on."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1654, 2339  # A4 at 200 dpi


def font(size, bold=False):
    for f in (("/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"),
              ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


opening = 2450.00
rows = [("2026-03-02", "Card payment  CORNER GROCERY", 64.20, None),
        ("2026-03-03", "Salary  BLUE HERON DESIGN LTD", None, 3200.00),
        ("2026-03-05", "Direct debit  CITY WATER", 38.75, None),
        ("2026-03-07", "Transfer to savings", 500.00, None),
        ("2026-03-10", "Card payment  RAIL TICKETS", 23.40, None),
        ("2026-03-12", "Rent  MAPLE COURT HOMES", 1150.00, None),
        ("2026-03-15", "Refund  ONLINE BOOKSHOP", None, 18.99),
        ("2026-03-18", "Card payment  PHARMACY", 12.60, None),
        ("2026-03-21", "Direct debit  MOBILE PHONE", 29.00, None),
        ("2026-03-24", "Cash withdrawal  ATM 2231", 100.00, None),
        ("2026-03-27", "Interest", None, 1.42),
        ("2026-03-30", "Card payment  CORNER GROCERY", 47.85, None)]

img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
d.text((120, 110), "Riverstone Community Bank", font=font(50, True), fill="black")
d.text((120, 180), "Current account statement", font=font(30), fill="black")
d.text((120, 260), "Account holder  Sam Example", font=font(28), fill="black")
d.text((120, 302), "Account number  ****4417", font=font(28), fill="black")
d.text((1000, 260), "Period  2026-03-01 to 2026-03-31", font=font(28), fill="black")
d.text((1000, 302), "Currency  USD", font=font(28), fill="black")

y = 400
d.rectangle([120, y, W - 120, y + 58], fill=(235, 235, 235))
for x, t in [(140, "Date"), (360, "Description"), (980, "Money out"), (1160, "Money in"), (1350, "Balance")]:
    d.text((x, y + 13), t, font=font(26, True), fill="black")
y += 58
bal = opening
d.text((140, y + 14), "2026-03-01", font=font(26), fill="black")
d.text((360, y + 14), "Opening balance", font=font(26), fill="black")
d.text((1350, y + 14), f"{bal:,.2f}", font=font(26), fill="black")
y += 56
for date, desc, out, inn in rows:
    bal = round(bal - (out or 0) + (inn or 0), 2)
    d.text((140, y + 14), date, font=font(26), fill="black")
    d.text((360, y + 14), desc, font=font(26), fill="black")
    if out is not None:
        d.text((980, y + 14), f"{out:,.2f}", font=font(26), fill="black")
    if inn is not None:
        d.text((1160, y + 14), f"{inn:,.2f}", font=font(26), fill="black")
    d.text((1350, y + 14), f"{bal:,.2f}", font=font(26), fill="black")
    y += 56
    d.line([120, y, W - 120, y], fill=(210, 210, 210), width=2)
total_out = sum(r[2] or 0 for r in rows)
total_in = sum(r[3] or 0 for r in rows)
y += 40
for label, value in [("Total money out", total_out), ("Total money in", total_in), ("Closing balance", bal)]:
    d.text((900, y), label, font=font(28, label == "Closing balance"), fill="black")
    d.text((1350, y), f"{value:,.2f}", font=font(28, label == "Closing balance"), fill="black")
    y += 52
d.text((120, y + 100), "This is a made-up statement for testing. Riverstone Community Bank does not exist.", font=font(24), fill="black")
img.save("sample-statement.pdf", resolution=200)
print("opening", opening, "out", round(total_out, 2), "in", round(total_in, 2), "closing", bal)
