"""
Analyze Route — Member 3 Gateway (Integrated with Member 2 RAG Engine)

POST /api/analyze/
  - Accepts ProductRequest (product name, ingredients, allergens, nutrition)
  - Runs deterministic AllergyEngine safety check (Member 3)
  - Calls execute_full_analysis() → RAGPipeline → LLM synthesis (Member 2)
  - Saves result to AnalysisHistory (SQLite)
  - Returns AnalysisResponse JSON
"""
# pyrefly: ignore[missing-import]
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from typing import List, Optional
import json

# pyrefly: ignore[missing-import]
from sqlalchemy.orm import Session

from schemas.contracts import (
    ProductData,
    NutritionFacts,
    UserProfile,
)
from app.core.allergy_engine import AllergyEngine
from app.db.session import get_db
from app.db.models import AnalysisHistory
from app.api.routes_auth import get_current_user_optional
from ai_engine.routes_analyze_helper import execute_full_analysis
from ingestion.openfoodfacts.client import PRESEEDED_PRODUCTS

router = APIRouter(
    prefix="/analyze",
    tags=["Analysis"]
)

_allergy_engine = AllergyEngine()


def _build_default_catalog() -> List[ProductData]:
    """Build an in-memory catalog from PRESEEDED_PRODUCTS for RecommenderEngine."""
    catalog: List[ProductData] = []
    seen_names = set()
    for barcode, item in PRESEEDED_PRODUCTS.items():
        name = item["product_name"]
        if name in seen_names:
            continue
        seen_names.add(name)
        n = item.get("nutrition", {})
        catalog.append(ProductData(
            product_id=f"seed_{barcode}",
            product_name=name,
            brand=item.get("brand"),
            barcode=barcode,
            ingredients=item.get("ingredients", []),
            allergens=item.get("allergens", []),
            categories=item.get("categories", []),
            nutrition=NutritionFacts(**n),
            source="openfoodfacts",
        ))
    return catalog


_DEFAULT_CATALOG: List[ProductData] = _build_default_catalog()


class ProductRequest(BaseModel):
    product_name: str
    barcode: Optional[str] = None
    ingredients: List[str] = []
    allergens: List[str] = []
    nutrition: dict = {}
    user_id: Optional[str] = None
    user_allergies: List[str] = []


def _build_product_data(req: ProductRequest) -> ProductData:
    """Convert incoming ProductRequest → shared ProductData contract."""
    n = req.nutrition

    def _f(key, *alt):
        for k in [key] + list(alt):
            if k in n and n[k] is not None:
                try:
                    return float(n[k])
                except (TypeError, ValueError):
                    pass
        return None

    nutrition = NutritionFacts(
        energy_kcal=_f("energy_kcal"),
        fat_g=_f("fat_g", "fat"),
        saturated_fat_g=_f("saturated_fat_g", "saturated_fat", "sat_fat"),
        sugars_g=_f("sugars_g", "sugars", "total_sugars"),
        sodium_mg=_f("sodium_mg", "sodium"),
        protein_g=_f("protein_g", "protein"),
        fiber_g=_f("fiber_g", "fiber"),
    )

    return ProductData(
        product_id=f"web_{abs(hash(req.product_name)) % 100000}",
        product_name=req.product_name,
        ingredients=req.ingredients,
        allergens=req.allergens,
        nutrition=nutrition,
        source="manual",
    )


@router.post("/")
def analyze_product(
    product_req: ProductRequest,
    request: Request = None,  # type: ignore[assignment]
    db: Session = Depends(get_db)
):
    """
    Full AI-powered product analysis endpoint.

    1. Build ProductData from request
    2. Run AllergyEngine (deterministic safety check)
    3. Call execute_full_analysis() → RAGPipeline + LLM synthesis
    4. Save to DB history
    5. Return structured analysis response
    """
    product = _build_product_data(product_req)

    # Step 1: Deterministic allergy check
    user_allergies = product_req.user_allergies or []
    target_uid = None
    if product_req.user_id:
        try:
            target_uid = int(str(product_req.user_id).strip())
        except (ValueError, TypeError):
            target_uid = None

    auth_user = get_current_user_optional(request, db) if request is not None else None
    if target_uid and auth_user is not None:
        from app.db.models import User as DBUser
        candidate = db.query(DBUser).filter(DBUser.id == target_uid).first()
        if not candidate or (candidate.id != auth_user.id and candidate.parent_id != auth_user.id):
            target_uid = auth_user.id
    elif not target_uid and auth_user is not None:
        target_uid = auth_user.id

    if not user_allergies and auth_user is not None:
        try:
            from app.db.models import User as DBUser
            db_user = db.query(DBUser).filter(DBUser.id == target_uid).first() if target_uid else auth_user
            if db_user and db_user.allergies:
                user_allergies = [a.strip() for a in db_user.allergies.split(",") if a.strip()]
        except Exception as e:
            print(f"[WARN] Failed to fetch user allergies: {e}", flush=True)

    user = UserProfile(
        user_id=str(target_uid) if target_uid else (product_req.user_id or "anonymous"),
        name="User",
        allergies=user_allergies,
    )
    allergy_result = _allergy_engine.evaluate_safety(product, user)

    # Step 2: Full RAG analysis (Member 2 AI engine)
    try:
        analysis_response = execute_full_analysis(
            product=product,
            user_profile=user,
            allergy_check_result=allergy_result,
            catalog=_DEFAULT_CATALOG,
        )

        # Build ingredient analysis list for frontend
        ingredient_analysis = []
        for ing in product.ingredients:
            lowered = ing.lower()
            if "sugar" in lowered or "syrup" in lowered or "sweetener" in lowered:
                category, explanation = "Sweetener", "Adds sweetness; high sugar intake is linked to obesity and metabolic issues."
            elif "flour" in lowered or "wheat" in lowered or "oat" in lowered or "rice" in lowered:
                category, explanation = "Grain", "Provides carbohydrate energy; whole grain versions offer higher fibre."
            elif "oil" in lowered or "fat" in lowered or "butter" in lowered:
                category, explanation = "Fat", "Contributes to texture and shelf life; saturated fats should be limited."
            elif "salt" in lowered or "sodium" in lowered:
                category, explanation = "Seasoning", "Enhances flavour; high sodium is associated with hypertension."
            elif "lecithin" in lowered or "emulsif" in lowered:
                category, explanation = "Emulsifier", "Keeps ingredients blended; generally considered safe at approved levels."
            elif "milk" in lowered or "whey" in lowered or "casein" in lowered or "cream" in lowered:
                category, explanation = "Dairy", "Provides protein and calcium; major allergen for lactose-intolerant individuals."
            elif "cocoa" in lowered or "chocolate" in lowered:
                category, explanation = "Flavoring", "Adds rich flavour; dark cocoa contains antioxidant flavonoids."
            elif "protein" in lowered or "pea protein" in lowered:
                category, explanation = "Protein Source", "Supports satiety and muscle maintenance."
            elif "preservative" in lowered or "benzoate" in lowered or "sorbate" in lowered:
                category, explanation = "Preservative", "Extends shelf life; some synthetic preservatives require monitoring at high doses."
            elif "colour" in lowered or "color" in lowered or "dye" in lowered:
                category, explanation = "Food Coloring", "Provides visual appeal; some artificial colorants are linked to hyperactivity in children."
            else:
                category, explanation = "Ingredient", "Common ingredient used for flavour, texture, or stability."
            ingredient_analysis.append({
                "ingredient": ing,
                "category": category,
                "explanation": explanation,
            })

        # Allergy warning structure for frontend
        if not allergy_result.is_safe:
            allergy_warning = {
                "level": allergy_result.warning_level,
                "matched": allergy_result.matched_allergens,
                "message": allergy_result.explanation,
            }
        else:
            allergy_warning = {
                "level": "SAFE",
                "matched": [],
                "message": allergy_result.explanation or "✓ Safe for your profile allergies: No conflicting allergens detected.",
            }

        # Healthier alternative recommendation (separate from allergen warning)
        if not allergy_result.is_safe:
            if allergy_result.warning_level == "DANGER":
                rec_message = f"⚠️ ALLERGEN WARNING: Do not consume. Contains {', '.join(allergy_result.matched_allergens).upper()} matching your profile allergy. Choose an allergen-certified safe alternative."
                rec_type = "allergy_alert"
            else:
                rec_message = "⚠️ UNVERIFIED INGREDIENTS: Barcode data did not contain an ingredients list. Check physical packaging for allergens before consuming."
                rec_type = "unverified_warning"
        else:
            if analysis_response.recommendations:
                top_rec = analysis_response.recommendations[0]
                rec_message = f"Healthier swap: **{top_rec.product_name}** ({top_rec.brand or 'Alternative'}) — {top_rec.reason}"
            else:
                # Find a non-allergen takeaway for nutrition recommendation
                rec_candidates = [
                    t for t in analysis_response.key_takeaways
                    if not t.startswith("✓ No matching") and not t.startswith("🚨") and not t.startswith("⚠ Allergen") and not t.startswith("⚠️ INSUFFICIENT")
                ]
                rec_message = rec_candidates[-1] if rec_candidates else "Compare nutrition labels for a lower-sugar or whole-grain alternative."
            rec_type = "healthier alternative"

        analysis_dict = {
            "product_name": analysis_response.product.product_name,
            "health_score": analysis_response.health_score,
            "overall_assessment": analysis_response.summary or "Analysis complete.",
            "key_takeaways": analysis_response.key_takeaways,
            "ingredient_analysis": ingredient_analysis,
            "allergens": product.allergens,
            "nutrition": product.nutrition.model_dump(),
            "allergy_warning": allergy_warning,
            "confidence_score": analysis_response.confidence_score,
            "health_summary": (
                f"Health Score: {analysis_response.health_score}/100. "
                + (analysis_response.summary or "")
            ),
            "recommendation": {
                "type": rec_type,
                "message": rec_message,
            },
            "pipeline": "rag_llm",
        }

    except Exception as exc:
        # Graceful fallback: deterministic rule-based summary
        sugars = product.nutrition.sugars_g or 0
        sat_fat = product.nutrition.saturated_fat_g or 0
        sodium = product.nutrition.sodium_mg or 0
        health_score = max(0, min(100, int(100 - sugars * 1.2 - sat_fat * 2.0 - sodium * 0.02)))

        fallback_allergy_warning = {
            "level": allergy_result.warning_level,
            "matched": allergy_result.matched_allergens,
            "message": allergy_result.explanation,
        } if not allergy_result.is_safe else {
            "level": "SAFE",
            "matched": [],
            "message": allergy_result.explanation or "✓ Safe for your profile allergies: No conflicting allergens detected.",
        }

        analysis_dict = {
            "product_name": product.product_name,
            "health_score": health_score,
            "overall_assessment": "Analysis via deterministic engine (LLM unavailable).",
            "key_takeaways": [],
            "ingredient_analysis": [{"ingredient": i, "category": "Ingredient", "explanation": ""} for i in product.ingredients],
            "allergens": product.allergens,
            "nutrition": product.nutrition.model_dump(),
            "allergy_warning": fallback_allergy_warning,
            "confidence_score": 0.5,
            "health_summary": f"Health Score: {health_score}/100",
            "recommendation": {
                "type": "allergy_alert" if allergy_result.warning_level == "DANGER" else ("unverified_warning" if allergy_result.warning_level == "WARNING" else "healthier alternative"),
                "message": (
                    f"⚠️ ALLERGEN WARNING: Do not consume. Contains {', '.join(allergy_result.matched_allergens).upper()}."
                    if allergy_result.warning_level == "DANGER"
                    else (
                        "⚠️ UNVERIFIED INGREDIENTS: Check the physical package for allergen warnings before consuming."
                        if allergy_result.warning_level == "WARNING"
                        else "Compare labels for lower sugar and sodium alternatives."
                    )
                ),
            },
            "pipeline": "deterministic_fallback",
            "fallback_reason": str(exc),
        }

    # Save to DB history (only attribute to authenticated user/family when called over HTTP)
    try:
        saved_uid = target_uid or 0
        if saved_uid == 0 and auth_user is not None:
            saved_uid = auth_user.id
        history_entry = AnalysisHistory(
            user_id=saved_uid,
            product_name=product.product_name,
            barcode=product_req.barcode,
            ingredients=json.dumps(product.ingredients),
            analysis=json.dumps(analysis_dict),
        )
        db.add(history_entry)
        db.commit()
    except Exception as e:
        print(f"[WARN] Failed to save history entry: {e}", flush=True)

    return {
        "success": True,
        "analysis": analysis_dict,
    }