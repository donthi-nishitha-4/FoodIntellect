# Nishitha — Daily Progress Log

> **Role:** Member 2 — AI Engine, RAG & Hybrid Retrieval Lead | Project Integration Head  
> **Workstream:** `ai_engine/`, RAG synthesis, multi-model failover, and full-stack cross-subsystem integration  
> **Git Branch:** `member-2-ai` / merged into `main`  
> **Project status:** Production-Ready Functional MVP integrated and validated across all domains  
> **Validation evidence:** Automated test suite and end-to-end integration workflows verified in WSL canonical environment  

---

## 📅 Date: 2026-12-08 (Verified 2026-12-12)

### 🔒 Repository Discrepancy Resolution & Endpoint Security Hardening
*(Limitations & discrepancies identified by **ThanuSree**; fixed and security-hardened by **Nishitha**)*

#### ⏱ Work Log
- **Resolution of Repository Limitations & Discrepancies (Identified by ThanuSree → Fixed by Nishitha)**:
  - **Catalog Recommender Integration (`app/api/routes_analyze.py`)**: Replaced `catalog=[]` with `_DEFAULT_CATALOG` built from `PRESEEDED_PRODUCTS` so `RecommenderEngine` surfaces real healthier product swaps in `/api/analyze/`.
  - **Container & Config Alignment**: Updated `docker-compose.yml` entrypoint from non-existent `src.api.main:app` to `app.main:app` and aligned `DB_PORT` default to `5445`; updated `app/db/session.py` to import `DATABASE_URL` from `app/core/config.py`.
  - **Dead Code & Dependency Cleanup**: Removed unused `_product_from_name()` from `app/api/routes_ingest.py`, deduplicated `requirements.txt` (`fastapi`, `uvicorn`, `python-dotenv`, `opencv-python-headless`), and aligned `ai_engine/rag_pipeline.py` docstring to `Groq → Gemini → OpenRouter`.
  - **Test Discovery Isolation**: Added `pytest.ini` (`testpaths = tests`) so standalone scripts under `scripts/` are not collected by `pytest`.
- **API Endpoint Security Audit & Hardening (Nishitha)**:
  - **User & Family Profile Protection (`app/api/routes_user.py`)**: Added `_require_auth()` and `_authorize_target_user()` across `GET /api/user/profile`, `POST /api/user/profile`, `DELETE /api/user/profile/{user_id}`, and `GET /api/user/analysis/{history_id}`; fixed cross-account IDOR bug in `GET /api/user/history/{user_id}` (`if not target or target.parent_id != current_user.id`).
  - **Auth & Session Hardening (`app/api/routes_auth.py`)**: Removed silent password-initialization backdoor on `POST /api/auth/login` for passwordless/sub-profile rows, blocked direct login for `@family.local` profiles, and set `httponly=True` on `session_token` cookies.
  - **Upload & Context Isolation (`app/api/routes_ingest.py`, `app/api/routes_chat.py`, `app/api/routes_analyze.py`)**: Sanitized uploaded image filenames (`Path(...).name` + UUID prefix), enforced image MIME/extension and 10 MB size checks (`400`/`413`), and restricted DB profile/allergy context loading to authenticated household members.
- **Automated Verification**:
  - Added `test_insecure_user_endpoints_require_authentication` and `test_barcode_and_image_validation_guards` in `tests/test_api.py`.
  - Ran `python3 -m pytest` in WSL2 Ubuntu: **62 passed, 13 warnings** (non-blocking third-party `easyocr`/`torch` deprecation warnings per ADR-004).

---

## 📅 Date: 2026-12-03

### 🎨 MVP Demo Polish, Strict Input Validation & Architecture Documentation
*(Handled by Nishitha — AI Engine, Integration & Demo Readiness)*

#### ⏱ Work Log
- **UI/UX Culinary-Health Redesign & Brand Consistency**:
  - Transitioned `app/static/css/theme.css` and all 5 templates (`index.html`, `login.html`, `profile.html`, `history.html`, `result.html`) from dark neon glassmorphism to a minimalist culinary-health palette (`#f7f5f0` oat-milk + `#1b6b4f` botanical sage green + `FoodIntellect_Backdrop.png`).
  - Unified the custom FoodIntellect SVG `.brand-mark` logo across all 5 pages and tightened `login.html` to fit without scrolling.
  - Replaced the native `<select>` profile switcher on Home with a custom FoodIntellect-themed dropdown menu (`#profileDropdown`), and masked internal `@family.local` DB email slugs in `app/api/routes_user.py` and `app/templates/profile.html`.
- **Dynamic Dashboard & Result Visualization**:
  - Added a 4-stage AI workflow strip (`OCR / Barcode → Ingredient KB → Allergy Engine → RAG & Swaps`) and live member scan status card (`Latest Scan`, `Member Scans`, `Allergy Guard`, `Open last report →`) on `index.html`.
  - Upgraded `result.html` with a **Product Overview Hero Card** (Health Score `XX/100`, score band, pipeline attribution, confidence %) and a **4-Tile Technical Summary Strip** (`Ingredients`, `Allergen Match`, `Additives & Fats`, `Alternatives`), removing duplicate Health Summary sections.
  - Added loading states and inline error feedback in `app/static/js/app.js`, plus authenticated user fallback in `app/api/routes_analyze.py`.
- **Strict Input Honesty (No Mock Fabrication)**:
  - Added `is_food_label` verification to the Vision LLM prompt and removed `_product_from_name` mock fallback in `app/api/routes_ingest.py` (`/api/ingest/image`) so non-food images are rejected with `"Please upload a proper food label image to analyze."`
  - Added numeric length validation (6–14 digits) and not-found rejection in `/api/ingest/barcode` so invalid/unknown barcodes return clear inline errors instead of `"Unknown Product (...)"` mock reports.
- **Test Fixes, Sample Dataset & Diagnostics**:
  - Fixed `TypeError` in `app/api/routes_analyze.py` (`request: Request = None`) for `tests/test_api.py` and added `NutritionFacts` to `test_rag_pipeline_synthesis` in `tests/test_ai_engine.py`.
  - Created `data/sample_test_dataset.json` and `scripts/check_llm_providers.py` to verify live LLM credits (`groq`, `gemini`, `openrouter`).
  - Documented full architecture, decisions, Mermaid flow diagram, and Windows/WSL2/Ubuntu run instructions in `docs/SYSTEM_ARCHITECTURE_AND_FLOW.md`, `docs/ARCHITECTURE_DECISIONS.md`, and `README.md`.

---

## 📅 Date: 2026-11-11

### 🚀 Full-Stack Cross-Subsystem Integration & System-Wide Production Sprint
*(Handled by Nishitha as Project Integration Head across Ingestion, AI, Gateway, and Safety Subsystems)*

#### 📋 Executive Integration Overview
As Project Integration Head, led and executed a comprehensive, full-stack sprint uniting Member 1 (Data & Ingestion), Member 2 (AI Engine & RAG), and Member 3 (App Gateway & Safety Engine) into a unified, production-ready MVP for intermediary reviews. Resolved critical cross-cutting issues spanning multimodal vision packaging extraction, PBKDF2 authentication, Hotstar-style family multi-profiles, deterministic allergy taxonomy expansion, and server-side route security.

#### ⏱ Work Log
- **(AI Subsystem - M2)**:
  - Conducted full diagnostic audit of LLM provider endpoints.
  - Replaced decommissioned models (`gemini-2.0-flash`, `llama-3.3-70b-versatile`, `mixtral-8x7b-32768`) with active Groq models (`qwen/qwen3.8-27b`, `openai/gpt-oss-120b`, `openai/gpt-oss-20b`) and Google Gemini `gemini-2.5-flash`.
  - Configured resilient multi-tiered failover chain in `src/core/llm.py`.
- **(Runtime & Environment)**:
  - Fixed Windows `SSLKEYLOGFILE` environment permission bug (`PermissionError: [Errno 13]`) by sanitizing environment variables prior to HTTP client initializations.
- **(Ingestion Subsystem Integration - M1)**:
  - Integrated zero-shot Multimodal Vision LLM capabilities via Groq `qwen/qwen3.8-27b` (`query_vision_llm`) directly into `/api/ingest/image`.
  - Replaced mock fallbacks with real packaging label extraction.
  - Validated packaging samples (`uploads/del monte.jpeg`, `uploads/goodday.jpeg`, and `ACT_II_popcorn.jpeg`), successfully parsing ingredients, nutrition facts, and declared allergen labels in under 3.2s with local OCR fallback.
- **(AI Chatbot & RAG Disambiguation - M2)**:
  - Upgraded `/api/chat/` with a specialized Food Scientist & Clinical Dietitian persona.
  - Injected user profile preferences, allergies, and health goals dynamically from the database (`User.allergies`, `User.dietary_preference`).
  - Decoupled dietary alternative recommendations from allergen checks in `ai_engine/rag_pipeline.py` and `app/api/routes_analyze.py`, ensuring user allergy flags do not overwrite nutritional recommendations.
- **(Safety Engine & UI Visualization - M3)**:
  - Diagnosed and fixed tokenization bug in `app/core/allergy_engine.py` where brackets in packaging text (e.g. `[CASHEW` in `NUTS (3.7%) [CASHEW AND ALMOND]`) caused string set intersection failures.
  - Built comprehensive bidirectional taxonomy covering 11 major allergen families with regional synonyms (`kaju`, `badam`, `maida`, `whey`, etc.).
  - Added regex word-boundary matching (`(?<![a-z0-9])cashew(?![a-z0-9])`) and parent category conflict alerts (e.g. flagging broad `nut` ingredients for `Cashew` allergy).
  - Built high-visibility pulsating red `🚨 ALLERGEN DANGER DETECTED` card with `DO NOT CONSUME` badge in `app/templates/result.html`.
  - Implemented dynamic re-evaluation in `GET /api/user/analysis/{history_id}` so past scans dynamically verify against current profile allergies.
- **(Auth Security & Family Profiles - M3)**:
  - Architected Hotstar/Netflix-style Family Multi-Profiles (`app/templates/profile.html`): interactive avatar carousel, active switcher pill on Home, and isolated scan histories per member (`app/templates/history.html`).
  - Implemented PBKDF2-SHA256 password hashing with cryptographic salt and token-based sessions in `app/api/routes_auth.py` and `app/templates/login.html`.
  - Built server-side route guards in `app/main.py`: unauthenticated visits to `/`, `/profile`, or `/history` return an automatic **HTTP 303 Redirect to `/login`**.
  - Configured complete client storage wiping on logout (`food_intellect_*` in `localStorage` + `sessionStorage`) resolving stale profile display.

#### 🧪 Verification Evidence
- **Allergy Engine Verification**: Tested Good Day Fruit & Nut Cookies scan against User Profile "C" (Cashews allergy) $\rightarrow$ returned `is_safe=False`, `warning_level="DANGER"`, matched `['Cashews']`.
- **Chatbot Verification**: Prompt *"Is hazelnut safe for my diet?"* accurately leveraged profile allergy context to provide tailored advice.
- **Security & Route Verification**: Direct unauthenticated navigation to `/` redirected to `/login`; logging out cleared all local storage and redirected immediately.

---

## 📅 Date: 2026-10-25

### ✅ Final AI integration and validation phase

#### 🛠️ Key technical accomplishments
1. **Repository-level validation**
   - Confirmed the merged project passes the full test suite in the correct environment.
   - Verified `pytest -q` completed successfully with `59 passed`.

2. **Dependency and runtime stability check**
   - Confirmed the earlier dependency issue was resolved and the project remained stable.
   - Ensured the current codebase is ready for final project presentation.

3. **Integration review**
   - Reviewed the final merged state across member branches.
   - Confirmed that the AI engine remains compatible with the whole system after integration.

4. **Demo readiness confirmation**
   - The system is ready to demonstrate: upload/scan → OCR → ingredient parsing → product analysis → safety result → recommendations.

#### ⚠️ Warning note
The warnings observed are deprecation warnings from `easyocr` and `torch` quantization internals, not test failures.

- They do not block the application
- They do not break the project workflow
- They should be tracked as future maintenance issues only

---

## 📅 Date: 2026-10-24

### 🚀 AI engine integration review

#### 🛠️ Key technical accomplishments
1. Reviewed the AI pipeline in the merged project setup.
2. Confirmed retrieval and synthesis modules remain functional after branch integration.
3. Verified that final project behavior aligns with the intended AI-first design.

#### 🧪 Verification
- Repo-level validation run confirmed the end-to-end project remains operational.

---

## 📅 Date: 2026-10-20

### 🚀 Dependency and execution stability work

#### 🛠️ Key technical accomplishments
1. Identified the root cause behind the broken environment setup.
2. Fixed invalid dependency configuration in the project setup.
3. Revalidated the codebase after dependency corrections.

#### 🧪 Verification
- The environment was able to run the project and pass the test suite after the fix.

---

## 📌 Final status

### Completed
- AI engine work is integrated and stable
- Final validation passed
- Repo is ready for demonstration and review

### Demo recommendation
Use the project to show the AI and retrieval-backed product understanding flow:
- ingredient extraction
- product summary
- safety check
- healthier recommendations

This is the strongest value proposition of the overall system.

---

## 🧭 Closing note

This log reflects the AI-engine and final integration responsibility for the project. The detailed ingestion work remains tracked in the ThanuSree log, and the app-layer work remains tracked in the Poojitha log.

