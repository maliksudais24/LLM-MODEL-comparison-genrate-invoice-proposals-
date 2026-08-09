
import os
import json
import requests
from typing import List, Dict, Optional
from dotenv import load_dotenv
from .schema import DocumentRequest

load_dotenv()

# Human-readable names, used by the UI to label results
PROVIDER_LABELS = {
    "groq": "Groq (Llama 3.3 70B)",
    "gemini": "Google Gemini",
    "openrouter": "OpenRouter (DeepSeek)",
    "anthropic": "Anthropic (Claude)",
    "fallback": "Offline fallback (no API key found)",
}


def _build_prompt(req: DocumentRequest, totals: Dict, retrieved_context: List[Dict]) -> str:
    context_block = ""
    if retrieved_context:
        context_block = "Relevant context from our past documents and service catalog:\n"
        for c in retrieved_context:
            context_block += f"- ({c['source']}) {c['text']}\n"
    else:
        context_block = "(No closely related past documents found - write from the input alone.)\n"

    return (
        f"Write a short, professional {req.doc_type} cover paragraph (3-4 sentences, "
        f"no headers, no greeting/signature) for a business document.\n\n"
        f"Our company: {req.our_company}\n"
        f"Client: {req.client_name}\n"
        f"Document type: {req.doc_type}\n"
        f"Services: {json.dumps(req.services)}\n"
        f"Total amount: {req.currency}{totals['grand_total']:,.2f}\n\n"
        f"{context_block}\n"
        f"Match the tone and style of the past documents above where relevant. "
        f"Do not invent facts that aren't given above."
    )


def _fallback_summary(req: DocumentRequest, totals: Dict) -> str:
    kind = "invoice" if req.doc_type == "invoice" else "proposal"
    service_names = ", ".join(s["name"] for s in req.services[:3])
    if kind == "invoice":
        return (
            f"This invoice covers services delivered to {req.client_name}, including "
            f"{service_names}. The total amount due is {req.currency}{totals['grand_total']:,.2f}, "
            f"payable per the terms noted below. Thank you for the opportunity to work together."
        )
    return (
        f"We are pleased to submit this proposal to {req.client_name}, outlining our recommended "
        f"scope covering {service_names}. Based on the outlined requirements, the estimated "
        f"investment for this engagement is {req.currency}{totals['grand_total']:,.2f}. We look "
        f"forward to partnering with {req.client_name} to deliver measurable results."
    )


# ---------------------------------------------------------------------
# Per-provider API calls
# ---------------------------------------------------------------------

def _call_groq(prompt: str, api_key: str) -> str:
    resp = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "model": "llama-3.3-70b-versatile",
            "max_tokens": 300,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"].strip()


def _call_gemini(prompt: str, api_key: str) -> str:
    """
    Google Gemini uses a different request shape than OpenAI-style APIs.
    Model name changes over time - check https://ai.google.dev/gemini-api/docs/models
    if this specific model becomes unavailable and swap the name below.
    """
    model = "gemini-2.5-flash"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    resp = requests.post(
        url,
        headers={"Content-Type": "application/json"},
        json={"contents": [{"parts": [{"text": prompt}]}]},
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["candidates"][0]["content"]["parts"][0]["text"].strip()


def _call_openrouter(prompt: str, api_key: str) -> str:
    """
    OpenRouter is OpenAI-compatible and can route to many free models.
    Check your OpenRouter dashboard for the exact free-tier model slug
    available to you - "deepseek/deepseek-chat" is a common one, but
    OpenRouter renames/rotates free models occasionally.
    """
    model = "deepseek/deepseek-chat"
    resp = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "max_tokens": 300,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"].strip()


def _call_anthropic(prompt: str, api_key: str) -> str:
    resp = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": "claude-sonnet-4-6",
            "max_tokens": 300,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    return "".join(b.get("text", "") for b in data.get("content", [])).strip()


# ---------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------

_PROVIDER_FUNCS = {
    "groq": (_call_groq, "GROQ_API_KEY"),
    "gemini": (_call_gemini, "GEMINI_API_KEY"),
    "openrouter": (_call_openrouter, "OPENROUTER_API_KEY"),
    "anthropic": (_call_anthropic, "ANTHROPIC_API_KEY"),
}


def generate_cover_paragraph(
    req: DocumentRequest,
    totals: Dict,
    retrieved_context: List[Dict],
    provider: Optional[str] = None,
) -> Dict:

    prompt = _build_prompt(req, totals, retrieved_context)

    # Explicit provider requested (used by the model-selector dropdown)
    if provider and provider != "auto":
        func, env_key = _PROVIDER_FUNCS.get(provider, (None, None))
        if func is None:
            raise ValueError(f"Unknown provider: {provider}")
        api_key = os.environ.get(env_key)
        if not api_key:
            return {
                "text": _fallback_summary(req, totals),
                "provider_used": "fallback",
                "provider_label": f"{PROVIDER_LABELS.get(provider, provider)} - NO KEY SET, used fallback",
            }
        try:
            text = func(prompt, api_key)
            return {"text": text, "provider_used": provider, "provider_label": PROVIDER_LABELS[provider]}
        except Exception as e:
            print(f"[llm_writer] {provider} call failed ({e}); using fallback.")
            return {
                "text": _fallback_summary(req, totals),
                "provider_used": "fallback",
                "provider_label": f"{PROVIDER_LABELS.get(provider, provider)} - ERROR, used fallback",
            }

    # Auto mode: try providers in priority order
    for name, (func, env_key) in _PROVIDER_FUNCS.items():
        api_key = os.environ.get(env_key)
        if not api_key:
            continue
        try:
            text = func(prompt, api_key)
            return {"text": text, "provider_used": name, "provider_label": PROVIDER_LABELS[name]}
        except Exception as e:
            print(f"[llm_writer] {name} call failed ({e}); trying next provider.")
            continue

    return {
        "text": _fallback_summary(req, totals),
        "provider_used": "fallback",
        "provider_label": PROVIDER_LABELS["fallback"],
    }
