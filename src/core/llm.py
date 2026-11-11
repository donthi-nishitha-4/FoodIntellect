import os
import time
import base64
from openai import OpenAI
from dotenv import load_dotenv

# Prevent SSL keylog permission errors on Windows/WSL
os.environ.pop("SSLKEYLOGFILE", None)

load_dotenv()

def query_llm_with_provider(messages, temperature=0.1, max_retries=2, timeout=15.0):
    """
    Query LLM with sequential fallback providers.
    Handles timeouts, retries, rate limits, and sequential failover across Groq, Gemini, and OpenRouter.
    """
    providers = [
        {
            "name": "groq",
            "base_url": "https://api.groq.com/openai/v1",
            "api_key": os.getenv("GROQ_API_KEY"),
            "models": ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"]
        },
        {
            "name": "google",
            "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
            "api_key": os.getenv("GEMINI_API_KEY"),
            "models": ["gemini-2.5-flash", "gemini-2.5-pro"]
        },
        {
            "name": "openrouter",
            "base_url": "https://openrouter.ai/api/v1",
            "api_key": os.getenv("OPENROUTER_API_KEY"),
            "models": [
                "meta-llama/llama-3.1-8b-instruct",
                "openai/gpt-4o-mini"
            ]
        }
    ]
    
    for p in providers:
        if not p.get("api_key"):
            continue
            
        client = OpenAI(
            base_url=p["base_url"],
            api_key=p["api_key"],
            timeout=timeout
        )
        
        for model in p["models"]:
            for attempt in range(max_retries):
                try:
                    response = client.chat.completions.create(
                        model=model,
                        messages=messages,
                        temperature=temperature
                    )
                    print(f"[INFO] Successfully used LLM provider: {p['name']} ({model})", flush=True)
                    return response.choices[0].message.content, f"{p['name']} ({model})"
                except Exception as e:
                    err_str = str(e)
                    print(f"[WARN] {p['name']} ({model}) attempt {attempt + 1} failed: {err_str[:120]}...", flush=True)
                    if "429" in err_str or "404" in err_str or "400" in err_str or "403" in err_str:
                        # Fail over immediately on invalid models, rate limits, or quota errors
                        break
                    time.sleep(0.5)
        
        print(f"[WARN] Provider {p['name']} exhausted. Failing over...", flush=True)
        
    return "[ERROR] All LLM providers unavailable", "none"

def query_llm(messages, temperature=0.1, max_retries=2, timeout=15.0):
    return query_llm_with_provider(messages, temperature, max_retries, timeout)

def query_vision_llm(image_bytes: bytes, prompt: str, timeout: float = 20.0) -> str:
    """
    Direct multimodal vision extraction using Groq's qwen/qwen3.8-27b model.
    Falls back gracefully if unavailable.
    """
    groq_key = os.getenv("GROQ_API_KEY")
    if not groq_key:
        return "[ERROR] Groq API key missing for vision"

    client = OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=groq_key,
        timeout=timeout
    )

    b64_image = base64.b64encode(image_bytes).decode("utf-8")
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{b64_image}"}
                }
            ]
        }
    ]

    try:
        response = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=messages,
            temperature=0.1
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"[WARN] Vision LLM failed: {e}", flush=True)
        return f"[ERROR] Vision extraction failed: {e}"

def failover_llm_call(prompt: str) -> str:
    """Helper wrapper taking a string prompt and returning string response via failover LLM."""
    messages = [{"role": "user", "content": prompt}]
    content, _ = query_llm(messages)
    return content

class LLMClient:
    """Thin wrapper exposing a ``.complete`` method for chat and synthesis."""

    def __init__(self, temperature: float = 0.2, max_retries: int = 2, timeout: float = 15.0):
        self.temperature = temperature
        self.max_retries = max_retries
        self.timeout = timeout

    def complete(self, prompt: str, system_prompt: str = None) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        response, _ = query_llm_with_provider(
            messages,
            temperature=self.temperature,
            max_retries=self.max_retries,
            timeout=self.timeout,
        )
        return response