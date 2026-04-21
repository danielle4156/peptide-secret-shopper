# Peptide Secret Shopper — Phase 1: Discovery Engine

A due-diligence tool for evaluating U.S. card processors that claim to
support "research use only" (RUO) peptide merchants. Phase 1 is the
**Discovery Engine**: it gathers raw evidence about processors from three
independent channels so Phase 2 can classify and score them without
relying on processor sales rhetoric.

This repo is the **self-contained mock** of the engine. All external
integrations (Serper, Playwright, Apify) are stubbed with hardcoded
responses so the orchestration, schemas, and CLI can be validated locally
before any API credits are spent.

## Architecture

Three intelligence modules feed a single aggregator:

| Module | File | Real source (Phase 1b) | Confidence tier |
|---|---|---|---|
| Track A — Positive signal scraper | `mock_scrapers.run_positive_scrape` | Serper over Reddit/forums | 4 — Peer Reference |
| Track B — Blacklist scraper | `mock_scrapers.run_negative_scrape` | Serper over complaint sites | 4 — Peer Reference |
| Tactic 1 — Checkout reverse-engineer | `mock_scrapers.reverse_engineer_checkout` | Playwright DOM extraction | 1 — DOM Ground Truth |

Results are aggregated in `main.build_evidence_files()` into
`ProcessorEvidenceFile` Pydantic objects keyed by processor name and
written to `data/evidence_files.json`.

## Data schemas

Defined in `schemas.py`:

```python
class EvidenceItem(BaseModel):
    source_type: Literal["positive_scrape", "negative_scrape", "checkout_dom"]
    url_or_target: str
    extracted_text: str
    confidence_tier: int  # 1 = DOM Ground Truth, 4 = Peer Reference, 6 = Sales Claim

class ProcessorEvidenceFile(BaseModel):
    processor_name: str
    evidence_log: List[EvidenceItem]
```

Confidence tier guide:

- **1 — DOM Ground Truth.** We observed the gateway on a live checkout page.
- **4 — Peer Reference.** A merchant (not the processor) described their experience.
- **6 — Sales Claim.** The processor's own marketing copy. Lowest trust; reserved for later phases.

## Project layout

```
.
├── README.md
├── requirements.txt
├── schemas.py          # Pydantic models
├── mock_scrapers.py    # Mocked external data sources
├── main.py             # CLI + aggregator
└── data/
    └── evidence_files.json  # Generated output
```

## Setup

Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python main.py --run-all
```

Output:

```
Wrote 2 processor evidence files (6 evidence items) to data/evidence_files.json
  - Apex Payments: 3 items
  - Horizon Merchant Services: 3 items
```

Inspect the output:

```bash
cat data/evidence_files.json
```

The JSON is an array of `ProcessorEvidenceFile` objects ready to be handed
to Phase 2 for classification and scoring.

## Swapping in real integrations (Phase 1b)

Each mock function in `mock_scrapers.py` has the same signature it will
have in production. To go live, replace the function body — not the
return shape — with calls to:

- `run_positive_scrape` → Serper API queries (`site:reddit.com`, `site:*.forum`) for processor-endorsement patterns.
- `run_negative_scrape` → Serper API queries over ripoffreport.com, trustpilot.com, and subreddit complaint threads.
- `reverse_engineer_checkout` → Playwright visit that pulls iframe `src`, form `action`, and third-party script origins from the checkout DOM.

`main.py` and the schemas stay unchanged.
