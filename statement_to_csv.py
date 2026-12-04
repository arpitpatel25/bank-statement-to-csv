"""Bank statement (PDF, scan or photo) -> CSV of transactions, with a check that the balances add up
and the box on the page each value was read from.

    pip install "readanydoc[engine]"
    export ANTHROPIC_API_KEY=...
    python statement_to_csv.py sample-statement.pdf

Writes <name>.csv (one row per transaction), <name>.json (everything + citations)
and <name>-boxes.png (the first page with the citations drawn on it).
"""
import csv
import json
import sys
from pathlib import Path
from typing import Optional

import pypdfium2 as pdfium
import readanydoc
from PIL import Image, ImageDraw
from pydantic import BaseModel, Field


class Transaction(BaseModel):
    date: str = Field(description="as YYYY-MM-DD when the date is unambiguous")
    description: str
    money_out: Optional[float] = Field(None, description="debit, as a positive number")
    money_in: Optional[float] = Field(None, description="credit, as a positive number")
    balance: Optional[float] = Field(None, description="running balance printed on that row")


class Statement(BaseModel):
    bank: Optional[str] = None
    account_holder: Optional[str] = None
    account_number: Optional[str] = Field(None, description="as printed, masked digits included")
    period_start: Optional[str] = None
    period_end: Optional[str] = None
    currency: Optional[str] = None
    opening_balance: Optional[float] = None
    closing_balance: Optional[float] = None
    transactions: list[Transaction] = Field([], description="every transaction row, in order; not the opening balance row")


def checks(s: Statement) -> list[str]:
    """The statement's own arithmetic: every running balance, and opening + in - out = closing."""
    problems = []
    bal = s.opening_balance
    for i, t in enumerate(s.transactions, 1):
        if bal is None:
            break
        bal = round(bal - (t.money_out or 0) + (t.money_in or 0), 2)
        if t.balance is not None and abs(bal - t.balance) > 0.01:
            problems.append(f"row {i} ({t.date} {t.description}): balance should be {bal:.2f}, statement says {t.balance:.2f}")
            bal = t.balance
    if bal is not None and s.closing_balance is not None and abs(bal - s.closing_balance) > 0.01:
        problems.append(f"transactions end at {bal:.2f}, closing balance says {s.closing_balance:.2f}")
    return problems


def first_page(path: Path) -> Image.Image:
    if path.suffix.lower() == ".pdf":
        return pdfium.PdfDocument(str(path))[0].render(scale=2).to_pil().convert("RGB")
    return Image.open(path).convert("RGB")


def draw_boxes(path: Path, citations: dict, out: Path) -> None:
    page = first_page(path)
    w, h = page.size
    draw = ImageDraw.Draw(page)
    for field, cites in citations.items():
        for c in cites:
            b = c.get("bbox")
            if not b or b.get("page", 1) != 1:
                continue
            x0, y0 = b["left"] * w, b["top"] * h
            x1, y1 = x0 + b["width"] * w, y0 + b["height"] * h
            color = (14, 120, 80) if c.get("confidence") == "high" else (200, 120, 20)
            draw.rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], outline=color, width=3)
    page.save(out)


def main(path: Path) -> None:
    result = readanydoc.extract(path, schema=Statement)
    st: Statement = result.data
    citations = {k: [c.model_dump(exclude_none=True) for c in v] for k, v in result.citations.items()}
    with open(path.with_suffix(".csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "description", "money_out", "money_in", "balance"])
        for t in st.transactions:
            w.writerow([t.date, t.description, t.money_out, t.money_in, t.balance])
    out = {
        "data": st.model_dump(),
        "checks_failed": checks(st),
        "citations": citations,
        "warnings": result.warnings,
        "cost_usd": result.usage.cost_usd,
        "seconds": round(result.usage.seconds, 1),
    }
    path.with_suffix(".json").write_text(json.dumps(out, indent=2))
    draw_boxes(path, citations, path.with_name(path.stem + "-boxes.png"))
    print(f"{len(st.transactions)} transactions -> {path.with_suffix('.csv').name}")
    print(f"opening {st.opening_balance}, closing {st.closing_balance}")
    print("checks failed:", out["checks_failed"] or "none")
    print(f"cost ${out['cost_usd']:.4f}, {out['seconds']} s")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "sample-statement.pdf"))
