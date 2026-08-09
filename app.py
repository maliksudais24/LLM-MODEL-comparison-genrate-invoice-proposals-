"""
app.py
-------
Streamlit entry point for Hugging Face Spaces, restyled with custom CSS to
match the dark ink/brass "ledger" design used in the React version - custom
fonts, dark theme, styled inputs, and a live-updating preview panel.
"""

import os
import streamlit as st
from engine import generate_document, rebuild_rag_index

st.set_page_config(page_title="Invoice & Proposal Generator", page_icon="🧾", layout="wide")

# ---------------------------------------------------------------------
# Full custom theme - fonts, dark background, restyled inputs/buttons
# ---------------------------------------------------------------------
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">

<style>
:root {
    --ink: #0B0F14;
    --panel: #121922;
    --panel-raised: #171F2A;
    --hairline: #232C39;
    --text: #E7ECF2;
    --text-muted: #8A97A6;
    --text-faint: #5A6675;
    --brass: #C9A24B;
    --brass-glow: #E4C06E;
    --emerald: #4FAE8A;
}

.stApp {
    background-color: var(--ink);
    font-family: 'Inter', sans-serif;
}
[data-testid="stHeader"] { background-color: transparent; }
[data-testid="stAppViewContainer"] > .main { padding-top: 1rem; }

h1, h2, h3 { font-family: 'Fraunces', serif !important; color: var(--text) !important; }
p, span, label, div { color: var(--text); }

.hero-wrap {
    padding: 1.75rem 2rem; border-radius: 12px;
    background: var(--panel); border: 1px solid var(--hairline);
    margin-bottom: 1.5rem;
}
.hero-badge {
    color: var(--brass); font-size: 0.75rem; font-weight: 600;
    letter-spacing: 1.5px; text-transform: uppercase; font-family: 'Inter', sans-serif;
}
.hero-title {
    font-family: 'Fraunces', serif; color: var(--text);
    font-size: 1.9rem; font-weight: 600; margin: 0.4rem 0;
}
.hero-subtitle { color: var(--text-muted); font-size: 0.95rem; line-height: 1.5; }

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea {
    background-color: var(--panel-raised) !important;
    border: 1px solid var(--hairline) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stNumberInput"] input:focus {
    border-color: var(--brass) !important;
    box-shadow: 0 0 0 1px var(--brass) !important;
}

[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background-color: var(--panel-raised) !important;
    border-color: var(--hairline) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
}

[data-testid="stWidgetLabel"] label p {
    color: var(--text-faint) !important; font-size: 0.72rem !important;
    text-transform: uppercase; letter-spacing: 1px; font-weight: 600;
}

.stButton > button[kind="primary"] {
    background-color: var(--brass) !important; color: var(--ink) !important;
    border: none !important; border-radius: 8px !important;
    font-weight: 600 !important; padding: 0.6rem 1rem !important;
}
.stButton > button[kind="primary"]:hover { background-color: var(--brass-glow) !important; }

.stButton > button:not([kind="primary"]) {
    background-color: var(--panel-raised) !important; color: var(--text) !important;
    border: 1px solid var(--hairline) !important; border-radius: 8px !important;
}

[data-testid="stDownloadButton"] button {
    background-color: rgba(79,174,138,0.1) !important; color: var(--emerald) !important;
    border: 1px solid rgba(79,174,138,0.3) !important; border-radius: 8px !important;
}

[data-testid="stAlert"] { border-radius: 8px !important; }
hr { border-color: var(--hairline) !important; }

.ledger-card {
    background: var(--panel); border: 1px solid var(--hairline);
    border-radius: 12px; padding: 2rem;
}
.ledger-header {
    display: flex; justify-content: space-between; align-items: flex-start;
    padding-bottom: 1.2rem; border-bottom: 1px solid var(--hairline);
}
.ledger-company { font-family: 'Fraunces', serif; font-size: 1.5rem; color: var(--text); margin: 0; }
.ledger-contact { font-family: 'JetBrains Mono', monospace; font-size: 0.75rem; color: var(--text-muted); }
.ledger-stamp {
    border: 1px solid var(--brass); border-radius: 50%;
    width: 70px; height: 70px; display: flex; align-items: center; justify-content: center;
    flex-direction: column; font-family: 'JetBrains Mono', monospace;
}
.ledger-stamp span:first-child { color: var(--brass-glow); font-size: 0.65rem; font-weight: 600; }
.ledger-stamp span:last-child { color: var(--brass); font-size: 0.55rem; opacity: 0.7; }
.ledger-meta { display: flex; justify-content: space-between; padding: 1rem 0; font-size: 0.85rem; }
.ledger-label { color: var(--text-faint); font-size: 0.65rem; text-transform: uppercase; letter-spacing: 1px; }
.ledger-client { color: var(--text); font-weight: 500; margin: 0.2rem 0 0 0; }
.ledger-date { font-family: 'JetBrains Mono', monospace; color: var(--text); margin: 0.2rem 0 0 0; }
.ledger-notes { color: var(--text-muted); font-size: 0.8rem; margin-top: 1.5rem; padding-top: 1rem; border-top: 1px solid var(--hairline); }
.ledger-table { width: 100%; font-size: 0.85rem; border-collapse: collapse; }
.ledger-table th {
    color: var(--text-faint); font-size: 0.65rem; text-transform: uppercase;
    letter-spacing: 1px; text-align: left; padding-bottom: 0.5rem; border-bottom: 1px solid var(--hairline); font-weight: 500;
}
.ledger-table th.num, .ledger-table td.num { text-align: right; }
.ledger-table td {
    padding: 0.6rem 0; border-bottom: 1px solid var(--hairline);
    color: var(--text); font-family: 'JetBrains Mono', monospace; font-size: 0.85rem;
}
.ledger-totals { display: flex; justify-content: flex-end; margin-top: 1rem; }
.ledger-totals-box { width: 220px; font-size: 0.85rem; }
.ledger-totals-row { display: flex; justify-content: space-between; padding: 0.25rem 0; color: var(--text-muted); font-family: 'JetBrains Mono', monospace; }
.ledger-total-final {
    display: flex; justify-content: space-between; padding-top: 0.6rem;
    margin-top: 0.4rem; border-top: 1px solid rgba(201,162,75,0.3);
    color: var(--brass-glow); font-weight: 600; font-size: 1.05rem;
    font-family: 'JetBrains Mono', monospace;
}
</style>
""", unsafe_allow_html=True)

PROVIDER_OPTIONS = {
    "Auto (first available key)": "auto",
    "Groq (Llama 3.3 70B)": "groq",
    "Google Gemini": "gemini",
    "OpenRouter (DeepSeek)": "openrouter",
    "Anthropic (Claude)": "anthropic",
}


def _ensure_index_built():
    if "invoice_agent_index_built" not in st.session_state:
        with st.spinner("Building RAG index..."):
            rebuild_rag_index()
        st.session_state["invoice_agent_index_built"] = True


def render_ledger_preview(doc_type, client_name, our_company, our_contact, services, tax_rate, notes):
    """Renders a live-updating mock invoice, mirroring the React LivePreview component."""
    import datetime
    today = datetime.date.today().strftime("%B %d, %Y")

    line_items_html = ""
    subtotal = 0.0
    for s in services:
        qty = float(s.get("quantity") or 0)
        rate = float(s.get("rate") or 0)
        line_total = qty * rate
        subtotal += line_total
        name = s.get("name") or "Untitled service"
        line_items_html += (
            "<tr>"
            f"<td>{name}</td>"
            f'<td class="num">{qty:g}</td>'
            f'<td class="num">{rate:,.2f}</td>'
            f'<td class="num">{line_total:,.2f}</td>'
            "</tr>"
        )

    tax = subtotal * float(tax_rate or 0)
    grand_total = subtotal + tax

    tax_row_html = ""
    if tax_rate and float(tax_rate) > 0:
        tax_row_html = (
            '<div class="ledger-totals-row">'
            f"<span>Tax ({float(tax_rate) * 100:.1f}%)</span><span>{tax:,.2f}</span>"
            "</div>"
        )

    notes_html = ""
    if notes:
        notes_html = f'<p class="ledger-notes">{notes}</p>'

    bill_label = "Bill To" if doc_type == "invoice" else "Prepared For"
    client_display = client_name or "Client name"
    company_display = our_company or "Your Company"
    contact_display = our_contact or "you@company.com"

    html = (
        '<div class="ledger-card">'
          '<div class="ledger-header">'
            '<div>'
              f'<p class="ledger-company">{company_display}</p>'
              f'<p class="ledger-contact">{contact_display}</p>'
            '</div>'
            '<div class="ledger-stamp">'
              f'<span>{doc_type.upper()}</span>'
              '<span>PREVIEW</span>'
            '</div>'
          '</div>'
          '<div class="ledger-meta">'
            '<div>'
              f'<p class="ledger-label">{bill_label}</p>'
              f'<p class="ledger-client">{client_display}</p>'
            '</div>'
            '<div style="text-align: right;">'
              '<p class="ledger-label">Date</p>'
              f'<p class="ledger-date">{today}</p>'
            '</div>'
          '</div>'
          '<table class="ledger-table">'
            '<thead><tr>'
              '<th>Service</th><th class="num">Qty</th><th class="num">Rate</th><th class="num">Amount</th>'
            '</tr></thead>'
            f'<tbody>{line_items_html}</tbody>'
          '</table>'
          '<div class="ledger-totals">'
            '<div class="ledger-totals-box">'
              f'<div class="ledger-totals-row"><span>Subtotal</span><span>{subtotal:,.2f}</span></div>'
              f'{tax_row_html}'
              f'<div class="ledger-total-final"><span>Total</span><span>${grand_total:,.2f}</span></div>'
            '</div>'
          '</div>'
          f'{notes_html}'
        '</div>'
    )

    st.markdown(html, unsafe_allow_html=True)


def main():
    _ensure_index_built()

    st.markdown(
        """
        <div class="hero-wrap">
            <div class="hero-badge">Invoice / Proposal Generator Agent</div>
            <div class="hero-title">AI-Powered Invoice &amp; Proposal Generator</div>
            <div class="hero-subtitle">
                Built by Malik Sudais &middot; SafeX Solutions AI &amp; ML Internship<br/>
                Fill in the client and services on the left — the summary paragraph is written
                by an LLM grounded in your own service catalog and past work.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    left, right = st.columns([2, 3], gap="large")

    with left:
        doc_type = st.selectbox("Document type", ["invoice", "proposal"])
        client_name = st.text_input("Client name", placeholder="e.g. Careem")
        our_company = st.text_input("Your company name", value="Group 54 AI Solutions")

        provider_choice = st.selectbox("AI provider for the cover paragraph", list(PROVIDER_OPTIONS.keys()))
        provider_key = PROVIDER_OPTIONS[provider_choice]

        st.markdown("**Services**")
        if "invoice_agent_services" not in st.session_state:
            st.session_state.invoice_agent_services = [{"name": "", "quantity": 1.0, "rate": 0.0}]

        services = st.session_state.invoice_agent_services
        remove_index = None
        for i, service in enumerate(services):
            c1, c2, c3, c4 = st.columns([3, 1, 1, 0.4])
            service["name"] = c1.text_input("Service name", value=service["name"], key=f"svc_name_{i}",
                                             label_visibility="collapsed", placeholder="Service name")
            service["quantity"] = c2.number_input("Qty", value=float(service["quantity"]), key=f"svc_qty_{i}",
                                                   label_visibility="collapsed", min_value=0.0)
            service["rate"] = c3.number_input("Rate", value=float(service["rate"]), key=f"svc_rate_{i}",
                                               label_visibility="collapsed", min_value=0.0)
            if c4.button("✕", key=f"svc_remove_{i}"):
                remove_index = i

        if remove_index is not None and len(services) > 1:
            services.pop(remove_index)
            st.rerun()

        if st.button("+ Add service"):
            services.append({"name": "", "quantity": 1.0, "rate": 0.0})
            st.rerun()

        tax_rate = st.number_input("Tax rate (e.g. 0.05 for 5%)", min_value=0.0, max_value=1.0, value=0.0, step=0.01)
        notes = st.text_area("Notes / terms", placeholder="e.g. Payment due within 15 days", height=80)

        st.divider()

        if st.button("Generate document", type="primary"):
            valid_services = [s for s in services if s["name"].strip() and s["rate"] > 0]
            if not client_name.strip():
                st.error("Please enter a client name.")
            elif not valid_services:
                st.error("Please add at least one service with a name and a rate greater than 0.")
            else:
                with st.spinner(f"Generating with {provider_choice}..."):
                    safe_name = client_name.strip().replace(" ", "_")
                    output_dir = "outputs"
                    os.makedirs(output_dir, exist_ok=True)
                    output_path = os.path.join(output_dir, f"{safe_name}_{doc_type}.pdf")

                    result = generate_document(
                        doc_type=doc_type, client_name=client_name.strip(),
                        our_company=our_company, services=valid_services,
                        output_path=output_path, tax_rate=tax_rate, notes=notes,
                        provider=provider_key,
                    )

                st.success(f"Generated {result['doc_id']}")
                st.caption(f"Provider used: **{result['provider_label']}**")
                st.write("**Cover paragraph:**")
                st.info(result["cover_paragraph"])

                if result["sources_used"]:
                    with st.expander("RAG sources used"):
                        for src in result["sources_used"]:
                            st.write(f"- {src}")

                with open(result["path"], "rb") as f:
                    st.download_button("Download PDF", data=f.read(),
                                        file_name=os.path.basename(result["path"]), mime="application/pdf")

    with right:
        render_ledger_preview(
            doc_type=doc_type, client_name=client_name, our_company=our_company,
            our_contact="hello@group54.ai", services=services, tax_rate=tax_rate, notes=notes,
        )


if __name__ == "__main__":
    main()
