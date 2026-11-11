# Poojitha — Daily Progress Log

> **Role:** Member 3 — App Gateway, Safety Engine & Frontend Integration  
> **Workstream:** FastAPI app layer, allergy safety logic, and user-facing product analysis flow  
> **Project status:** Integrated into the main project baseline and validated in the current repo state.

---

## 📅 Date: 2026-11-11

### 🤝 Collective Integration Sprint — Family Multi-Profiles, Auth Security & Safety Engine Overhaul
*(Executed as part of the collective cross-subsystem integration sprint coordinated by Integration Lead Nishitha)*

#### 📋 Workstream Context
During today's collective MVP integration sprint, Member 3's application gateway, security, and safety engine domain underwent a major production overhaul, delivering family multi-profile switching, PBKDF2 authentication, server-side route guards, and a bidirectional deterministic allergy safety engine.

#### Work Log
- **Built Authentication & Session Management** (`app/api/routes_auth.py`, `app/templates/login.html`):
  - Implemented secure PBKDF2-SHA256 password hashing with unique 16-byte cryptographic salts.
  - Created `UserSession` model and token-based cookie authentication (`session_token`).
  - Added endpoints `/api/auth/register`, `/api/auth/login`, `/api/auth/logout`, and `/api/auth/me`.
  - Built responsive, glassmorphism Sign In / Register UI.
-  **Architected Hotstar / Netflix-Style Family Multi-Profile System**:
  - Extended `User` model with `parent_id` foreign key for family sub-profiles.
  - Created interactive avatar carousel in `app/templates/profile.html` with 1-click active member switching, editing, and deletion.
  - Built isolated member history tracking in `app/templates/history.html` with member tabs and individual scan counters.
  - Added real-time header profile switcher pill on Home with dynamic *"Protecting [Name] (Allergies)"* banner.
- **Overhauled Deterministic Allergy Engine** (`app/core/allergy_engine.py`):
  - Fixed tokenization bug where punctuation attached to ingredient names (e.g. `[CASHEW` in `NUTS (3.7%) [CASHEW AND ALMOND]`) caused string set intersection failures.
  - Built comprehensive bidirectional taxonomy covering 11 major allergen groups and sub-member synonyms (cashew, kaju, almond, maida, whey, etc.).
  - Added regex boundary matching (`(?<![a-z0-9])term(?![a-z0-9])`) for robust multi-word and single-word detection.
  - Implemented parent category conflict matching (e.g. user with Cashew allergy alerted when product declares generic `nut` or `tree nuts`).
  - Built high-visibility pulsating red `🚨 ALLERGEN DANGER DETECTED` card in `app/templates/result.html` with `DO NOT CONSUME` badge.
  - Added dynamic re-evaluation in `GET /api/user/analysis/{history_id}` so past scans dynamically verify against current profile allergies.
- **Server-Side Route Protection & Logout Privacy Lockdown**:
  - Added server-side authentication guards in `app/main.py`: automatic HTTP 303 Redirect to `/login` for unauthenticated requests to `/`, `/profile`, `/history`.
  - Locked down `/api/user/profiles` and `/api/user/history` to reject unauthenticated requests.
  - Configured complete client storage wiping on logout (`food_intellect_*` keys and `sessionStorage`) resolving stale profile display.

#### 🧪 Validation Evidence
- Verified Good Day Fruit & Nut Cookies scan against User Profile "C" (Cashew allergy): engine returned `is_safe=False`, `warning_level="DANGER"`, matched `['Cashews']`.
- Verified logout workflow: clicking "Log Out" wipes local storage and redirects immediately to `/login`. Direct navigation to `/` while logged out triggers 303 Redirect to `/login`.

---

## 📅 Date: 2026-10-25

### ✅ App and safety-engine validation

#### What was completed
- Confirmed the application layer remains functional in the final project baseline.
- Verified that the allergen safety decision flow is aligned with the current product analysis pipeline.
- Integrated the Member 3 gateway work into the merged main branch.
- Supported final project validation and demo-readiness checks.

#### Key technical outcomes
- Deterministic allergy logic remains compatible with the current ingestion and analysis flow.
- App routes and product analysis wiring remain in the main project branch.
- Safety outputs remain usable for demo presentations and testing scenarios.

#### Validation evidence
- `pytest -q` completed successfully with: `59 passed, 13 warnings in 38.63s`
- The warnings are non-blocking and originate from the OCR stack library deprecations.

### Status
✅ Completed and integrated into the current project codebase

---

## 📌 Summary of contribution
Member 3 focused on the application gateway, user-facing flow, and deterministic allergy safety checks. The Member 3 work is now part of the main merged project and remains stable in the final validation run.
