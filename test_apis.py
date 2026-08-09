# save as test_apis.py, run with: python3 test_apis.py
import os
import requests
from dotenv import load_dotenv

load_dotenv()

prompt = "Say hello in exactly 5 words."

def test_groq():
    key = os.environ.get("GROQ_API_KEY")
    print(f"\n--- GROQ (key found: {bool(key)}) ---")
    if not key:
        return
    resp = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": "llama-3.3-70b-versatile", "max_tokens": 50,
              "messages": [{"role": "user", "content": prompt}]},
    )
    print("Status:", resp.status_code)
    print("Response:", resp.text[:500])

def test_gemini():
    key = os.environ.get("GEMINI_API_KEY")
    print(f"\n--- GEMINI (key found: {bool(key)}) ---")
    if not key:
        return
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={key}"
    resp = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]})
    print("Status:", resp.status_code)
    print("Response:", resp.text[:500])

def test_openrouter():
    key = os.environ.get("OPENROUTER_API_KEY")
    print(f"\n--- OPENROUTER (key found: {bool(key)}) ---")
    if not key:
        return
    resp = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": "deepseek/deepseek-chat", "max_tokens": 50,
              "messages": [{"role": "user", "content": prompt}]},
    )
    print("Status:", resp.status_code)
    print("Response:", resp.text[:500])

test_groq()
test_gemini()
test_openrouter()