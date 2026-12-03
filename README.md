# 🥗 FoodIntellect MVP

An AI-powered household food intelligence and allergen defense platform combining zero-shot multimodal packaging extraction, deterministic bidirectional allergy safety matching, grounded hybrid RAG nutritional analysis, and  multi-profile management.

---

### 📌 Current Project Status (Intermediary Review Ready)
- **Git Status:** Merged into `main` with unified branch history across Member 1, Member 2, and Member 3.
- **Validation Evidence:** Automated test suite validated in the canonical WSL environment; allergy verification suite passes with 100% precision.
- **Production Enhancements (Nov 2026):**
  - Zero-shot Multimodal Vision packaging extraction (`qwen/qwen3.8-27b`) with OCR fallback.
  - Family Multi-Profiles (1 account protects parents, children, and spouses with personalized allergen profiles).
  - PBKDF2-SHA256 password hashing, token-based sessions, and server-side route guards (303 Redirect to `/login`).
  - Deterministic Allergy Engine overhaul: bidirectional taxonomy (11 allergen classes), punctuation-stripping regex boundary matching, and parent category conflict alerts.
  - Interactive AI Food Nutritionist chatbot with dynamic profile context injection.
  - Dynamic historical safety re-evaluation and pulsing red visual danger cards.

---

## 🚀 Core Subsystems & Member Ownership

| Workstream | Team Member | Domain & Modules | Key Deliverables | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Member 1** | **ThanuSree** | Data & Ingestion Pipeline (`ingestion/`, `src/core/llm.py`) | Multimodal Vision LLM extraction (`qwen/qwen3.8-27b`), OpenCV image preprocessor, EasyOCR pipeline, OpenFoodFacts barcode client, nutrient alternative ranker | ✅ Operational |
| **Member 2** | **Nishitha** | AI Engine & RAG (`ai_engine/`, `app/api/routes_chat.py`) | Multi-provider failover chain (Groq `gpt-oss-120b`, `qwen3.8-27b`, Gemini `gemini-2.5-flash`), hybrid vector retrieval, RAG summarizer, personalized AI dietitian chatbot | ✅ Operational |
| **Member 3** | **Poojitha** | App Gateway, Security & UI (`app/`, `schemas/`) | FastAPI gateway, deterministic rule-based allergy engine, PBKDF2 auth & sessions, family multi-profile system, isolated history, minimalist culinary-health UI | ✅ Operational |

---

## 🌟 Key Architecture Innovations

### 1. Zero-Shot Multimodal Vision Ingestion (Member 1)
- Eliminates brittle OCR failures on reflective foil wrappers, curved cans, and small typography.
- Uses Groq's multimodal `qwen/qwen3.8-27b` to convert raw food packaging images directly into structured `ProductData` (product title, complete ingredient hierarchy, nutrition table, and declared allergens).
- Multi-tiered resilience: Vision LLM $\rightarrow$ OpenCV + EasyOCR $\rightarrow$ OpenFoodFacts API $\rightarrow$ Deterministic Mock.

### 2. Grounded RAG Synthesis & Personalized Dietitian Chatbot (Member 2)
- Fast, multi-model failover chain resilient against rate limits and model decommissionings.
- Specialized Food Nutritionist system prompt injecting active profile allergies and dietary goals.
- Decouples dietary improvement recommendations (whole-grain, lower sodium) from allergy alerts to avoid confusing users.

### 3. Hotstar / Netflix-Style Family Multi-Profile Architecture (Member 2)
- Single family login allows parents to manage independent sub-profiles for children and spouses.
- Quick 1-click active avatar switcher in the UI.
- Real-time active member protection banner on Home (*"Protecting C (Allergies: Cashews)"*).
- Individual member scan histories strictly isolated to prevent cross-profile data leakage.

### 4. Deterministic Bidirectional Allergy Safety Engine (Member 3)
- **Zero Hallucination Guarantee:** Food safety is evaluated via deterministic rules rather than black-box LLM text generation.
- **Bidirectional Synonym Taxonomy:** Maps 11 major allergen families (Tree Nuts, Peanuts, Milk/Dairy, Gluten/Wheat, Soy, Eggs, Fish, Shellfish, Sesame, Mustard, Sulfites) to multi-lingual and regional synonyms (`kaju`, `badam`, `maida`, `whey`, `lactose`, etc.).
- **Punctuation-Stripping Regex Matching:** Resolves tokenization issues with brackets and percentages (e.g. `NUTS (3.7%) [CASHEW AND ALMOND]`).
- **Parent Category Conflict Protection:** If a user is allergic to `Cashews`, the engine flags ingredients containing broad `nuts` or declared `tree nuts`.
- **Dynamic Historical Re-evaluation:** Past scans automatically reflect updated profile allergies upon inspection.

---

## 🛡️ Security, Privacy & Session Management

- **Cryptographic Hashing:** Passwords secured with PBKDF2 using SHA-256 and a 16-byte random salt (100,000 iterations).
- **Token-Based Cookie Sessions:** HTTP session tokens (`session_token`) stored securely with path scoping.
- **Server-Side Route Guards:** Direct access to `/`, `/profile`, or `/history` by unauthenticated visitors triggers an automatic **HTTP 303 Redirect to `/login`**.
- **Complete Storage Cleanup:** Logging out terminates the session on the backend, wipes all `food_intellect_*` keys from `localStorage` and `sessionStorage`, and redirects to `/login`.
- **API Endpoint Lockdown:** `/api/user/profiles` and `/api/user/history/{id}` reject unauthenticated calls, ensuring no family member names or scan records are exposed.

---

## 🎬 Intermediary Review Live Demo Walkthrough

Follow this sequence to showcase the complete working MVP to reviewers:

1. **Unauthenticated Route Guard:**
   - Navigate to `http://localhost:8000/`.
   - Show that the server instantly redirects unauthenticated users to `/login`.
2. **Family Account Authentication:**
   - Log in using family credentials (e.g. `email@example.in` / password).
   - Lands on Home with the active protection banner: *"Protecting ABCDE"*.
3. **Family Profile Switching (Hotstar Style):**
   - Click the header profile switcher or navigate to `/profile`.
   - Show the interactive avatar carousel displaying members (e.g. **A**, **B**, **C**, **D**, **E**).
   - Select profile **C** (Allergy: *Cashews*).
   - Return to Home: header immediately updates to *"Protecting C (Allergies: Cashews)"*.
4. **Critical Allergen Detection (Good Day Fruit & Nut Cookies):**
   - Upload `uploads/goodday.jpeg` or scan barcode.
   - Packaging ingredients include: `NUTS (3.7%) [CASHEW AND ALMOND]`.
   - Show the resulting report:
     - Prominent, pulsing red card: **🚨 DANGER • ALLERGEN CONFLICT | DO NOT CONSUME**.
     - Shows exact conflicting ingredient and allergen chip `⚠️ CASHEWS`.
     - Alternative Recommendation warns: *"⚠️ ALLERGEN WARNING: Do not consume..."*.
5. **Safe Product Verification:**
   - Switch active profile to a member with no nut allergy (e.g. *Peanut* or *Celery*).
   - Re-inspect or scan: report displays green **🛡️ Allergen Safety Check: SAFE (VERIFIED)** badge.
6. **AI Nutritionist Chatbot Interaction:**
   - In the Home chatbox, ask: *"Is hazelnut safe for my diet?"*.
   - The chatbot uses profile context to advise specifically for the active family member.
7. **Family History Isolation:**
   - Visit `/history`.
   - Click between member tabs (A, B, C, D, E) to show each person's isolated scan count and history cards.
   - Click any past scan to view the dynamically verified analysis report.
8. **Secure Logout:**
   - Click **Log Out**.
   - Show all session storage is wiped, and the app immediately routes back to `/login`.

---

## 🏗️ Repository Layout & Architecture

> 📖 See [`docs/SYSTEM_ARCHITECTURE_AND_FLOW.md`](docs/SYSTEM_ARCHITECTURE_AND_FLOW.md) for the full architecture breakdown, actual system state, and recent ADRs.

```mermaid
flowchart LR
    UI["Browser UI (Oat & Sage Theme)"] --> Auth["Auth Guard & Family Profiles (SQLite)"]
    UI --> Barcode["/api/ingest/barcode (6-14 digits -> OpenFoodFacts)"]
    UI --> Image["/api/ingest/image (Vision is_food_label Guard -> EasyOCR)"]
    UI --> Chat["/api/chat/ (Profile Context -> LLM Failover)"]
    Barcode --> Analyze["/api/analyze/"]
    Image --> Analyze
    Analyze --> Allergy["AllergyEngine (Deterministic 11-Class Taxonomy)"]
    Analyze --> RAG["RAGPipeline (VectorStore + LLM Failover)"]
    Allergy --> DB[(SQLite: food_intellect.db)]
    RAG --> DB
    DB --> Report["/result & /history"]
```

```text
FoodIntellect/
│
├── schemas/                       🔒 SHARED CONTRACTS (All Members)
│   ├── __init__.py
│   └── contracts.py               # Pydantic v2 ProductData, UserProfile, AllergyResult
│
├── ingestion/                     👤 MEMBER 1 (Data, Ingestion & Recommender)
│   ├── openfoodfacts/             # Open Food Facts API client
│   ├── ocr/                       # OpenCV image preprocessor & EasyOCR engine
│   ├── recommender.py             # Nutrient alternative product ranker
│   └── pipeline.py                # Ingestion coordinator with OCR cleaner protocol
│
├── knowledge_base/                👤 MEMBER 1 (Ingredient KB)
│   ├── ingredients_seed.json      # Food ingredient and additive dictionary
│   └── matcher.py                 # Rapidfuzz ingredient matching engine
│
├── ai_engine/                     👤 MEMBER 2 (AI, RAG & Evaluation)
│   ├── embeddings/                # Vector store hybrid search
│   ├── extraction/                # LLM OCR cleaner converting raw text to ProductData
│   ├── prompts/                   # RAG synthesis & product summary prompt templates
│   ├── rag_pipeline.py            # RAG evidence synthesis pipeline
│   ├── routes_analyze_helper.py   # Analysis helper routine for FastAPI
│   └── evaluator.py               # RAGAS metrics evaluator (faithfulness/relevance)
│
├── app/                           👤 MEMBER 3 (App Gateway, Safety Engine & UI)
│   ├── api/
│   │   ├── routes_auth.py         # PBKDF2 authentication & session endpoints
│   │   ├── routes_user.py         # Family multi-profiles & isolated history
│   │   ├── routes_ingest.py       # Vision LLM & OCR image/barcode upload
│   │   ├── routes_analyze.py      # Product analysis coordinator
│   │   └── routes_chat.py         # AI Nutritionist chatbot endpoint
│   ├── core/
│   │   └── allergy_engine.py      # Deterministic bidirectional allergy engine
│   ├── db/
│   │   ├── models.py              # User, UserSession, and AnalysisHistory models
│   │   └── session.py             # SQLite engine configuration (timeout & URI mode)
│   ├── static/                    # Glassmorphism CSS themes and client scripts
│   ├── templates/                 # Jinja2 templates (index, login, profile, history, result)
│   └── main.py                    # FastAPI entrypoint with route guards
│
├── src/                           ⚙️ CORE UTILITIES
│   └── core/
│       └── llm.py                 # Multi-provider LLM failover chain & vision client
│
├── legacy/                        📂 ARCHIVED / DEPRECATED SPECIFICATIONS
│   ├── Initial_Assumed_VersionMVP.md
│   ├── Phase0_implementation_plan.md
│   ├── ROADMAP_phase0.md
│   ├── comparision.md
│   └── manual_testing.py          # Early Phase 0 manual test script
│
├── docs/                          📚 TEAM DOCUMENTATION & WORKLOGS
│   ├── Nishitha_Daily_Progress.md # Member 2 progress log (AI & RAG)
│   ├── ThanuSree_Daily_Progress.md # Member 1 progress log (Ingestion & Vision)
│   ├── Poojitha_Daily_Progress.md # Member 3 progress log (App, Auth & Safety)
│   ├── ARCHITECTURE_DECISIONS.md # ADRs (ADR-001 through ADR-008)
│   └── ROADMAP.md                 # Sprint roadmaps and milestone schedule
│
├── tests/                         🔒 UNIT & INTEGRATION TEST SUITES
│   ├── test_ingestion.py          # Member 1 tests
│   ├── test_ai_engine.py          # Member 2 tests
│   └── test_api.py                # Member 3 tests
│
├── requirements.txt
├── docker-compose.yml
└── README.md
```

---

## 🗄️ Legacy Files & Archive Inventory

The following files represent early Phase 0 exploratory specifications or prototype scripts that have been superseded by the production implementation:

| File Path | Original Purpose | Superseding Production Component | Archive Status |
| :--- | :--- | :--- | :--- |
| `legacy/Phase0_implementation_plan.md` | Initial monolithic implementation plan | `docs/ROADMAP.md` & `schemas/contracts.py` | ✅ Archived in `legacy/` |
| `legacy/ROADMAP_phase0.md` | Initial high-level project draft | `ROADMAP.md` & `docs/MEMBER_*_ROADMAP.md` | ✅ Archived in `legacy/` |
| `legacy/Initial_Assumed_VersionMVP.md` | Early MVP feature notes | `README.md` | ✅ Archived in `legacy/` |
| `legacy/comparision.md` | Exploratory technology comparison | `docs/ARCHITECTURE_DECISIONS.md` | ✅ Archived in `legacy/` |
| `manual_testing.py` | Prototype command-line testing script | `tests/test_*.py` & automated API test suites | ⚠️ Deprecated (ready to archive) |
| `src/core/database/connection.py` | Standalone PostgreSQL connection helper | `app/db/session.py` (FastAPI SQLAlchemy session) | ⚠️ Deprecated (ready to archive) |

---

## ⚡ Quick Start & Setup (Windows + WSL2 & Ubuntu)

### Do I Need Docker Running?
**No — Docker is completely optional for running and demoing the MVP.**
- **Users, Family Profiles, Sessions, and Scan History** are stored in local **SQLite** (`food_intellect.db`), which starts automatically with zero setup.
- **Docker Desktop (`docker-compose.yml`)** is only used for the optional **PostgreSQL + pgvector** container (`localhost:5445`) in `VectorStore`.
- **Why you saw *"Docker not connected"*:** On Windows + WSL2, the Docker engine runs *inside* the Docker Desktop application. Even if you started a container earlier, closing Docker Desktop shuts down the Docker daemon—so any `docker` command or connection to port `5445` will fail until Docker Desktop is opened again.
- **Built-in Fallback:** When Docker/PostgreSQL is off, `VectorStore` automatically falls back to the built-in food-science knowledge base, so RAG analysis, Barcode scanning, OCR, and Ask AI all work normally without Docker.

---

### Option A: Windows (Recommended via WSL2 Ubuntu)

1. **Open Ubuntu (WSL2)** from the Start Menu and clone the repository:
   ```bash
   git clone <your-repo-url> FoodIntellect
   cd FoodIntellect
   ```
2. **Create and activate a Python virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
3. **Create a `.env` file** in the project root (at least one working LLM API key is required for live AI synthesis and Ask AI):
   ```env
   GROQ_API_KEY=gsk_...
   GEMINI_API_KEY=AIzaSy...
   OPENROUTER_API_KEY=sk-or-v1-...
   ```
4. **Verify which LLM provider is live (not out of credits):**
   ```bash
   export PYTHONPATH=.
   python3 scripts/check_llm_providers.py
   ```
5. **Run the automated test suite:**
   ```bash
   python3 -m pytest
   ```
6. **Start the FastAPI server:**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
   Open **`http://localhost:8000`** in your Windows browser (use `Ctrl+Shift+R` on first load).

---

### Option B: Native Ubuntu / Linux

```bash
git clone <your-repo-url> FoodIntellect
cd FoodIntellect
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
# Add your API keys to .env, then:
export PYTHONPATH=.
python3 scripts/check_llm_providers.py
python3 -m pytest
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Option C: Windows PowerShell (Without WSL)
```powershell
git clone <your-repo-url> FoodIntellect
cd FoodIntellect
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH = "."
python scripts\check_llm_providers.py
python -m pytest
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

---

### 🧪 Sample Test Dataset
Use [`data/sample_test_dataset.json`](data/sample_test_dataset.json) for quick demo & API verification:
- **Barcodes to test on Home:** `3017620422003` (Nutella — Milk & Tree Nuts), `7622210449283` (Oreo — Gluten & Soy), `5449000000996` (Coca-Cola — High Sugar), `0013000006408` (Heinz Ketchup).
- **Structured JSON payloads:** Ready-to-use `sample_products` for testing `/api/analyze/` (including `Good Day Cashew & Almond Cookies` for `DANGER` alerts and `Rolled Oats & Chia Breakfast Bowl` for `SAFE` scores).
- **Ask AI prompts:** Pre-written nutritionist questions in `sample_chat_prompts`.

---

## 📄 Academic Project Attribution
Academic Engineering Project developed by Team **FoodIntellect**:
- **ThanuSree** (Member 1 — Data, Ingestion & Recommender Lead)
- **Nishitha** (Member 2 — AI Engine, RAG & Evaluation Lead)
- **Poojitha** (Member 3 — App Gateway, Safety Engine & Auth Lead)
