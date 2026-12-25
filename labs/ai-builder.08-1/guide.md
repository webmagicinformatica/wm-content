# Lab: Extract invoices into validated JSON and SQLite

**Goal.** Build a document extraction pipeline for supplier invoices: extract text from PDFs, have a model fill a Pydantic `Invoice` schema, validate the result with business rules in code, send failures to a review queue, store valid invoices in SQLite exactly once (keyed by the file's hash), and measure field accuracy against known values. Optionally, read a scanned invoice with a vision model.

**Where and cost.** Your `ai-builder-lab` Codespace, with Ollama running inside it. No API key or paid service. The optional vision model is a download of a few gigabytes; check the size on the model's Ollama page and your Codespace's free disk space (`df -h /`) before you pull it. Time: about 40 minutes.

**Before you start.** Continue in your `ai-builder-lab` Codespace from the previous lab:

```bash
docker start ollama
cd /workspaces/ai-builder-lab
uv sync
```

## 1. Create the sample invoice pack

The pack has three digital PDFs with a real text layer, one scanned image with no text layer, a list of approved suppliers, and the true values of every invoice for scoring. All suppliers and amounts are fictional. One PDF has a total that doesn't match its line items, on purpose.

1. Add Pillow, which draws the scanned image:

```bash
uv add pillow
```

2. Create `scripts/make_invoices.py`:

```python
"""Write the sample invoice pack (fictional suppliers and amounts) to data/invoices/:
three digital PDFs, one scanned image, suppliers.csv and expected.json (the true values, for scoring).

    uv run python scripts/make_invoices.py
"""

import csv
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path("data/invoices")

INVOICES = {
    "inv-1001.pdf": {
        "supplier": "Himalaya Tent Works", "invoice_number": "HTW-2026-1187", "invoice_date": "2026-11-03",
        "due_date": "2026-12-03", "currency": "INR",
        "lines": [("Trailhead 2 Tent", 10, 3200), ("Tent pole repair kit", 20, 150)], "total": 35000,
    },
    "inv-1002.pdf": {
        "supplier": "Sahyadri Footwear Co", "invoice_number": "SFC-88412", "invoice_date": "2026-11-10",
        "due_date": "2026-12-10", "currency": "INR",
        "lines": [("Ridge Hiking Boots", 12, 2100), ("Boot laces (pair)", 24, 60)], "total": 26640,
    },
    # Its total doesn't match the line items: this one must land in the review queue.
    "inv-1003.pdf": {
        "supplier": "Coastline Outdoor Supplies", "invoice_number": "COS-5521", "invoice_date": "2026-11-18",
        "due_date": "2026-12-18", "currency": "INR",
        "lines": [("Trail Backpack 40 L", 8, 2600), ("Rain cover", 8, 350)], "total": 25600,
    },
    "inv-1004-scan.png": {
        "supplier": "Nilgiri Gas & Stoves", "invoice_number": "NGS-0907", "invoice_date": "2026-11-21",
        "due_date": "2026-12-21", "currency": "INR",
        "lines": [("Camp Gas Canister 450 g", 40, 300)], "total": 12000,
    },
}

SUPPLIERS = ["Himalaya Tent Works", "Sahyadri Footwear Co", "Coastline Outdoor Supplies", "Nilgiri Gas & Stoves"]


def invoice_lines(inv: dict) -> list[str]:
    rows = [inv["supplier"].upper(), "TAX INVOICE", "",
            f"Invoice number: {inv['invoice_number']}",
            f"Invoice date: {inv['invoice_date']}",
            f"Due date: {inv['due_date']}",
            "Bill to: TrailMart Retail, Pune (accounts@example.com)", "",
            "Description                      Qty    Unit price    Amount"]
    for desc, qty, price in inv["lines"]:
        rows.append(f"{desc:<32} {qty:>3}    {price:>10,}    {qty * price:>8,}")
    rows += ["", f"TOTAL ({inv['currency']}): {inv['total']:,}", "", "Thank you for your business."]
    return rows


def _esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def write_pdf(path: Path, lines: list[str]) -> None:
    """A one-page PDF with real text (Courier), so pypdf can extract it."""
    ops = [f"BT /F1 10 Tf 60 {780 - 16 * i} Td ({_esc(t)}) Tj ET" for i, t in enumerate(lines)]
    stream = "\n".join(ops).encode("cp1252")
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>",
    ]
    out, offsets = bytearray(b"%PDF-1.4\n"), []
    for i, body in enumerate(objs, start=1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    path.write_bytes(bytes(out))


def write_scan(path: Path, lines: list[str]) -> None:
    """An image of a slightly tilted, blurred page: no text layer, like a phone photo of paper."""
    img = Image.new("L", (1100, 760), 248)
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("DejaVuSansMono.ttf", 20)
    except OSError:
        font = ImageFont.load_default(size=20)
    for i, t in enumerate(lines):
        draw.text((50, 40 + 34 * i), t, fill=30, font=font)
    img = img.rotate(1.2, fillcolor=248, expand=True).filter(ImageFilter.GaussianBlur(0.6))
    img.convert("RGB").save(path)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    expected = {}
    for name, inv in INVOICES.items():
        lines = invoice_lines(inv)
        (write_scan if name.endswith(".png") else write_pdf)(OUT / name, lines)
        expected[name] = {
            "supplier": inv["supplier"], "invoice_number": inv["invoice_number"],
            "invoice_date": inv["invoice_date"], "due_date": inv["due_date"], "currency": inv["currency"],
            "line_items": [{"description": d, "quantity": q, "unit_price": p, "amount": q * p} for d, q, p in inv["lines"]],
            "total": inv["total"],
        }
    with (OUT / "suppliers.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["supplier"])
        w.writerows([s] for s in SUPPLIERS)
    (OUT / "expected.json").write_text(json.dumps(expected, indent=2), encoding="utf-8")
    print(f"wrote {len(INVOICES)} invoices, suppliers.csv and expected.json to {OUT}/")


if __name__ == "__main__":
    main()
```

3. Run it and look at the files:

```bash
uv run python scripts/make_invoices.py
ls data/invoices
```

You see `inv-1001.pdf`, `inv-1002.pdf`, `inv-1003.pdf`, `inv-1004-scan.png`, `suppliers.csv` and `expected.json`. Open a PDF and the PNG from the Explorer to see what the pipeline will read.

## 2. Write the pipeline

`extract/invoices.py` follows the pipeline from document to database:

- **Text first.** A digital PDF has a text layer, so `pypdf` extracts the text cheaply and exactly. A PDF with almost no text is a scan and needs OCR or a vision model.
- **Schema.** The model gets the text and a description of the JSON to return, in JSON mode. Pydantic then checks types: dates must parse, quantities must be positive, there must be at least one line item.
- **Business rules in code.** `validate()` checks what a schema can't: each line's quantity times price equals its amount, the line items add up to the total, dates are sensible, and the supplier is in `suppliers.csv`.
- **Review queue.** Anything that fails extraction or validation goes to `review_queue.jsonl` with the reasons, for a person. Nothing invalid reaches the database.
- **Idempotent storage.** Each file's SHA-256 hash is the primary key in `invoices.db`. A file that is already stored or queued is skipped, so a second run adds nothing.
- **Accuracy report.** Every extracted field is compared with `expected.json`.

1. Create the folder `extract` with an empty `extract/__init__.py`. Create `extract/invoices.py`:

```python
"""Invoice extraction pipeline: document -> text (or image) -> model -> validated Invoice -> SQLite.

    uv run python -m extract.invoices              # process data/invoices/, then print the accuracy report
    TIMEOUT_S=600 LLM_FALLBACK_MODEL= VISION_MODEL=qwen2.5vl:3b uv run python -m extract.invoices --retry-review
"""

import base64
import csv
import hashlib
import json
import os
import sqlite3
import sys
from datetime import date, datetime, timezone
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError
from pypdf import PdfReader

from copilot.llm import LLMError, chat

FOLDER = Path("data/invoices")
DB = Path("invoices.db")
REVIEW = Path("review_queue.jsonl")
VISION_MODEL = os.getenv("VISION_MODEL", "")  # empty = no vision model: scanned images go to review
TOLERANCE = 1.0  # rupees of rounding allowed when adding up line items


class LineItem(BaseModel):
    description: str
    quantity: float = Field(gt=0)
    unit_price: float = Field(ge=0)
    amount: float = Field(ge=0)


class Invoice(BaseModel):
    supplier: str
    invoice_number: str
    invoice_date: date
    due_date: date | None = None
    currency: str = Field(default="INR", min_length=3, max_length=3)
    line_items: list[LineItem] = Field(min_length=1)
    total: float = Field(gt=0)


PROMPT = """Extract the invoice into JSON with exactly these keys:
{"supplier": str, "invoice_number": str, "invoice_date": "YYYY-MM-DD", "due_date": "YYYY-MM-DD" or null,
 "currency": "INR", "line_items": [{"description": str, "quantity": number, "unit_price": number, "amount": number}],
 "total": number}
Copy values exactly as printed. Numbers without commas or currency signs. The supplier is the company that issued
the invoice (at the top), not the customer in "Bill to". Reply with JSON only."""


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pdf_text(path: Path) -> str:
    return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages).strip()


def extract(path: Path) -> dict:
    """Ask the model for the invoice as JSON. Text PDFs go as text; images go to the vision model if one is set."""
    if path.suffix.lower() == ".pdf":
        text = pdf_text(path)
        if len(text) < 40:
            raise ValueError("no text layer: this PDF is a scan; needs OCR or a vision model")
        messages = [{"role": "system", "content": PROMPT}, {"role": "user", "content": text}]
        model = None
    else:
        if not VISION_MODEL:
            raise ValueError("scanned image and no VISION_MODEL set: send to a person")
        b64 = base64.b64encode(path.read_bytes()).decode()
        messages = [{"role": "user", "content": [
            {"type": "text", "text": PROMPT},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
        ]}]
        model = VISION_MODEL
    r = chat(messages, model=model, temperature=0, max_tokens=600, response_format={"type": "json_object"}, user="extract")
    return json.loads(r.text)


def load_suppliers(path: Path = FOLDER / "suppliers.csv") -> set[str]:
    with path.open(encoding="utf-8") as f:
        return {row["supplier"].strip().lower() for row in csv.DictReader(f)}


def validate(inv: Invoice, suppliers: set[str]) -> list[str]:
    """Business rules the schema can't express. An empty list means the invoice is valid."""
    problems = []
    for item in inv.line_items:
        if abs(item.quantity * item.unit_price - item.amount) > TOLERANCE:
            problems.append(f"line '{item.description}': {item.quantity:g} x {item.unit_price:g} != {item.amount:g}")
    lines_sum = sum(i.amount for i in inv.line_items)
    if abs(lines_sum - inv.total) > TOLERANCE:
        problems.append(f"line items add up to {lines_sum:g} but the total is {inv.total:g}")
    if inv.invoice_date > date.today():
        problems.append(f"invoice date {inv.invoice_date} is in the future")
    if inv.due_date and inv.due_date < inv.invoice_date:
        problems.append("due date is before the invoice date")
    if inv.supplier.strip().lower() not in suppliers:
        problems.append(f"supplier '{inv.supplier}' is not in suppliers.csv")
    return problems


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(DB)
    con.execute("""create table if not exists invoices (
        file_hash text primary key, file text, supplier text, invoice_number text,
        invoice_date text, total real, data text, created_at text)""")
    return con


def to_review(file: str, fhash: str, reason: list[str], raw: dict | None) -> None:
    row = {"file": file, "file_hash": fhash, "problems": reason, "extracted": raw,
           "queued_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    with REVIEW.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")


def reviewed_hashes() -> set[str]:
    if not REVIEW.exists():
        return set()
    return {json.loads(l)["file_hash"] for l in REVIEW.read_text(encoding="utf-8").splitlines() if l.strip()}


def process(folder: Path = FOLDER, retry_review: bool = False) -> dict:
    con, suppliers = connect(), load_suppliers(folder / "suppliers.csv")
    queued = set() if retry_review else reviewed_hashes()
    counts = {"stored": 0, "review": 0, "skipped": 0}
    results = {}
    for path in sorted(p for p in folder.iterdir() if p.suffix.lower() in (".pdf", ".png", ".jpg", ".jpeg")):
        fhash = file_hash(path)
        stored = con.execute("select data from invoices where file_hash = ?", (fhash,)).fetchone()
        if stored or fhash in queued:  # the same file again: nothing new to do
            counts["skipped"] += 1
            print(f"skip    {path.name} (already processed)")
            if stored:
                results[path.name] = json.loads(stored[0])
            continue
        raw = None
        try:
            raw = extract(path)
            inv = Invoice.model_validate(raw)
            problems = validate(inv, suppliers)
        except (ValueError, ValidationError) as e:  # json errors are ValueErrors too
            problems = [str(e).splitlines()[0]]
        except LLMError as e:  # the model timed out or failed: a person looks at it, the run goes on
            problems = [f"model call failed: {e}"]
        if raw:
            results[path.name] = raw
        if problems:
            to_review(path.name, fhash, problems, raw)
            counts["review"] += 1
            print(f"REVIEW  {path.name}: {'; '.join(problems)}")
            continue
        con.execute("insert into invoices values (?, ?, ?, ?, ?, ?, ?, ?)", (
            fhash, path.name, inv.supplier, inv.invoice_number, inv.invoice_date.isoformat(), inv.total,
            inv.model_dump_json(), datetime.now(timezone.utc).isoformat(timespec="seconds")))
        con.commit()
        counts["stored"] += 1
        print(f"stored  {path.name}: {inv.supplier}, {inv.invoice_number}, total {inv.total:g}")
    for row in (json.loads(l) for l in REVIEW.read_text(encoding="utf-8").splitlines() if l.strip()) if REVIEW.exists() else []:
        results.setdefault(row["file"], row["extracted"])
    return {"counts": counts, "results": results}


FIELDS = ["supplier", "invoice_number", "invoice_date", "due_date", "currency", "total", "line_items"]


def same(field: str, got, want) -> bool:
    if got is None:
        return want is None
    if field == "total":
        try:
            return abs(float(got) - float(want)) <= TOLERANCE
        except (TypeError, ValueError):
            return False
    if field == "line_items":
        try:
            return len(got) == len(want) and all(abs(float(g["amount"]) - w["amount"]) <= TOLERANCE for g, w in zip(got, want))
        except (TypeError, KeyError, ValueError):
            return False
    return str(got).strip().lower() == str(want).strip().lower()


def accuracy(results: dict, expected_path: Path = FOLDER / "expected.json") -> None:
    """Field accuracy against the true values, for every document the model extracted."""
    expected = json.loads(expected_path.read_text(encoding="utf-8"))
    right = {f: 0 for f in FIELDS}
    n = 0
    for name, want in expected.items():
        got = results.get(name)
        if not got:
            print(f"  {name}: not extracted")
            continue
        n += 1
        wrong = [f for f in FIELDS if not same(f, got.get(f), want[f])]
        for f in FIELDS:
            right[f] += f not in wrong
        print(f"  {name}: {len(FIELDS) - len(wrong)}/{len(FIELDS)} fields right" + (f" (wrong: {', '.join(wrong)})" if wrong else ""))
    if n:
        print("field accuracy over", n, "extracted documents:")
        for f in FIELDS:
            print(f"  {f:<15} {right[f]}/{n}")


if __name__ == "__main__":
    out = process(retry_review="--retry-review" in sys.argv)
    c = out["counts"]
    print(f"\nstored {c['stored']}, sent to review {c['review']}, skipped {c['skipped']}")
    total = sqlite3.connect(DB).execute("select count(*) from invoices").fetchone()[0]
    print(f"invoices.db now holds {total} invoices\n")
    if "--no-report" not in sys.argv:
        accuracy(out["results"])
```

2. Keep the review queue out of Git (`invoices.db` is already ignored by the `*.db` rule):

```bash
echo "review_queue.jsonl" >> .gitignore
```

## 3. Run it twice

1. Process the pack:

```bash
uv run python -m extract.invoices
```

```text
stored  inv-1001.pdf: HIMALAYA TENT WORKS, HTW-2026-1187, total 35000
stored  inv-1002.pdf: SAHYADRI FOOTWEAR CO, SFC-88412, total 26640
REVIEW  inv-1003.pdf: line items add up to 23600 but the total is 25600
REVIEW  inv-1004-scan.png: scanned image and no VISION_MODEL set: send to a person

stored 2, sent to review 2, skipped 0
invoices.db now holds 2 invoices

  inv-1001.pdf: 7/7 fields right
  inv-1002.pdf: 7/7 fields right
  inv-1003.pdf: 7/7 fields right
  inv-1004-scan.png: not extracted
field accuracy over 3 extracted documents:
  supplier        3/3
  invoice_number  3/3
  invoice_date    3/3
  due_date        3/3
  currency        3/3
  total           3/3
  line_items      3/3
```

Two invoices are stored. `inv-1003.pdf` is in the review queue because its line items add up to 23,600 while its total says 25,600: the model read it correctly, and the rule caught the supplier's mistake. The scan is queued because no vision model is set. Your field results can differ: a 1.5B model sometimes misreads a field, and the report tells you which one.

2. Run it again:

```bash
uv run python -m extract.invoices
```

```text
skip    inv-1001.pdf (already processed)
skip    inv-1002.pdf (already processed)
skip    inv-1003.pdf (already processed)
skip    inv-1004-scan.png (already processed)

stored 0, sent to review 0, skipped 4
invoices.db now holds 2 invoices

  inv-1001.pdf: 7/7 fields right
  inv-1002.pdf: 7/7 fields right
  inv-1003.pdf: 7/7 fields right
  inv-1004-scan.png: not extracted
field accuracy over 3 extracted documents:
  supplier        3/3
  invoice_number  3/3
  invoice_date    3/3
  due_date        3/3
  currency        3/3
  total           3/3
  line_items      3/3
```

Every file is skipped and the count in `invoices.db` stays the same: the hashes make the pipeline safe to re-run, for example after a crash halfway through a folder.

3. Look inside the database and the queue:

```bash
uv run python -c "
import sqlite3
for row in sqlite3.connect('invoices.db').execute('select file, supplier, invoice_number, invoice_date, total from invoices'):
    print(row)
"
cat review_queue.jsonl
```

## 4. Optional: read the scan with a vision model

Skip this step if your Codespace is short on disk space. The pipeline already handles the scan safely by sending it to a person.

1. Pull a small vision model and check that it is listed:

```bash
docker exec ollama ollama pull qwen2.5vl:3b
docker exec ollama ollama list
```

2. Process again with the vision model. `--retry-review` gives queued files another try:

```bash
TIMEOUT_S=600 LLM_FALLBACK_MODEL= VISION_MODEL=qwen2.5vl:3b uv run python -m extract.invoices --retry-review
```

The two extra settings matter. Reading an image on CPU takes longer than the usual request timeout, so `TIMEOUT_S=600` allows up to ten minutes per call. And `LLM_FALLBACK_MODEL=` (empty) turns off the fallback model for this run: the fallback is a small text-only model, and sending it the image would only produce a wrong answer. If the vision call still fails or times out, `process()` catches the `LLMError` and sends the scan to the review queue with the reason `model call failed`, so the run finishes either way.

```text
skip    inv-1001.pdf (already processed)
skip    inv-1002.pdf (already processed)
REVIEW  inv-1003.pdf: line items add up to 23600 but the total is 25600
stored  inv-1004-scan.png: NILGIRI GAS & STOVES, NGS-0907, total 12000

stored 1, sent to review 1, skipped 2
invoices.db now holds 3 invoices

  inv-1001.pdf: 7/7 fields right
  inv-1002.pdf: 7/7 fields right
  inv-1003.pdf: 7/7 fields right
  inv-1004-scan.png: 7/7 fields right
field accuracy over 4 extracted documents:
  supplier        4/4
  invoice_number  4/4
  invoice_date    4/4
  due_date        4/4
  currency        4/4
  total           4/4
  line_items      4/4
```

The scan was sent to the vision model as an image, its fields passed validation, and the invoice was stored. Your run can differ: if a field is misread, the scan goes back to the review queue with the reasons. In this run the call took about a minute; on a busy Codespace allow several. `inv-1003.pdf` is queued again, because its totals still don't add up. Each retry adds a new line to the queue; in a real system a person would clear the queue after reviewing it.

## 5. Add tests and commit

1. Create `tests/test_invoices.py`. It tests the validation rules without a model, and checks that a failed model call sends the file to review instead of crashing the run:

```python
"""Validation rules for extracted invoices: no model needed."""

from datetime import date, timedelta

from extract.invoices import Invoice, validate

SUPPLIERS = {"himalaya tent works"}


def invoice(**changes):
    data = {"supplier": "Himalaya Tent Works", "invoice_number": "HTW-1", "invoice_date": "2026-11-03",
            "due_date": "2026-12-03", "currency": "INR", "total": 3500,
            "line_items": [{"description": "Tent", "quantity": 1, "unit_price": 3200, "amount": 3200},
                           {"description": "Kit", "quantity": 2, "unit_price": 150, "amount": 300}]}
    data.update(changes)
    return Invoice.model_validate(data)


def test_a_good_invoice_passes():
    assert validate(invoice(), SUPPLIERS) == []


def test_totals_must_add_up():
    assert any("add up" in p for p in validate(invoice(total=4000), SUPPLIERS))


def test_unknown_supplier_and_bad_dates():
    problems = validate(invoice(supplier="Someone Else", due_date="2026-10-01"), SUPPLIERS)
    assert any("suppliers.csv" in p for p in problems)
    assert any("due date" in p for p in problems)
    future = (date.today() + timedelta(days=30)).isoformat()
    assert any("future" in p for p in validate(invoice(invoice_date=future, due_date=None), SUPPLIERS))


def test_a_failed_model_call_goes_to_review(tmp_path, monkeypatch):
    import json

    from copilot.llm import LLMError
    from extract import invoices

    folder = tmp_path / "invoices"
    folder.mkdir()
    (folder / "suppliers.csv").write_text("supplier\nHimalaya Tent Works\n", encoding="utf-8")
    (folder / "scan.png").write_bytes(b"not really an image")
    monkeypatch.chdir(tmp_path)  # invoices.db and review_queue.jsonl are written here

    def timed_out(path):
        raise LLMError("request timed out")

    monkeypatch.setattr(invoices, "extract", timed_out)
    invoices.process(folder)  # must not crash
    queued = [json.loads(l) for l in (tmp_path / "review_queue.jsonl").read_text(encoding="utf-8").splitlines()]
    assert queued[0]["file"] == "scan.png"
    assert "model call failed" in queued[0]["problems"][0]
```

2. Run the code-only tests, then commit and push:

```bash
uv run pytest -m "not ollama" -q
git add scripts/make_invoices.py extract tests/test_invoices.py data/invoices .gitignore pyproject.toml uv.lock
git commit -m "Add invoice extraction pipeline with validation, review queue and SQLite"
git push
```

## Check your work

- `invoices.db` holds each valid invoice once, and `inv-1003.pdf` is in `review_queue.jsonl` with the reason that its totals don't add up.
- A second `uv run python -m extract.invoices` reports every file as skipped and adds nothing.
- The run prints the field accuracy report.

## Clean up

Stop the Codespace when you take a break (it keeps your files and the downloaded models); keep everything for the next lab. If you pulled the vision model and need the disk space back, remove it with `docker exec ollama ollama rm qwen2.5vl:3b`.
