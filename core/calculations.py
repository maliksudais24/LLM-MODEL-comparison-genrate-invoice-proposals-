from typing import List, Dict

def compute_totals(services: List[Dict], tax_rate: float = 0.0) -> Dict:
    line_items = []
    subtotal = 0.0
    for s in services:
        line_total = round(s["quantity"] * s["rate"], 2)
        subtotal += line_total
        line_items.append({**s, "line_total": line_total})
    tax = round(subtotal * tax_rate, 2)
    grand_total = round(subtotal + tax, 2)
    return {"line_items": line_items, "subtotal": round(subtotal, 2), "tax": tax, "grand_total": grand_total}
