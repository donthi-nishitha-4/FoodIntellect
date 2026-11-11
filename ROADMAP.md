# Food Intellect — Master MVP Roadmap Index

> **Project:** Food Intellect  
> **Team:** 3 Members (33% / 33% / 33% Equal Workload Split)  
> **Architecture Strategy:** Independent Parallel Development via Shared Contracts (`schemas/contracts.py`)  
> **Current Status:** Production-Ready Functional MVP validated in WSL environment; live multimodal vision packaging extraction, family multi-profile switching, authentication security, and deterministic allergy engine operational.

---

## 📌 Master Workstream & Individual Member Roadmaps

| Workstream | Team Member | Domain & Ownership | Detailed Roadmap Document | Current State |
| :--- | :--- | :--- | :--- | :--- |
| **Member 1** | Data, Ingestion & Recommender | Vision LLM, OCR pipeline, ingredient KB, recommender | 📖 [docs/MEMBER_1_ROADMAP.md](file:///wsl.localhost/Ubuntu/home/d_nishitha/AIPMS/FoodIntellect/docs/MEMBER_1_ROADMAP.md) | ✅ Vision LLM + OCR fallback operational |
| **Member 2** | AI Engine & RAG Lead | Active LLM failover, vector retrieval, RAG synthesis, AI chatbot | 📖 [docs/MEMBER_2_ROADMAP.md](file:///wsl.localhost/Ubuntu/home/d_nishitha/AIPMS/FoodIntellect/docs/MEMBER_2_ROADMAP.md) | ✅ Active multi-model failover + Chatbot operational |
| **Member 3** | App Gateway & Frontend | FastAPI app, allergy engine, auth security, multi-profiles, UI | 📖 [docs/MEMBER_3_ROADMAP.md](file:///wsl.localhost/Ubuntu/home/d_nishitha/AIPMS/FoodIntellect/docs/MEMBER_3_ROADMAP.md) | ✅ Full Auth, Family Profiles & Safety Engine operational |

---

## ✅ Project Milestone Status

- [x] **Core Foundation**: Shared contracts (`schemas/contracts.py`) and modular member architecture established.
- [x] **Ingestion Subsystem (M1)**:
  - [x] Open Food Facts API client for real-time barcode product data retrieval.
  - [x] Multi-tiered OCR pipeline with OpenCV image preprocessing.
  - [x] Zero-shot Multimodal Vision LLM extraction (`qwen/qwen3.8-27b`) for curved/complex food packaging labels.
- [x] **AI & RAG Subsystem (M2)**:
  - [x] Hybrid vector and keyword search retrieval for food science evidence.
  - [x] Multi-provider LLM failover chain (Groq `qwen/qwen3.8-27b`, `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, Google Gemini `gemini-2.5-flash`).
  - [x] Interactive AI Food Nutritionist chatbot (`/api/chat/`) with personalized profile allergy injection.
  - [x] Decoupled dietary alternative recommendations from allergen check flags.
- [x] **App Gateway, Security & UI Subsystem (M3)**:
  - [x] PBKDF2-SHA256 password hashing and secure token-based cookie authentication (`session_token`).
  - [x] Server-side route authentication guards: automatic HTTP 303 Redirect to `/login` for unauthenticated requests.
  - [x] Complete client storage cleanup on logout (`food_intellect_*` in `localStorage` + `sessionStorage`).
  - [x] Hotstar / Netflix-style Family Multi-Profile system with avatar carousel, member switcher pill, and isolated history tracking.
  - [x] Deterministic Allergy Engine overhaul: bidirectional taxonomy (11 allergen classes), regex word-boundary matching, and parent category conflict protection.
  - [x] Dynamic historical safety re-evaluation (`GET /api/user/analysis/{history_id}`).
  - [x] High-visibility safety UI: pulsating red `🚨 ALLERGEN DANGER DETECTED` card with `DO NOT CONSUME` badge.
- [ ] **Final Review & Defense (Post-MVP)**:
  - [ ] Performance benchmarking (CER/WER OCR evaluation, RAGAS scores).
  - [ ] Intermediary and final project presentation slides and live demo walkthrough.
  - [ ] Research paper draft on symbolic + neural food safety intelligence.

---

## 🗓️ High-Level Project Milestone Timeline

```text
 ┌─────────────────────────────────────────────────────────────────────────────┐
 │ WEEK 1: Shared Contracts, Mock Setup & Base Subsystem Components            │
 ├─────────────────────────────────────────────────────────────────────────────┤
 │ • M1: Open Food Facts API & Seed Ingredient KB                              │
 │ • M2: LLM OCR Cleaner & PostgreSQL Vector Store Connection                  │
 │ • M3: FastAPI Gateway & Deterministic Allergy Engine (A ∩ B ≠ ∅)            │
 └──────────────────────────────────────┬──────────────────────────────────────┘
                                        │
 ┌──────────────────────────────────────▼──────────────────────────────────────┐
 │ WEEK 2: Core Subsystem Pipeline Implementation                             │
 ├─────────────────────────────────────────────────────────────────────────────┤
 │ • M1: OpenCV Label Preprocessing, OCR Text Engine & Healthier Recommender  │
 │ • M2: Grounded RAG Synthesis Pipeline & Multi-Provider LLM Failover          │
 │ • M3: SQLAlchemy Database Models & Glassmorphism UI Templates               │
 └──────────────────────────────────────┬──────────────────────────────────────┘
                                        │
 ┌──────────────────────────────────────▼──────────────────────────────────────┐
 │ WEEK 3: End-to-End System Integration & UI Wiring                          │
 ├─────────────────────────────────────────────────────────────────────────────┤
 │ • M1, M2 & M3: Connect Ingestion + AI RAG Engine into FastAPI Gateway & UI  │
 │ • Verified real label uploads (Act II, Del Monte, Good Day)                 │
 └──────────────────────────────────────┬──────────────────────────────────────┘
                                        │
 ┌──────────────────────────────────────▼──────────────────────────────────────┐
 │ WEEK 4: Advanced Production Features & Security Overhaul (COMPLETED)        │
 ├─────────────────────────────────────────────────────────────────────────────┤
 │ • M1: Zero-shot Multimodal Vision LLM Ingestion (qwen/qwen3.8-27b)          │
 │ • M2: Production Groq/Gemini Model Upgrade & Personalized Chatbot Assistant │
 │ • M3: PBKDF2 Auth & Session Management, Server-Side Route Protection        │
 │ • M3: Hotstar/Netflix Family Profiles, History Isolation, Dynamic Safety    │
 │ • M3: Bidirectional Allergy Taxonomy, Regex Word-Boundary Detection Engine │
 └──────────────────────────────────────┬──────────────────────────────────────┘
                                        │
 ┌──────────────────────────────────────▼──────────────────────────────────────┐
 │ WEEK 5: Intermediary Review, Evaluation Metrics & Final Presentation        │
 ├─────────────────────────────────────────────────────────────────────────────┤
 │ • Live Intermediary Review Demo Walkthrough                                 │
 │ • Academic Evaluation Metrics (RAGAS faithfulness, OCR CER/WER benchmarks)  │
 │ • Research Paper Draft & Presentation Materials                             │
 └─────────────────────────────────────────────────────────────────────────────┘
```

