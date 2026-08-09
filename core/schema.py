import datetime
from dataclasses import dataclass
from typing import List, Dict, Optional

@dataclass
class DocumentRequest:
    doc_type: str
    client_name: str
    services: List[Dict]
    our_company: str = "Group 54 AI Solutions"
    our_contact: str = "hello@group54.ai"
    doc_id: Optional[str] = None
    date: Optional[str] = None
    currency: str = "$"
    tax_rate: float = 0.0
    notes: str = ""

    def __post_init__(self):
        if self.date is None:
            self.date = datetime.date.today().strftime("%B %d, %Y")
        if self.doc_id is None:
            prefix = "INV" if self.doc_type == "invoice" else "PRO"
            self.doc_id = (
                f"{prefix}-{datetime.date.today().strftime('%Y%m%d')}-"
                f"{abs(hash(self.client_name)) % 1000:03d}"
            )
