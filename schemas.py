from pydantic import BaseModel
from typing import List, Literal


class EvidenceItem(BaseModel):
    source_type: Literal["positive_scrape", "negative_scrape", "checkout_dom"]
    url_or_target: str
    extracted_text: str
    confidence_tier: int  # 1 = DOM Ground Truth, 4 = Peer Reference, 6 = Sales Claim


class ProcessorEvidenceFile(BaseModel):
    processor_name: str
    evidence_log: List[EvidenceItem]
