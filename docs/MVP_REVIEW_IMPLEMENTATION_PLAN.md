# 📋 FoodIntellect — Post-Review MVP Implementation Plan & Task Tracker

> **Source Review:** Intermediate Minimum Viable Product (MVP) Evaluation  
> **Overall Score:** 3.9 / 5.0  
> **Status:** Active Sprint — Hardening MVP to Final Submission Grade  
> **Architecture Clarification:** Authentication is powered by **Custom Cryptographic Session Tokens with PBKDF2-SHA256 Hashing** (neither Clerk nor stateless JWT).

---

## 🎯 Task Tracker & Progress Status

| ID | Category | Item Description | Priority | Files Affected | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **SEC-01** | Safety Logic | **Unknown / Empty Barcode Handling**: Never mark empty ingredients as `SAFE`; trigger Amber "Unverified / Insufficient Data" Alert (`warning_level="WARNING"`). | 🚨 Critical | `app/core/allergy_engine.py`<br>`app/api/routes_analyze.py`<br>`app/templates/result.html` | ✅ Completed |
| **SEC-02** | Data Reliability | **Pre-Seed Known Barcodes**: Pre-seed popular Indian snack barcodes (e.g. Parle-G, Maggi, Good Day, Del Monte) so offline/missing OFF lookups succeed reliably. | 🟡 High | `ingestion/openfoodfacts/client.py`<br>`app/api/routes_ingest.py` | ✅ Completed |
| **FE-01** | UI Rendering | **Food Q&A Markdown Parser**: Integrate markdown rendering (tables, headers, bold, bullet lists) in `index.html` chat response to fix raw markdown output. | 🚨 Critical | `app/templates/index.html`<br>`app/static/js/app.js` | ✅ Completed |
| **FE-02** | UI / Input Validation | **Allergy & Diet Chip / Tag Selector**: Replace free-text typing with clickable multi-select chips (Dairy, Tree Nuts, Peanuts, Gluten, Soy, Eggs, etc.) + custom tag creation. | 🟡 High | `app/templates/profile.html`<br>`app/templates/login.html` | ✅ Completed |
| **FE-03** | Modal UX | **In-App Custom Confirmation Modal**: Replace native browser `confirm()` popup with glassmorphism modal for family member deletion. | 🟢 Medium | `app/templates/profile.html` | ✅ Completed |
| **FE-04** | Form Alignment | **Edit Profile Layout & Alignment Fix**: Fix grid/flexbox alignment, input widths, and button padding on Edit Profile screen. | 🟢 Medium | `app/templates/profile.html`<br>`app/static/css/theme.css` | ✅ Completed |
| **FE-05** | Scannable Verdict | **Interactive Accordion & Macro Nutri-Bars**: Add 5-second scannable macro bars (Energy, Sugar, Sat Fat, Sodium) and collapsible accordions for dense reports. | 🟢 Medium | `app/templates/result.html` | ✅ Completed |
| **AUTH-01**| Architecture Clarification | **Clarify JWT vs Clerk Authentication**: Document custom DB-backed cryptographic session token mechanism with PBKDF2-SHA256 password hashing. | ℹ️ Architecture | `app/core/auth.py`<br>`app/api/routes_auth.py`<br>`README.md` | ✅ Completed |

---

## 🛠️ Detailed Technical Implementation Specifications

### Phase 1: Critical Safety Fix — Unknown / Empty Barcode Handling
- **Issue**: Barcode `890428700345` returned empty ingredients, but `AllergyEngine` evaluated 0 conflicts and defaulted to `is_safe=True` and green `SAFE`.
- **Fix**:
  1. In `app/core/allergy_engine.py`: If `not product.ingredients and not product.structured_ingredients and not product.allergens`, or product title contains "Unknown Product":
     - `is_safe = False`
     - `warning_level = "WARNING"`
     - `explanation = "⚠️ INSUFFICIENT DATA: Product ingredients could not be verified from packaging or barcode databases. Exercise caution and verify the physical packaging before consuming."`
  2. In `app/templates/result.html`: Add an Amber card for `warning_level === "WARNING"` or `"UNVERIFIED"` with distinct styling from the red DANGER card.

### Phase 2: Food Q&A Frontend Markdown Parser
- **Issue**: Ferrero Rocher chat response showed `**Short answer**`, `### If you need...`, and broken pipe table characters.
- **Fix**:
  1. Add a comprehensive, robust client-side markdown formatter in `index.html` (supporting headings `###`, tables `|`, bold `**`, code blocks, lists).
  2. Update `#chat-response` to set `.innerHTML = formatMarkdown(data.answer)`.

### Phase 3: Clickable Multi-Select Allergy Chips & Tag Builder
- **Issue**: Comma-separated typing allowed errors like `"Ketckup"` or inconsistent naming.
- **Fix**:
  1. Add pre-defined chips for Top 10 Allergens: `[🥛 Milk/Dairy] [🥜 Peanuts] [🌰 Tree Nuts] [🌾 Gluten/Wheat] [🌱 Soy] [🥚 Eggs] [🐟 Fish] [🦐 Shellfish] [🍯 Sesame] [🌭 Mustard]`.
  2. Add pre-defined chips for Dietary Preferences: `[Vegetarian] [Vegan] [Gluten-Free] [Halal] [Keto] [Low Sugar]`.
  3. Interactive toggle: clicking adds/removes chip, dynamically updating the active array.
  4. Allow typing custom tags with "+ Add" or Enter key.

### Phase 4: Glassmorphism In-App Delete Modal & Form Alignment
- **Issue**: Native `confirm()` looks unpolished; form inputs on Edit Profile have minor left/right alignment quirks.
- **Fix**:
  1. Create `<div id="deleteConfirmModal" class="modal-overlay">` with sleek glassmorphism styling, "Delete Member" and "Cancel" buttons.
  2. Enforce `width: 100%`, `box-sizing: border-box`, and consistent container gaps in `profile.html`.

### Phase 5: 5-Second Scannable Verdict & Interactive Report Accordions
- **Issue**: Report is text-heavy and requires excessive scrolling.
- **Fix**:
  1. Introduce top Macro Nutrient Cards (Energy kcal, Sugars g, Saturated Fat g, Sodium mg) with color-coded traffic light indicators (Green = Low, Amber = Moderate, Red = High).
  2. Implement interactive `<details class="report-accordion" open>` for Verdict, Health Pros & Cons, and Ingredient Breakdown.
