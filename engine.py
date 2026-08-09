import os
from typing import List, Dict, Optional

from core.schema import DocumentRequest
from core.calculations import compute_totals
from core.rag_store import RAGStore
from core.llm_writer import generate_cover_paragraph
from core.pdf_builder import build_pdf

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
STORE_PATH = os.path.join(BASE_DIR, "vector_store", "index.pkl")

_rag_store = RAGStore(data_dir=DATA_DIR, store_path=STORE_PATH)


def rebuild_rag_index():
    _rag_store.build_index()


def generate_document(
    doc_type: str,
    client_name: str,
    services: List[Dict],
    output_path: str,
    our_company: str = "Group 54 AI Solutions",
    our_contact: str = "hello@group54.ai",
    tax_rate: float = 0.0,
    notes: str = "",
    provider: Optional[str] = None,
) -> Dict:
    req = DocumentRequest(
        doc_type=doc_type, client_name=client_name, services=services,
        our_company=our_company, our_contact=our_contact,
        tax_rate=tax_rate, notes=notes,
    )

    totals = compute_totals(req.services, req.tax_rate)

    query = f"{req.doc_type} for {req.client_name}: " + ", ".join(s["name"] for s in req.services)
    retrieved_context = _rag_store.search(query, top_k=3)

    llm_result = generate_cover_paragraph(req, totals, retrieved_context, provider=provider)
    cover_paragraph = llm_result["text"]

    path = build_pdf(req, totals, cover_paragraph, output_path)

    return {
        "path": path,
        "doc_id": req.doc_id,
        "cover_paragraph": cover_paragraph,
        "grand_total": totals["grand_total"],
        "sources_used": [c["source"] for c in retrieved_context],
        "provider_used": llm_result["provider_used"],
        "provider_label": llm_result["provider_label"],
    }
