# FoodIntellect — Current Architecture, Decisions & System Flow

> **Project:** FoodIntellect (AI-Powered Food Intelligence & Family Allergen Defense)  
> **Last Updated:** 2026-12-12  
> **State:** Security-Hardened, Demo-Ready Final-Year MVP (Validated in WSL2 Ubuntu — 62 passed)

---

## 1. Current System Architecture & Contributions

FoodIntellect is organized as a modular 3-tier pipeline connected through shared Pydantic v2 contracts (`schemas/contracts.py`):

| Subsystem | Owner | Key Modules | Core Responsibilities |
| :--- | :--- | :--- | :--- |
| **1. Data & Ingestion** | **Member 1 (ThanuSree)** | `ingestion/`, `src/core/llm.py`, `app/api/routes_ingest.py` | OpenFoodFacts barcode lookup, Multimodal Vision LLM label extraction (`qwen/qwen3.8-27b`), OpenCV + EasyOCR fallback, ingredient normalization, and input validation guards. |
| **2. AI Engine & RAG** | **Member 2 (Nishitha)** | `ai_engine/`, `app/api/routes_chat.py`, `scripts/check_llm_providers.py` | Hybrid `VectorStore` retrieval (PostgreSQL `pgvector` with automatic in-memory fallback), deterministic health scoring, RAG summary synthesis via multi-provider LLM failover (`Groq → Gemini → OpenRouter`), and profile-aware Ask AI nutritionist chat. |
| **3. App Gateway, Safety & UI** | **Member 3 (Poojitha)** + Integration | `app/main.py`, `app/core/allergy_engine.py`, `app/api/routes_auth.py`, `app/api/routes_user.py`, `app/templates/`, `app/static/` | FastAPI server & route guards (HTTP 303 to `/login`), PBKDF2-SHA256 auth, family multi-profile switching, deterministic bidirectional `AllergyEngine` (11 allergen families), SQLite persistence (`food_intellect.db`), and minimalist culinary-health UI with `FoodIntellect_Backdrop.png`. |

---

## 2. Actual State of the System (2026-12-03)

- **Database & Persistence:** All user accounts, sessions, family profiles, and scan histories run on local **SQLite** (`food_intellect.db`). **Docker Desktop is optional**—when PostgreSQL (`localhost:5445`) is offline, `VectorStore` seamlessly falls back to its built-in food-science knowledge base.
- **LLM Failover:** `src/core/llm.py` actively routes through **Groq** (`openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `qwen/qwen3.8-27b`), **Google Gemini** (`gemini-2.5-flash`, `gemini-2.5-pro`), and **OpenRouter**. Use `python3 scripts/check_llm_providers.py` to verify which keys currently have live credits.
- **Strict Input Honesty (No Mock Fabrication):**
  - Uploading a non-food or unreadable image is rejected with `"No food label detected in this image. Please upload a proper food label image to analyze."`
  - Entering an invalid or unknown barcode is rejected with a clear inline error instead of generating `"Unknown Product (...)"` mock reports.
- **UI & Demo Polish:**
  - Minimalist culinary-health theme (`#f7f5f0` oat-milk + `#1b6b4f` botanical sage + `FoodIntellect_Backdrop.png`).
  - Consistent custom SVG logo across `/login`, `/`, `/profile`, `/history`, and `/result`.
  - Custom themed `Scanning for:` family profile dropdown, masked internal `@family.local` DB slugs, dynamic Live Status card on Home, and Health Score + 4-tile Technical Pipeline Summary on `/result`.

---

## 3. End-to-End Architecture & Decision Flow

```mermaid
flowchart TD
    U([User Browser]) --> AuthCheck{Authenticated<br/>session_token?}
    AuthCheck -- No --> Login[/login: Sign In or Register<br/>PBKDF2-SHA256/]
    Login --> Home[/Home Dashboard<br/>Custom SVG Brand + Family Switcher/]
    AuthCheck -- Yes --> Home

    Home --> Mode{User Action}

    %% Path 1: Barcode
    Mode -- "1. Barcode Scan" --> BCValid{Numeric 6-14<br/>digits?}
    BCValid -- No --> BCErr1[Inline Error:<br/>Invalid Barcode Format]
    BCValid -- Yes --> OFF[OpenFoodFacts API<br/>fetch_by_barcode]
    OFF -- Not Found --> BCErr2[Inline Error:<br/>No Product Found]
    OFF -- Found --> Analyze

    %% Path 2: Label Image
    Mode -- "2. Food Label Image" --> Vision[Groq Vision LLM<br/>is_food_label Guard]
    Vision -- "is_food_label: false" --> ImgErr[Inline Error:<br/>Upload a Proper Food Label]
    Vision -- "Valid Food Label" --> Analyze
    Vision -- "Vision Unavailable" --> OCR[OpenCV + EasyOCR<br/>+ LLMOCRCleaner]
    OCR -- "Ingredients / Nutrition Found" --> Analyze
    OCR -- "Empty / Unreadable" --> ImgErr

    %% Path 3: Ask AI
    Mode -- "3. Ask AI Chat" --> ChatAPI["/api/chat/<br/>Inject Active Profile Context"]
    ChatAPI --> LLMChain[LLM Failover:<br/>Groq -> Gemini -> OpenRouter]
    LLMChain --> ChatUI[Render Markdown Response]

    %% Analysis & Safety Pipeline
    Analyze["/api/analyze/<br/>ProductData + Active User Profile"] --> Allergy["AllergyEngine (Deterministic)<br/>11 Families + Synonyms + Regex"]
    Analyze --> RAG["RAGPipeline<br/>VectorStore (pgvector or In-Memory KB)"]
    RAG --> HealthScore[Deterministic Health Score 0-100]
    RAG --> LLMChain2[LLM Failover Synthesis<br/>or Deterministic Fallback]

    Allergy --> SaveDB[(SQLite: food_intellect.db<br/>AnalysisHistory)]
    HealthScore --> SaveDB
    LLMChain2 --> SaveDB

    SaveDB --> Result[/result Report:<br/>Score Gauge + 4-Tile Pipeline Strip<br/>DANGER / WARNING / SAFE Alert/]
    SaveDB --> History[/history:<br/>Isolated Member Scans + Re-evaluation/]
```

---

## 4. How to Run & Verify the Project

### Prerequisites
- Python **3.10+** (tested on Python 3.12 in WSL2 Ubuntu)
- At least one active LLM API key in `.env` (`GROQ_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY`)
- **Docker Desktop is NOT required** for the MVP (SQLite + in-memory VectorStore fallback handle all core features).

### Windows (WSL2 Ubuntu — Recommended)
```bash
git clone <your-repo-url> FoodIntellect
cd FoodIntellect
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Configure .env with your API key(s), then verify:
export PYTHONPATH=.
python3 scripts/check_llm_providers.py
python3 -m pytest

# Start the server:
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
Open **`http://localhost:8000`** in your browser (`Ctrl + Shift + R` on first load).

### Sample Test Inputs (`data/sample_test_dataset.json`)
- **Valid Barcodes:** `3017620422003` (Nutella — Milk & Tree Nuts), `7622210449283` (Oreo — Gluten & Soy), `5449000000996` (Coca-Cola).
- **Invalid/Non-Food Guard Tests:** Try barcode `123` or upload a non-food photo to verify the honest rejection alerts.
- **Ask AI Prompts:** `"Is hazelnut or cashew safe for my active profile?"`

---

## 5. Security Hardening & Discrepancy Resolution Log (2026-12-08)

*(Discrepancies identified by **ThanuSree**; resolved and security-hardened by **Nishitha**)*

- **Configuration & Recommender Fixes:** Wired `_DEFAULT_CATALOG` (`PRESEEDED_PRODUCTS`) into `/api/analyze/`, aligned `docker-compose.yml` (`app.main:app`, port `5445`), centralized `DATABASE_URL` in `app/db/session.py`, removed unused `_product_from_name()`, deduplicated `requirements.txt`, and added `pytest.ini` (`testpaths = tests`).
- **Endpoint Security Hardening:**
  - Enforced authentication (`401`) and household ownership (`403`) on `GET/POST/DELETE /api/user/profile*`, `GET /api/user/history/{user_id}`, and `GET /api/user/analysis/{history_id}`.
  - Set `httponly=True` on `session_token` cookies and removed silent password initialization for passwordless/`@family.local` accounts in `/api/auth/login`.
  - Added filename sanitization (`Path(...).name` + UUID), MIME/extension validation (`400`), and 10 MB upload cap (`413`) on `/api/ingest/image`.
  - Restricted DB profile/allergy context loading in `/api/chat/` and `/api/analyze/` to authenticated household members.
- **Validation:** `python3 -m pytest` passes **62 tests** (with 13 non-blocking `easyocr`/`torch` deprecation warnings).

