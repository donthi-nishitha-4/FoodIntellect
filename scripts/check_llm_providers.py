"""
Quick diagnostic script to verify which configured LLM providers are live
and returning real responses vs. out of credits / failing.

Usage (from repo root in WSL or Ubuntu):
    python3 scripts/check_llm_providers.py
"""
import os
from dotenv import load_dotenv
from openai import OpenAI

os.environ.pop("SSLKEYLOGFILE", None)
load_dotenv()

PROVIDERS = [
    {
        "name": "groq",
        "base_url": "https://api.groq.com/openai/v1",
        "env_key": "GROQ_API_KEY",
        "models": ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"],
    },
    {
        "name": "google",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "env_key": "GEMINI_API_KEY",
        "models": ["gemini-2.5-flash", "gemini-2.5-pro"],
    },
    {
        "name": "openrouter",
        "base_url": "https://openrouter.ai/api/v1",
        "env_key": "OPENROUTER_API_KEY",
        "models": ["meta-llama/llama-3.1-8b-instruct", "openai/gpt-4o-mini"],
    },
]


def main():
    print("=== FoodIntellect LLM Provider Health Check ===\n")
    live_count = 0

    for provider in PROVIDERS:
        api_key = os.getenv(provider["env_key"])
        if not api_key:
            print(f"[SKIP] {provider['name']}: {provider['env_key']} is not set in .env")
            continue

        client = OpenAI(base_url=provider["base_url"], api_key=api_key, timeout=12.0)
        provider_ok = False

        for model in provider["models"]:
            try:
                resp = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": "Reply with just: OK"}],
                    temperature=0.0,
                    max_tokens=10,
                )
                text = (resp.choices[0].message.content or "").strip()
                print(f"[LIVE] {provider['name']} ({model}) -> {text!r}")
                provider_ok = True
                live_count += 1
                break
            except Exception as exc:
                print(f"[FAIL] {provider['name']} ({model}) -> {str(exc)[:140]}")

        if not provider_ok:
            print(f"[DEAD] {provider['name']}: All models failed (likely quota/credits/key issue)\n")
        else:
            print()

    print(f"Summary: {live_count} provider(s) live.")
    if live_count == 0:
        print("Warning: App will use deterministic fallback until at least one API key has credits.")


if __name__ == "__main__":
    main()

