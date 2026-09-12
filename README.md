# LLM Model Comparison — Invoice & Proposal Generator Agent

An AI agent that generates professional invoices and proposals from a client name and a list of services — then compares how three different free LLM providers (Groq, Google Gemini, and OpenRouter) handle the same writing task, side by side.

Built as part of the SafeX Solutions AI & ML Internship 


---

## What This Project Does

Instead of manually writing an invoice or proposal every time a client needs one, this tool takes a few structured inputs — client name, services, quantities, rates, tax, and notes — and automatically:

1. Calculates exact totals (subtotal, tax, grand total) in plain Python — no AI involved in the math
2. Searches a small library of past documents and a service catalog using RAG (Retrieval-Augmented Generation), to find relevant context
3. Sends that context to an LLM, which writes a professional, grounded cover paragraph
4. Renders everything into a polished, downloadable PDF


---

## Features

- 📄 Generates formatted invoice or proposal PDFs automatically
- 🔍 RAG-based retrieval from a 30-entry service catalog (across 14 business domains) and sample past documents
- 🤖 Multi-provider LLM support — Groq (Llama 3.3 70B), Google Gemini, and OpenRouter (DeepSeek)
- 🧮 Deterministic math — totals are always calculated exactly, never left to the AI
- 🎨 Custom dark, branded UI built in Streamlit
- ☁️ Deployed live on Streamlit Community Cloud
- 🔄 Automatic fallback to a template response if a provider's API key is missing or a request fails, so the app never crashes

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend logic | Python |
| RAG / retrieval | scikit-learn (TF-IDF + cosine similarity) |
| LLM providers | Groq API, Google Gemini API, OpenRouter API |
| PDF generation | ReportLab |
| User interface | Streamlit |
| Deployment | Streamlit Community Cloud |

---

## Project Structure

```
LLM-MODEL-comparison-generate-invoice-proposals/
├── app.py                     # Streamlit entry point
├── engine.py                  # Orchestrates the full pipeline
├── requirements.txt
│
├── core/
│   ├── schema.py               # Defines the structured input shape
│   ├── calculations.py          # Totals / tax math (pure Python, no AI)
│   ├── rag_store.py               # Builds and searches the vector store
│   ├── llm_writer.py                # Calls the selected LLM provider
│   └── pdf_builder.py                 # Renders the final PDF
│
├── data/
│   ├── service_catalog.json          # 30 services across 14 business domains
│   └── past_documents/                 # Sample past proposals/invoices for RAG
│
└── vector_store/                        # Auto-generated RAG index (not committed)
```

---

## How It Works

```
User input (client, services, tax, notes)
        │
        ▼
schema.py           →  structures the request
        │
        ▼
calculations.py      →  computes exact totals
        │
        ▼
rag_store.py           →  retrieves relevant past documents + catalog entries
        │
        ▼
llm_writer.py             →  sends prompt + retrieved context to the selected LLM
        │
        ▼
pdf_builder.py               →  renders the final formatted PDF
```

---

## The Multi-Provider Comparison (Week 4)

The app lets you pick which LLM writes the cover paragraph:

| Provider | Model | Why it was chosen |
|---|---|---|
| Groq | Llama 3.3 70B | Free, no card required, very fast |
| Google Gemini | Gemini 2.5 Flash | Free tier from a major AI provider |
| OpenRouter | DeepSeek | Free access to a different model family |

Every provider receives the **exact same prompt** for a fair, controlled comparison — the only thing that changes is which model writes the response. This made it possible to evaluate each one on accuracy, tone, response speed, and ease of integration for a real business use case.

OpenAI and Anthropic were intentionally excluded from the live comparison since neither currently offers a reliable free tier suitable for this kind of testing.

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/maliksudais24/LLM-MODEL-comparison-genrate-invoice-proposals-.git
cd LLM-MODEL-comparison-genrate-invoice-proposals-
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Add your API keys

Create a `.env` file in the project root (this file is gitignored and never committed):

```
GROQ_API_KEY=your-groq-key-here
GEMINI_API_KEY=your-gemini-key-here
OPENROUTER_API_KEY=your-openrouter-key-here
```

- Get a free Groq key: https://console.groq.com/keys
- Get a free Gemini key: https://aistudio.google.com/apikey
- Get a free OpenRouter key: https://openrouter.ai/keys

### 4. Run the app

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

---

## Deployment

This project is deployed on **Streamlit Community Cloud**, which deploys directly from this GitHub repository. API keys are stored securely as encrypted Secrets in the Streamlit Cloud dashboard rather than being committed to the repo.

---

## Sample Use Case

**Input:**
- Client: Careem
- Service: AI Chatbot Development — Qty 1, Rate $4,500
- Service: Post-Launch Support Retainer — Qty 3, Rate $500

**Output:** A formatted PDF proposal with an AI-written cover paragraph grounded in the service catalog and a similar past Careem proposal, with an exact total of $6,000.00.

---

## Problems Encountered & Solutions

| Problem | Solution |
|---|---|
| Circular import between `core/__init__.py` and `engine.py` | Kept `core/__init__.py` completely empty — it only needs to mark the folder as a package |
| Empty `service_catalog.json` crashed the app on startup | Rewrote the file directly via terminal to guarantee valid JSON content |
| `.env` not being picked up | Confirmed `.env` must sit in the exact folder the app is run from; added `python-dotenv` with automatic upward folder search |
| Same response regardless of selected provider | Traced it to failed API calls silently falling back to the same template — fixed by correcting key formatting and verifying each key individually |

---

## Author

**Malik Sudais**


---

## License

This project was built for educational purposes as part of an internship program.
