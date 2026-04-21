"""Phase 1 Discovery Engine CLI.

Runs the three mock intelligence modules, aggregates the results into
ProcessorEvidenceFile objects keyed by processor_name, and writes them to
data/evidence_files.json for downstream Phase 2 classification.
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

from schemas import EvidenceItem, ProcessorEvidenceFile
from mock_scrapers import (
    run_positive_scrape,
    run_negative_scrape,
    reverse_engineer_checkout,
)


CONFIDENCE_TIER_POSITIVE = 4  # Peer Reference
CONFIDENCE_TIER_NEGATIVE = 4  # Peer Reference (complaint)
CONFIDENCE_TIER_DOM = 1       # DOM Ground Truth

CHECKOUT_TARGETS = [
    "https://peptidesciences.example/checkout",
    "https://peptidewarehouse.example/cart",
]

OUTPUT_DIR = Path(__file__).parent / "data"
OUTPUT_FILE = OUTPUT_DIR / "evidence_files.json"


def build_evidence_files() -> List[ProcessorEvidenceFile]:
    evidence_by_processor: Dict[str, List[EvidenceItem]] = defaultdict(list)

    for hit in run_positive_scrape():
        evidence_by_processor[hit["processor_name"]].append(
            EvidenceItem(
                source_type="positive_scrape",
                url_or_target=hit["url"],
                extracted_text=hit["snippet"],
                confidence_tier=CONFIDENCE_TIER_POSITIVE,
            )
        )

    for hit in run_negative_scrape():
        evidence_by_processor[hit["processor_name"]].append(
            EvidenceItem(
                source_type="negative_scrape",
                url_or_target=hit["url"],
                extracted_text=hit["snippet"],
                confidence_tier=CONFIDENCE_TIER_NEGATIVE,
            )
        )

    for target_url in CHECKOUT_TARGETS:
        result = reverse_engineer_checkout(target_url)
        processor = result["inferred_processor"]
        if processor == "Unknown":
            continue
        evidence_by_processor[processor].append(
            EvidenceItem(
                source_type="checkout_dom",
                url_or_target=target_url,
                extracted_text=(
                    f"Gateway: {result['gateway_domain']}. {result['evidence']}"
                ),
                confidence_tier=CONFIDENCE_TIER_DOM,
            )
        )

    return [
        ProcessorEvidenceFile(processor_name=name, evidence_log=items)
        for name, items in sorted(evidence_by_processor.items())
    ]


def write_output(files: List[ProcessorEvidenceFile]) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = [f.model_dump() for f in files]
    OUTPUT_FILE.write_text(json.dumps(payload, indent=2))
    return OUTPUT_FILE


def run_all() -> None:
    files = build_evidence_files()
    path = write_output(files)
    total_items = sum(len(f.evidence_log) for f in files)
    print(f"Wrote {len(files)} processor evidence files "
          f"({total_items} evidence items) to {path}")
    for f in files:
        print(f"  - {f.processor_name}: {len(f.evidence_log)} items")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Phase 1 Discovery Engine for the peptide-processor "
                    "secret shopper project."
    )
    parser.add_argument(
        "--run-all",
        action="store_true",
        help="Run all three mock modules and write data/evidence_files.json.",
    )
    args = parser.parse_args()

    if args.run_all or not any(vars(args).values()):
        run_all()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
