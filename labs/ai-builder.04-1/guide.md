# Lab: Parse, chunk and index the TrailMart help centre

**Goal.** Give the Copilot TrailMart's own knowledge. You generate the fictional help centre (Markdown pages, an FAQ and a two-page PDF returns policy with a table), parse it so the table survives as a Markdown table, chunk it by headings with a size limit and overlap (each chunk prefixed with its document and section titles), embed the chunks with `nomic-embed-text` in Ollama, and store them in a local SQLite index you can search.

**Where and cost.** Your `ai-builder-lab` Codespace, with Ollama running inside it. No API key or paid service. Time: about 40 minutes.

**Before you start.** Continue in your `ai-builder-lab` Codespace:

```bash
docker start ollama
cd /workspaces/ai-builder-lab
uv sync
```

## 1. Create the help-centre pack

1. Add the three packages this part needs: NumPy for vector maths, `rank-bm25` for keyword search in the next lab, and `pypdf` to read PDFs:

```bash
uv add numpy rank-bm25 pypdf
```

2. Create `scripts/make_helpcenter.py`. It writes every help page and builds the PDF by hand in plain PDF syntax, so you need no PDF library to create it. All of it is fictional:

```python
"""Write the fictional TrailMart help centre to data/helpcenter/: Markdown pages, an FAQ and a two-page PDF
returns policy with a table.   uv run python scripts/make_helpcenter.py

Everything here is made up for the labs. The PDF is written by hand (plain PDF syntax), so no extra package is needed.
"""

from pathlib import Path

OUT = Path("data/helpcenter")

PAGES = {
    "returns": """# Returns

## Return window
You can return most items within 30 days of delivery. The item must be unused and in its original packaging, with all parts and labels.
Some categories have their own rules: see the returns policy PDF for the table of categories.

## How to start a return
Sign in, open My orders, choose the order and select Return item. Pick a reason and a pickup slot.
Pack the item in its original packaging and keep the return label we email you.

## Refunds
We refund to the original payment method after inspection of the returned item.
Refunds reach your account within 5 to 7 working days after the inspection.
Cash on delivery orders are refunded to a bank account you add in My orders.

## Damaged or wrong items
If an item arrives damaged, or we sent the wrong item, we arrange a free return pickup.
Report it within 48 hours of delivery with a photo, from My orders or by email to support@example.com.
""",
    "delivery": """# Delivery

## Delivery times
Standard delivery takes 3 to 5 working days.
Express delivery takes 1 to 2 working days and is available in metro cities only.
Remote areas can take longer; the checkout page shows the expected date for your pin code.

## Delivery charges
We offer free standard delivery on orders over ₹2,999.
Below that, the delivery charge is shown at checkout before you pay.

## Tracking your order
When your order ships, we send a tracking link by email/SMS.
The tracking link shows the courier and the latest status. If the status has not changed for 3 days, contact support@example.com.

## Missed deliveries
The courier tries twice. After two missed attempts the parcel comes back to us and we refund the order in full.
""",
    "warranty": """# Warranty

## What the warranty covers
Tents and backpacks have a warranty of 2 years against manufacturing defects, from the date of delivery.
Examples of manufacturing defects: a seam that splits along its stitching, a zip that fails in normal use, a broken buckle mount.

## What it does not cover
The warranty does not cover normal wear and tear, damage from accidents, fire or sharp objects, or changes you made to the product.

## How to claim
Email support@example.com with your order id, a short description and photos of the defect.
We repair the item, replace it, or refund it if we can do neither.
""",
    "sizing": """# Sizing

## Hiking boots
Our hiking boots run small. Order hiking boots half a size up from your usual shoe size.
Try boots on in the evening, with the socks you will hike in.

## Clothing
Jackets and fleeces follow standard Indian and EU sizes. Check the size chart on each product page.
Base layers are a close fit; choose one size up if you prefer a looser fit.

## Backpacks
Backpack sizes are based on torso length, not height. Measure from the bone at the base of your neck to the top of your hip bones.
""",
    "payments": """# Payments

## Ways to pay
We accept UPI, cards (debit and credit) and net banking.
You can pay cash on delivery for orders up to ₹10,000.

## Failed payments
If money left your account but the order failed, it is returned automatically by your bank, usually within a few working days.
If it has not arrived after 7 working days, email support@example.com with the transaction reference.

## Invoices
A GST invoice is attached to your order confirmation email and is available in My orders.
""",
    "account": """# Your account

## Reset your password
On the sign-in page, use the Forgot password link and enter your email address.
We send a reset link that works for 30 minutes. Check your spam folder if it does not arrive.

## Change your details
You can change your name, phone number and addresses in Account settings.

## Delete your account
You can delete your account from account settings: open Account settings, then Delete account.
Deleting your account removes your saved addresses and wish list. We keep order records that the law requires us to keep.
""",
    "care-tents": """# Caring for your tent

## After every trip
Shake out dirt and leaves, and wipe the groundsheet.
Always dry completely before storing, even if the tent was packed away dry. A damp tent grows mould within days.

## Cleaning
Clean by hand with a sponge, cold water and mild soap. You should never machine wash a tent, and never use detergent or bleach: they damage the waterproof coating.

## Storing
Store the tent loosely in a cool, dry place, not tightly rolled in its bag for months.
""",
    "care-boots": """# Caring for your boots

## Cleaning
After each hike, remove the laces and clean off mud with a soft brush and cold water.

## Drying
Stuff wet boots with newspaper and dry them at room temperature, away from direct heat. Heaters, fires and direct sun crack the leather and weaken the glue.

## Waterproofing
Re-proof leather boots with a wax suited to your boots a few times a season.
""",
    "faq": """# Frequently asked questions

## How do I contact support?
Email support@example.com. We reply within one working day.

## How long are gift cards valid?
Gift cards are valid for 12 months from the date of purchase.

## Do you have a physical shop?
No. TrailMart sells online only and delivers across India.

## Notice: camping stoves
Orders TM-51842, TM-51843 and TM-51907 included Summit 2 camping stoves from a batch with a faulty gas valve.
If your order id is one of these, stop using the stove and email support@example.com for a free replacement.

## Notice: tent poles
Orders TM-50288, TM-50301 and TM-50347 included Ridge 3 tents with a pole section that can crack in cold weather.
We are sending a replacement pole set to these orders automatically. You don't need to do anything.

## Notice: rain jackets
Orders TM-52110, TM-52131 and TM-52196 included Monsoon rain jackets with a mislabelled size: the label says M, but the jacket is an L.
If your order id is one of these and the jacket doesn't fit, you can exchange it for free within 60 days of delivery.

## Notice: delayed orders
Orders TM-51520, TM-51547 and TM-51588 were delayed by a warehouse move and will arrive 4 working days later than first shown.
""",
}

# The PDF: two pages. Each line is (x, y, font, size, text); F1 = Helvetica, F2 = Helvetica-Bold.
PDF_PAGES = [
    [
        (72, 760, "F2", 16, "TrailMart Returns Policy"),
        (72, 740, "F1", 9, "Version of 1 November 2026. This policy applies to all orders delivered in India."),
        (72, 708, "F2", 12, "1. Who can return"),
        (72, 690, "F1", 10, "Any customer can return an item bought on TrailMart within the window for its category."),
        (72, 676, "F1", 10, "Start the return from My orders. We inspect every returned item before the refund."),
        (72, 644, "F2", 12, "2. Return windows by category"),
        (72, 622, "F2", 10, "Category"), (250, 622, "F2", 10, "Window"), (380, 622, "F2", 10, "Condition"),
        (72, 604, "F1", 10, "Tents"), (250, 604, "F1", 10, "30 days"), (380, 604, "F1", 10, "unused"),
        (72, 588, "F1", 10, "Footwear"), (250, 588, "F1", 10, "30 days"), (380, 588, "F1", 10, "unworn"),
        (72, 572, "F1", 10, "Clothing"), (250, 572, "F1", 10, "30 days"), (380, 572, "F1", 10, "with tags"),
        (72, 556, "F1", 10, "Gas canisters and fuel"), (250, 556, "F1", 10, "not returnable"), (380, 556, "F1", 10, "-"),
        (72, 540, "F1", 10, "Sale items"), (250, 540, "F1", 10, "exchange only"), (380, 540, "F1", 10, "unused"),
        (72, 508, "F2", 12, "3. Items we cannot accept"),
        (72, 490, "F1", 10, "Gas canisters and fuel cannot be returned for safety reasons, even if unopened."),
        (72, 476, "F1", 10, "Footwear that has been worn outdoors cannot be returned, unless it has a manufacturing defect."),
        (280, 60, "F1", 8, "TrailMart Returns Policy - page 1"),
    ],
    [
        (72, 760, "F2", 12, "4. Exchanges"),
        (72, 742, "F1", 10, "Sale items can be exchanged for another size or colour of the same product, but not refunded."),
        (72, 728, "F1", 10, "Exchanges follow the same window as returns for the category."),
        (72, 696, "F2", 12, "5. Refund timing"),
        (72, 678, "F1", 10, "We refund to the original payment method after inspection."),
        (72, 664, "F1", 10, "Refunds reach your account within 5 to 7 working days after the inspection."),
        (280, 60, "F1", 8, "TrailMart Returns Policy - page 2"),
    ],
]


def _pdf_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def write_pdf(path: Path, pages) -> None:
    objects = []  # object bodies, numbered from 1

    def add(body: bytes) -> int:
        objects.append(body)
        return len(objects)

    font1 = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    font2 = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
    pages_id = len(objects) + 1 + 2 * len(pages)  # reserved: after every page and its content stream
    page_ids = []
    for lines in pages:
        ops = []
        for x, y, font, size, text in lines:
            ops.append(f"BT /{font} {size} Tf {x} {y} Td ({_pdf_escape(text)}) Tj ET")
        stream = "\n".join(ops).encode("cp1252")
        content = add(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
        page_ids.append(add(
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 595 842] /Contents {content} 0 R "
            f"/Resources << /Font << /F1 {font1} 0 R /F2 {font2} 0 R >> >> >>".encode()
        ))
    kids = " ".join(f"{p} 0 R" for p in page_ids)
    assert add(f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode()) == pages_id
    catalog = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode())
    info = add(b"<< /Title (TrailMart Returns Policy) /Producer (make_helpcenter.py) >>")

    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
    out += f"trailer\n<< /Size {len(objects) + 1} /Root {catalog} 0 R /Info {info} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    path.write_bytes(bytes(out))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in PAGES.items():
        (OUT / f"{name}.md").write_text(text, encoding="utf-8")
    write_pdf(OUT / "returns-policy.pdf", PDF_PAGES)
    files = sorted(p.name for p in OUT.iterdir())
    print(f"wrote {len(files)} files to {OUT}/: {', '.join(files)}")


if __name__ == "__main__":
    main()
```

3. Run it:

```bash
uv run python scripts/make_helpcenter.py
ls data/helpcenter
```

Expected: `wrote 10 files to data/helpcenter/: account.md, care-boots.md, care-tents.md, delivery.md, faq.md, payments.md, returns-policy.pdf, returns.md, sizing.md, warranty.md`. Open `returns-policy.pdf` from the Explorer to see a two-page policy with a table of return windows by category.

## 2. Parse the PDF with a layout-aware approach

1. First see what plain text extraction does to the table:

```bash
uv run python -c "from pypdf import PdfReader; print(PdfReader('data/helpcenter/returns-policy.pdf').pages[0].extract_text())"
```

The table comes out as lines like `Gas canisters and fuel not returnable -` and `Sale items exchange only unused`: the columns are gone, so nothing says which words are the category and which are the window.

2. Now the layout mode, which keeps the horizontal positions:

```bash
uv run python -c "from pypdf import PdfReader; print(PdfReader('data/helpcenter/returns-policy.pdf').pages[0].extract_text(extraction_mode='layout'))"
```

The columns are separated by runs of spaces (`Footwear` ... `30 days` ... `unworn`). That is enough to rebuild the table.

3. Create the folder `copilot/rag` with `copilot/rag/__init__.py`:

```python
"""Retrieval over the TrailMart help centre: parse, chunk, index, search, answer."""
```

4. Create `copilot/rag/parse.py`. Markdown pages are split on their `##` headings. In the PDF, numbered lines such as `2. Return windows by category` are headings, lines with three or more space-separated columns are table rows (turned into a Markdown table), repeated titles and page footers are dropped, and every section keeps its page number:

```python
"""Turn help-centre files into sections: dicts with doc, title, section, page and text.

Markdown pages are split on their ## headings. The PDF is read with pypdf's layout mode, which keeps the
columns of a table apart, so table rows can be turned back into a Markdown table."""

import re
from pathlib import Path

from pypdf import PdfReader

PDF_HEADING = re.compile(r"^\d+\.\s+\S")  # "2. Return windows by category"
CELL_GAP = re.compile(r"\s{2,}")          # two or more spaces separate table cells in layout mode


def parse_markdown(path: Path) -> list[dict]:
    doc = path.stem
    title, section, lines, out = doc, "", [], []

    def flush():
        text = "\n".join(lines).strip()
        if text:
            out.append({"doc": doc, "title": title, "section": section, "page": None, "text": text})

    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            flush()
            section, lines = line[3:].strip(), []
        else:
            lines.append(line)
    flush()
    return out


def _table_to_markdown(rows: list[list[str]]) -> str:
    header, body = rows[0], rows[1:]
    md = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    md += ["| " + " | ".join(r) + " |" for r in body]
    return "\n".join(md)


def parse_pdf(path: Path) -> list[dict]:
    doc = path.stem
    reader = PdfReader(path)
    title = (reader.metadata.title if reader.metadata and reader.metadata.title else doc)
    out, section, page_no, buf, table = [], "Introduction", 1, [], []

    def flush_table():
        if table:
            buf.append(_table_to_markdown(table))
            table.clear()

    def flush_section():
        flush_table()
        text = "\n".join(buf).strip()
        if text:
            out.append({"doc": doc, "title": title, "section": section, "page": page_no, "text": text})
        buf.clear()

    for page_no, page in enumerate(reader.pages, start=1):
        for raw in page.extract_text(extraction_mode="layout").splitlines():
            line = raw.strip()
            if not line or line == title or re.search(r"- page \d+$", line):  # skip blank lines, repeated title, footers
                continue
            cells = CELL_GAP.split(line)
            if len(cells) >= 3:          # a table row
                table.append(cells)
                continue
            flush_table()
            if PDF_HEADING.match(line):
                flush_section()
                section = re.sub(r"^\d+\.\s+", "", line)
            else:
                buf.append(line)
        flush_section()  # a section that continues on the next page becomes a new chunk with its own page number
    return out


def parse_folder(folder: str | Path = "data/helpcenter") -> list[dict]:
    sections = []
    for path in sorted(Path(folder).iterdir()):
        if path.suffix == ".md":
            sections += parse_markdown(path)
        elif path.suffix == ".pdf":
            sections += parse_pdf(path)
    return sections
```

## 3. Chunk by headings, with a size limit and overlap

Create `copilot/rag/chunk.py`. Each section becomes one or more chunks of at most about 700 characters. A long paragraph is split at sentence boundaries with about 120 characters of overlap; a table is never split. Every chunk starts with `Title > Section`, so it makes sense on its own, and gets an id like `returns#2` (the document's file name and a counter):

```python
"""Split sections into chunks: by heading first, then by size with a little overlap.
Each chunk starts with its document title and section, so it makes sense on its own. Tables stay whole."""

import re

MAX_CHARS = 700   # about 150 to 200 tokens of English text
OVERLAP = 120     # characters carried over when a long section is split


def _blocks(text: str) -> list[str]:
    """Paragraph-sized blocks. A Markdown table (lines starting with |) is one block."""
    blocks, current, in_table = [], [], False
    for line in text.splitlines():
        is_table = line.lstrip().startswith("|")
        if current and (not line.strip() or is_table != in_table):
            blocks.append("\n".join(current))
            current = []
        if line.strip():
            current.append(line)
        in_table = is_table
    if current:
        blocks.append("\n".join(current))
    return blocks


def _split_long(block: str) -> list[str]:
    """Split one long paragraph by sentences, carrying about OVERLAP characters into the next piece."""
    if len(block) <= MAX_CHARS or block.lstrip().startswith("|"):
        return [block]
    sentences = re.split(r"(?<=[.?!])\s+", block)
    pieces, current = [], ""
    for s in sentences:
        if current and len(current) + len(s) + 1 > MAX_CHARS:
            pieces.append(current)
            current = current[-OVERLAP:].split(" ", 1)[-1]  # overlap, starting at a word boundary
        current = f"{current} {s}".strip()
    if current:
        pieces.append(current)
    return pieces


def chunk_sections(sections: list[dict]) -> list[dict]:
    chunks, counters = [], {}
    for sec in sections:
        header = f"{sec['title']} > {sec['section']}" if sec["section"] else sec["title"]
        pieces, current = [], ""
        for block in _blocks(sec["text"]):
            for part in _split_long(block):
                if current and len(current) + len(part) + 1 > MAX_CHARS:
                    pieces.append(current)
                    current = ""
                current = f"{current}\n{part}".strip()
        if current:
            pieces.append(current)
        for body in pieces:
            n = counters[sec["doc"]] = counters.get(sec["doc"], 0) + 1
            chunks.append({
                "id": f"{sec['doc']}#{n}",
                "doc": sec["doc"],
                "title": sec["title"],
                "section": sec["section"],
                "page": sec["page"],
                "text": f"{header}\n{body}",
            })
    return chunks
```

The help pages are short, so most sections fit in one chunk. The size limit and overlap matter for longer documents, and the tests below prove they work.

## 4. Embed the chunks into a SQLite index

1. Pull the embedding model:

```bash
docker exec ollama ollama pull nomic-embed-text
```

2. Replace `copilot/llm.py` with this version. Everything is unchanged except two new functions at the end: `embed()`, which calls `{LLM_BASE_URL}/embeddings` (the OpenAI-compatible embeddings endpoint) in batches and logs the tokens, and a small helper `_post_path()`:

```python
"""One small client for any OpenAI-compatible chat completions API (Ollama locally, or a hosted provider).

chat() adds, around every call: a budget check, retries with backoff and jitter, a fallback model,
a small disk cache, simulated failures for testing (LLM_FAULT_RATE) and a usage record.
"""

import hashlib
import json
import logging
import random
import re
import time
from dataclasses import asdict, dataclass
from pathlib import Path

import httpx

from copilot import usage
from copilot.settings import settings

log = logging.getLogger("copilot.llm")

CACHE_DIR = Path("cache")
RETRYABLE = {408, 409, 429, 500, 502, 503, 504, 529}


@dataclass
class ChatResult:
    text: str
    model: str
    input_tokens: int
    output_tokens: int
    latency_ms: float
    tool_calls: list | None = None
    answered_by: str | None = None
    cached: bool = False


class LLMError(Exception):
    def __init__(self, message: str, status: int | None = None, retry_after: float | None = None):
        super().__init__(message)
        self.status = status
        self.retry_after = retry_after

    @property
    def retryable(self) -> bool:
        return self.status is None or self.status in RETRYABLE  # None = timeout or connection error


def _headers() -> dict:
    return {"Authorization": f"Bearer {settings.LLM_API_KEY}"}


def _check_budget() -> None:
    spent = usage.tokens_today()
    if spent >= settings.DAILY_TOKEN_BUDGET:
        raise usage.BudgetExceeded(
            f"Daily token budget spent: {spent} of {settings.DAILY_TOKEN_BUDGET} tokens used today. "
            "Raise DAILY_TOKEN_BUDGET or try again tomorrow."
        )


def _maybe_inject_fault() -> None:
    """For testing only: with LLM_FAULT_RATE=0.5, half of all calls fail with a simulated 429 before reaching the server."""
    if settings.LLM_FAULT_RATE > 0 and random.random() < settings.LLM_FAULT_RATE:
        raise LLMError("simulated 429 (LLM_FAULT_RATE)", status=429, retry_after=None)


def _post_once(body: dict) -> dict:
    _maybe_inject_fault()
    timeout = httpx.Timeout(settings.TIMEOUT_S, connect=5.0)
    try:
        r = httpx.post(f"{settings.LLM_BASE_URL}/chat/completions", json=body, headers=_headers(), timeout=timeout)
    except httpx.TimeoutException as e:
        raise LLMError(f"timeout calling {body['model']}: {e}") from e
    except httpx.HTTPError as e:
        raise LLMError(f"could not reach the model server at {settings.LLM_BASE_URL}: {e}") from e
    if r.status_code != 200:
        retry_after = r.headers.get("retry-after")
        raise LLMError(
            f"HTTP {r.status_code} from {body['model']}: {r.text[:300]}",
            status=r.status_code,
            retry_after=float(retry_after) if retry_after and retry_after.isdigit() else None,
        )
    return r.json()


def _post_with_retries(body: dict) -> dict:
    """Retry timeouts, 429 and 5xx with exponential backoff and jitter, honouring Retry-After,
    up to MAX_RETRIES retries and RETRY_DEADLINE_S seconds in total. Other errors are raised at once."""
    start = time.monotonic()
    attempt = 0
    while True:
        try:
            return _post_once(body)
        except LLMError as e:
            if not e.retryable or attempt >= settings.MAX_RETRIES:
                raise
            wait = e.retry_after if e.retry_after is not None else settings.RETRY_BASE_S * 2 ** attempt
            wait = min(wait, settings.RETRY_MAX_WAIT_S) + random.uniform(0, settings.RETRY_BASE_S)
            if time.monotonic() - start + wait > settings.RETRY_DEADLINE_S:
                raise LLMError(f"gave up after {attempt + 1} attempts (deadline): {e}", status=e.status) from e
            attempt += 1
            log.warning("model call failed (%s); retry %d in %.1f s", e, attempt, wait)
            usage.record(body["model"], 0, 0, 0, error=str(e)[:120], retry=attempt, wait_s=round(wait, 2))
            time.sleep(wait)


def _cache_key(body: dict, prompt_version: str) -> str:
    def norm(text):
        return re.sub(r"\s+", " ", str(text)).strip().lower()

    material = {
        "model": body["model"],
        "prompt_version": prompt_version,
        "messages": [{"role": m["role"], "content": norm(m.get("content", ""))} for m in body["messages"]],
        "max_tokens": body["max_tokens"],
        "temperature": body["temperature"],
        "response_format": body.get("response_format"),
    }
    return hashlib.sha256(json.dumps(material, sort_keys=True).encode()).hexdigest()


def _cache_get(key: str) -> ChatResult | None:
    path = CACHE_DIR / f"{key}.json"
    if settings.CACHE_TTL_S <= 0 or not path.exists():
        return None
    if time.time() - path.stat().st_mtime > settings.CACHE_TTL_S:
        path.unlink(missing_ok=True)  # expired
        return None
    return ChatResult(**json.loads(path.read_text(encoding="utf-8")))


def _cache_put(key: str, result: ChatResult) -> None:
    if settings.CACHE_TTL_S <= 0:
        return
    CACHE_DIR.mkdir(exist_ok=True)
    (CACHE_DIR / f"{key}.json").write_text(json.dumps(asdict(result)), encoding="utf-8")


def chat(messages, *, model=None, max_tokens=None, temperature=0.2, response_format=None, tools=None,
         user="local", prompt_version=None, cache=True) -> ChatResult:
    """Send one chat request and return the text, token counts and latency.

    Tries `model` (default LLM_MODEL) with retries; if it is missing or keeps failing, tries
    LLM_FALLBACK_MODEL once more with retries and sets answered_by to the model that answered."""
    model = model or settings.LLM_MODEL
    prompt_version = prompt_version or settings.PROMPT_VERSION
    body = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens or settings.MAX_TOKENS,
        "temperature": temperature,
    }
    if response_format:
        body["response_format"] = response_format
    if tools:
        body["tools"] = tools

    _check_budget()
    use_cache = cache and not tools
    key = _cache_key(body, prompt_version) if use_cache else None
    if key and (hit := _cache_get(key)):
        hit.cached, hit.latency_ms = True, 0.0
        usage.record(hit.model, 0, 0, 0, user=user, answered_by=hit.answered_by, cached=True, prompt_version=prompt_version)
        return hit

    start = time.perf_counter()
    candidates = [model]
    if settings.LLM_FALLBACK_MODEL and settings.LLM_FALLBACK_MODEL != model:
        candidates.append(settings.LLM_FALLBACK_MODEL)
    last_error = None
    for name in candidates:
        try:
            data = _post_with_retries({**body, "model": name})
            break
        except LLMError as e:
            last_error = e
            # fall back only on errors another model can fix: overloads, timeouts, a missing model
            if not (e.retryable or e.status == 404):
                raise
            log.warning("model %s failed: %s", name, e)
    else:
        raise LLMError(f"all models failed; last error: {last_error}", status=last_error.status)

    latency_ms = (time.perf_counter() - start) * 1000
    message = data["choices"][0]["message"]
    u = data.get("usage") or {}
    result = ChatResult(
        text=message.get("content") or "",
        model=data.get("model", name),
        input_tokens=u.get("prompt_tokens", 0),
        output_tokens=u.get("completion_tokens", 0),
        latency_ms=latency_ms,
        tool_calls=message.get("tool_calls"),
        answered_by=name,
    )
    usage.record(result.model, result.input_tokens, result.output_tokens, latency_ms, user=user,
                 answered_by=name, fallback=name != model, prompt_version=prompt_version)
    # Cache only answers from the model that was asked for. A fallback answer stored under the
    # primary model's key would keep being served after the primary model recovers.
    if key and name == model:
        _cache_put(key, result)
    return result


class StreamResponse:
    """Iterate over it to get text deltas as they arrive. After the loop, read .text, .ttft_ms,
    .latency_ms and the token counts. Usage is recorded when the stream ends."""

    def __init__(self, messages, *, model=None, max_tokens=None, temperature=0.2, user="local"):
        self.model = model or settings.LLM_MODEL
        self.user = user
        self.body = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens or settings.MAX_TOKENS,
            "temperature": temperature,
            "stream": True,
            "stream_options": {"include_usage": True},
        }
        self.text = ""
        self.ttft_ms = None
        self.latency_ms = None
        self.input_tokens = 0
        self.output_tokens = 0
        self.finish_reason = None
        self._gen = self._run()

    def __iter__(self):
        return self

    def __next__(self) -> str:
        return next(self._gen)

    def _run(self):
        _check_budget()
        start = time.perf_counter()
        parts = []
        timeout = httpx.Timeout(settings.TIMEOUT_S, connect=5.0)
        try:
            with httpx.stream("POST", f"{settings.LLM_BASE_URL}/chat/completions", json=self.body,
                              headers=_headers(), timeout=timeout) as r:
                if r.status_code != 200:
                    r.read()
                    raise LLMError(f"model call failed with HTTP {r.status_code}: {r.text[:300]}", status=r.status_code)
                for line in r.iter_lines():
                    if not line.startswith("data: ") or line == "data: [DONE]":
                        continue
                    chunk = json.loads(line[len("data: "):])
                    if chunk.get("usage"):
                        self.input_tokens = chunk["usage"].get("prompt_tokens", 0)
                        self.output_tokens = chunk["usage"].get("completion_tokens", 0)
                    for choice in chunk.get("choices", []):
                        delta = (choice.get("delta") or {}).get("content") or ""
                        if choice.get("finish_reason"):
                            self.finish_reason = choice["finish_reason"]
                        if delta:
                            if self.ttft_ms is None:
                                self.ttft_ms = (time.perf_counter() - start) * 1000
                            parts.append(delta)
                            yield delta
        except httpx.HTTPError as e:
            raise LLMError(f"stream failed: {e}") from e
        self.latency_ms = (time.perf_counter() - start) * 1000
        self.text = "".join(parts)
        usage.record(self.model, self.input_tokens, self.output_tokens, self.latency_ms, user=self.user,
                     streamed=True, ttft_ms=round(self.ttft_ms or 0))


def stream_chat(messages, **kw) -> StreamResponse:
    """Stream a chat answer:  s = stream_chat(msgs); for delta in s: print(delta, end="")"""
    return StreamResponse(messages, **kw)


def embed(texts: list[str], *, model: str | None = None, batch_size: int = 32) -> list[list[float]]:
    """Embed texts with {LLM_BASE_URL}/embeddings (OpenAI-compatible). Returns one vector per text."""
    model = model or settings.EMBED_MODEL
    vectors = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        start = time.perf_counter()
        data = _post_path("/embeddings", {"model": model, "input": batch})
        latency_ms = (time.perf_counter() - start) * 1000
        vectors += [item["embedding"] for item in sorted(data["data"], key=lambda d: d["index"])]
        usage.record(model, (data.get("usage") or {}).get("prompt_tokens", 0), 0, latency_ms, kind="embedding")
    return vectors


def _post_path(path: str, body: dict) -> dict:
    try:
        r = httpx.post(f"{settings.LLM_BASE_URL}{path}", json=body, headers=_headers(), timeout=settings.TIMEOUT_S)
    except httpx.HTTPError as e:
        raise LLMError(f"could not reach {settings.LLM_BASE_URL}{path}: {e}") from e
    if r.status_code != 200:
        raise LLMError(f"HTTP {r.status_code} from {path}: {r.text[:300]}", status=r.status_code)
    return r.json()
```

3. Create `copilot/rag/index.py`. It parses, chunks and embeds everything, then writes the table `chunks(id, doc, title, section, page, text, embedding, category, embed_model)` to `index.db`. The embedding is stored as a JSON list. `category` maps each document to the same categories `TicketTriage` uses, for filters in the next lab, and `embed_model` records which model made the vectors:

```python
"""Build the search index:  uv run python -m copilot.rag.index            (re)build index.db
                          uv run python -m copilot.rag.index --show returns-policy   print one document's chunks

Parses data/helpcenter/, chunks it, embeds every chunk with EMBED_MODEL and stores everything in SQLite."""

import argparse
import json
import sqlite3
from collections import Counter
from pathlib import Path

from copilot.llm import embed
from copilot.rag.chunk import chunk_sections
from copilot.rag.parse import parse_folder
from copilot.settings import settings

DB_PATH = Path("index.db")
SOURCE = Path("data/helpcenter")
DOC_PREFIX = "search_document: "  # nomic-embed-text expects these task prefixes
QUERY_PREFIX = "search_query: "

# Each document belongs to one category (the same names TicketTriage uses), for metadata filters.
CATEGORIES = {
    "returns": "returns", "returns-policy": "returns", "delivery": "delivery",
    "warranty": "product", "sizing": "product", "care-tents": "product", "care-boots": "product",
    "payments": "account", "account": "account", "faq": "other",
}

SCHEMA = """
CREATE TABLE chunks (
    id TEXT PRIMARY KEY,
    doc TEXT NOT NULL,
    title TEXT,
    section TEXT,
    page INTEGER,
    text TEXT NOT NULL,
    embedding TEXT NOT NULL,     -- JSON list of floats
    category TEXT,
    embed_model TEXT
)
"""


def connect(db_path: Path | None = None) -> sqlite3.Connection:
    con = sqlite3.connect(db_path or DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def build_index(source: Path = SOURCE, db_path: Path | None = None) -> list[dict]:
    chunks = chunk_sections(parse_folder(source))
    vectors = embed([DOC_PREFIX + c["text"] for c in chunks])
    db_path = db_path or DB_PATH
    db_path.unlink(missing_ok=True)  # a full rebuild; keeping the index fresh incrementally comes later
    con = connect(db_path)
    con.execute(SCHEMA)
    con.executemany(
        "INSERT INTO chunks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [(c["id"], c["doc"], c["title"], c["section"], c["page"], c["text"], json.dumps(v),
          CATEGORIES.get(c["doc"], "other"), settings.EMBED_MODEL) for c, v in zip(chunks, vectors)],
    )
    con.commit()
    con.close()
    return chunks


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", metavar="DOC", help="print the chunks of one document instead of rebuilding")
    args = ap.parse_args()
    if args.show:
        con = connect()
        for row in con.execute("SELECT id, section, page, text FROM chunks WHERE doc = ? ORDER BY rowid", (args.show,)):
            print(f"--- {row['id']}  section={row['section']!r}  page={row['page']}\n{row['text']}\n")
        return 0
    chunks = build_index()
    print(f"indexed {len(chunks)} chunks into {DB_PATH} with {settings.EMBED_MODEL}")
    for doc, n in sorted(Counter(c["doc"] for c in chunks).items()):
        print(f"  {doc}: {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

`nomic-embed-text` works best with a task prefix: `search_document: ` for the chunks and `search_query: ` for questions. Other embedding models have their own conventions; check the model's documentation.

4. Build the index:

```bash
uv run python -m copilot.rag.index
```

Expected: `indexed 39 chunks into index.db with nomic-embed-text`, then a count per document, for example `faq: 7`, `returns-policy: 6` and `returns: 4`. `index.db` is ignored by Git (`*.db`), because it can be rebuilt at any time.

## 5. Check the chunks by eye

1. Print the chunks of the PDF:

```bash
uv run python -m copilot.rag.index --show returns-policy
```

Check four things: every chunk starts with `TrailMart Returns Policy > <section>`; `returns-policy#3` holds the whole table as Markdown (`| Footwear | 30 days | unworn |`); the footer `TrailMart Returns Policy - page 1` is gone; and `Exchanges` and `Refund timing` show `page=2`.

2. Print one Markdown page too, for example `--show delivery`, and read each chunk as if it were the only thing the model saw.

## 6. A first similarity search

1. Create `copilot/rag/search.py`. For now it has vector search only: it embeds the question, computes cosine similarity with every chunk and returns the best chunks as dictionaries with `id`, `doc`, `title`, `section`, `page`, `text` and `score`:

```python
"""Search the index. Every function returns a list of chunk dicts:
{id, doc, title, section, page, text, score}, best first."""

import json

import numpy as np

from copilot.llm import embed
from copilot.rag.index import QUERY_PREFIX, connect

FIELDS = ("id", "doc", "title", "section", "page", "text")


def _load(category: str | None = None):
    con = connect()
    sql = "SELECT id, doc, title, section, page, text, embedding FROM chunks"
    rows = con.execute(sql + (" WHERE category = ?" if category else ""), (category,) if category else ()).fetchall()
    con.close()
    return rows


def _as_dict(row, score: float) -> dict:
    return {**{f: row[f] for f in FIELDS}, "score": float(score)}


def vector_search(q: str, k: int = 8, category: str | None = None) -> list[dict]:
    """Cosine similarity between the question's embedding and every chunk's embedding."""
    rows = _load(category)
    if not rows:
        return []
    matrix = np.array([json.loads(r["embedding"]) for r in rows], dtype=float)
    query = np.array(embed([QUERY_PREFIX + q])[0], dtype=float)
    scores = matrix @ query / (np.linalg.norm(matrix, axis=1) * np.linalg.norm(query) + 1e-12)
    best = np.argsort(-scores)[:k]
    return [_as_dict(rows[i], scores[i]) for i in best]


def main() -> int:
    import sys
    q = " ".join(sys.argv[1:]) or "how do I send back a tent"
    for c in vector_search(q, k=5):
        print(f"{c['score']:.3f}  {c['id']:<18} {c['title']} > {c['section']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

2. Search:

```bash
uv run python -m copilot.rag.search "how do I send back a tent"
```

Expected: five lines with a score, the chunk id and its title and section. The returns-policy chunk (`returns-policy#3`, the table with the tents row) is at or near the top, although the question never says "return" or "policy": similarity search matches meaning. Notice how close the scores are, and that tent-care chunks follow it closely. The next lab adds keyword search and reranking to separate them.

## 7. Tests, then commit

1. Create `tests/test_rag_chunk.py`. The tests need no model: they check chunk ids and headers, a table kept whole, a long paragraph split with overlap, Markdown sections, and the PDF table surviving as a table:

```python
import importlib.util
from pathlib import Path

from copilot.rag import chunk as chunk_mod
from copilot.rag.chunk import chunk_sections
from copilot.rag.parse import parse_markdown, parse_pdf

ROOT = Path(__file__).resolve().parent.parent


def load_maker():
    spec = importlib.util.spec_from_file_location("make_helpcenter", ROOT / "scripts" / "make_helpcenter.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def section(text, doc="returns", sec="Return window", page=None):
    return {"doc": doc, "title": "Returns", "section": sec, "page": page, "text": text}


def test_ids_count_per_document_and_carry_the_header():
    chunks = chunk_sections([section("First."), section("Second.", sec="Refunds"), section("Other.", doc="faq")])
    assert [c["id"] for c in chunks] == ["returns#1", "returns#2", "faq#1"]
    assert chunks[1]["text"].startswith("Returns > Refunds\n")


def test_a_table_stays_whole():
    table = "| Category | Window |\n|---|---|\n" + "\n".join(f"| Item {i} | 30 days |" for i in range(60))
    chunks = chunk_sections([section(table)])
    assert len(chunks) == 1
    assert chunks[0]["text"].count("| Item") == 60


def test_a_long_paragraph_is_split_with_overlap():
    sentences = " ".join(f"Sentence number {i} is about returning tents within thirty days." for i in range(40))
    chunks = chunk_sections([section(sentences)])
    assert len(chunks) > 1
    for c in chunks:
        assert len(c["text"]) <= chunk_mod.MAX_CHARS + 200
    first_end = chunks[0]["text"].split()[-3:]
    assert " ".join(first_end) in chunks[1]["text"]  # the overlap carries the end of one chunk into the next


def test_markdown_sections_follow_headings(tmp_path):
    p = tmp_path / "delivery.md"
    p.write_text("# Delivery\n\n## Times\nStandard takes 3 to 5 working days.\n\n## Charges\nFree over a limit.\n")
    secs = parse_markdown(p)
    assert [s["section"] for s in secs] == ["Times", "Charges"]
    assert secs[0]["doc"] == "delivery" and secs[0]["title"] == "Delivery"


def test_the_pdf_table_survives_as_a_table(tmp_path):
    maker = load_maker()
    pdf = tmp_path / "returns-policy.pdf"
    maker.write_pdf(pdf, maker.PDF_PAGES)
    secs = parse_pdf(pdf)
    table = next(s for s in secs if s["section"] == "Return windows by category")
    assert "| Footwear | 30 days | unworn |" in table["text"]
    assert table["page"] == 1
    assert any(s["page"] == 2 for s in secs)
```

2. Run all tests:

```bash
uv run pytest
```

Expected: `28 passed`.

3. Commit and push. The help-centre files are small and fictional, so commit them; `index.db` stays out:

```bash
git add .
git commit -m "Help centre pack, layout-aware parsing, chunking and a SQLite vector index"
git push
```

## Check your work

- Every help page and the PDF are in the index with titles and sections: `uv run python -m copilot.rag.index` lists all ten documents.
- `--show returns-policy` shows the returns table as a Markdown table, with page numbers on the PDF chunks.
- A similarity search for `how do I send back a tent` returns the returns-policy chunk.
- `uv run pytest` reports `28 passed`.

## Clean up

Stop the Codespace when you take a break (**Code > Codespaces > ... > Stop codespace**); it keeps your files, the index and the models. Keep everything for the next lab. You can delete `index.db` at any time and rebuild it with `uv run python -m copilot.rag.index`.
