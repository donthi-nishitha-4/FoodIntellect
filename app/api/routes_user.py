#pyrefly: ignore[missing-import]
from fastapi import APIRouter, Depends, HTTPException, Query, Request
#pyrefly: ignore[missing-import]
from pydantic import BaseModel
#pyrefly: ignore[missing-import]
from sqlalchemy.orm import Session
#pyrefly: ignore[missing-import]
from sqlalchemy.exc import SQLAlchemyError
from typing import Optional, List
import json

from app.db.session import get_db
from app.db.models import User, AnalysisHistory
from app.api.routes_auth import get_current_user_optional

router = APIRouter()

class UserProfile(BaseModel):
    id: Optional[int] = None
    name: str
    email: Optional[str] = None
    age: Optional[int] = None
    dietary_preference: Optional[str] = None
    allergies: Optional[str] = None

@router.get("/profiles")
def get_all_profiles(request: Request, db: Session = Depends(get_db)):
    """Fetch family member profiles for the authenticated account."""
    current_user = get_current_user_optional(request, db)
    if not current_user:
        return {"success": False, "profiles": [], "message": "Not authenticated"}

    users = db.query(User).filter(
        (User.id == current_user.id) | (User.parent_id == current_user.id)
    ).order_by(User.id.asc()).all()

    profiles_list = []
    for u in users:
        count = db.query(AnalysisHistory).filter(AnalysisHistory.user_id == u.id).count()
        display_email = "" if (u.email and u.email.endswith("@family.local")) else u.email
        profiles_list.append({
            "id": u.id,
            "name": u.name,
            "email": display_email,
            "age": u.age,
            "dietary_preference": u.dietary_preference,
            "allergies": u.allergies,
            "scan_count": count,
            "is_main_account": (u.id == current_user.id)
        })
    return {"success": True, "profiles": profiles_list}

@router.get("/profile")
def get_profile(user_id: Optional[int] = Query(None), email: Optional[str] = Query(None), db: Session = Depends(get_db)):
    """Fetch permanent user profile by ID or email, or return the default/latest user."""
    query = db.query(User)
    if user_id:
        user = query.filter(User.id == user_id).first()
    elif email:
        user = query.filter(User.email == email.strip().lower()).first()
    else:
        user = query.order_by(User.id.desc()).first()

    if not user:
        return {"success": False, "profile": None}

    return {
        "success": True,
        "profile": {
            "id": user.id,
            "name": user.name,
            "email": "" if (user.email and user.email.endswith("@family.local")) else user.email,
            "age": user.age,
            "dietary_preference": user.dietary_preference,
            "allergies": user.allergies,
        }
    }

@router.post("/profile")
def save_profile(profile: UserProfile, request: Request, db: Session = Depends(get_db)):
    name = profile.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Name is required")

    email = profile.email.strip().lower() if profile.email else f"{name.lower().replace(' ', '_')}@family.local"

    try:
        current_user = get_current_user_optional(request, db)
        user = None
        if profile.id:
            user = db.query(User).filter(User.id == profile.id).first()
        elif profile.email:
            existing = db.query(User).filter(User.email == email).first()
            if existing and existing.name.lower() == name.lower():
                user = existing
            elif existing:
                # Same email used across family: guarantee unique slug in DB
                email = f"{name.lower().replace(' ', '_')}_{existing.id}@family.local"

        if not user:
            parent_id = current_user.id if (current_user and current_user.email != email) else None
            user = User(
                name=name,
                email=email,
                parent_id=parent_id,
                age=profile.age,
                dietary_preference=profile.dietary_preference,
                allergies=profile.allergies,
            )
            db.add(user)
        else:
            user.name = name
            user.age = profile.age
            user.dietary_preference = profile.dietary_preference
            user.allergies = profile.allergies

        db.commit()
        db.refresh(user)

        return {
            "success": True,
            "message": f"Profile '{user.name}' saved successfully",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": "" if (user.email and user.email.endswith("@family.local")) else user.email,
                "age": user.age,
                "dietary_preference": user.dietary_preference,
                "allergies": user.allergies,
            }
        }
    except SQLAlchemyError as err:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error while saving profile: {err}")

@router.delete("/profile/{user_id}")
def delete_profile(user_id: int, db: Session = Depends(get_db)):
    """Delete a family member profile."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Profile not found")
    name = user.name
    db.delete(user)
    db.commit()
    return {"success": True, "message": f"Profile '{name}' deleted"}

@router.get("/history/{user_id}")
def get_user_history(user_id: int, request: Request, db: Session = Depends(get_db)):
    """Fetch permanently saved analysis history strictly for this user."""
    current_user = get_current_user_optional(request, db)
    if not current_user:
        raise HTTPException(status_code=401, detail="Please sign in to access analysis history")
    if user_id != current_user.id:
        target = db.query(User).filter(User.id == user_id).first()
        if target and target.parent_id and target.parent_id != current_user.id:
            raise HTTPException(status_code=403, detail="Unauthorized access to this family profile")

    user_records = db.query(AnalysisHistory).filter(
        AnalysisHistory.user_id == user_id
    ).order_by(AnalysisHistory.created_at.desc()).limit(50).all()

    # If this user has no scans yet, claim unassigned (user_id=0) scans
    if not user_records:
        unassigned = db.query(AnalysisHistory).filter(
            AnalysisHistory.user_id == 0
        ).all()
        if unassigned:
            for rec in unassigned:
                rec.user_id = user_id
            db.commit()
            user_records = db.query(AnalysisHistory).filter(
                AnalysisHistory.user_id == user_id
            ).order_by(AnalysisHistory.created_at.desc()).limit(50).all()

    user = db.query(User).filter(User.id == user_id).first()
    user_name = user.name if user else f"User #{user_id}"

    history_list = []
    for r in user_records:
        history_list.append({
            "id": r.id,
            "product_name": r.product_name,
            "barcode": r.barcode,
            "created_at": r.created_at.strftime("%Y-%m-%d %H:%M") if r.created_at else "Recently",
        })

    return {
        "success": True,
        "user_id": user_id,
        "user_name": user_name,
        "history": history_list
    }

@router.get("/analysis/{history_id}")
def get_analysis_by_id(history_id: int, user_id: Optional[int] = None, db: Session = Depends(get_db)):
    """Fetch a specific analysis record permanently stored in DB, re-evaluating safety for the user profile."""
    record = db.query(AnalysisHistory).filter(AnalysisHistory.id == history_id).first()
    if not record or not record.analysis:
        raise HTTPException(status_code=404, detail="Analysis record not found")
    
    analysis_dict = json.loads(record.analysis)
    
    # Re-evaluate with AllergyEngine so updated profile allergies or enhanced taxonomy apply
    target_uid = user_id or record.user_id
    if target_uid:
        db_user = db.query(User).filter(User.id == target_uid).first()
        if db_user and db_user.allergies:
            user_allergies = [a.strip() for a in db_user.allergies.split(",") if a.strip()]
            from app.core.allergy_engine import AllergyEngine
            from schemas.contracts import ProductData, UserProfile
            
            ingredients = []
            if record.ingredients:
                try:
                    ingredients = json.loads(record.ingredients)
                except Exception:
                    ingredients = []
            if not ingredients and "ingredient_analysis" in analysis_dict:
                ingredients = [i.get("ingredient", "") for i in analysis_dict["ingredient_analysis"] if i.get("ingredient")]

            product = ProductData(
                product_id=str(record.id),
                product_name=record.product_name,
                barcode=record.barcode,
                ingredients=ingredients,
                allergens=analysis_dict.get("allergens", [])
            )
            user_prof = UserProfile(
                user_id=str(db_user.id),
                name=db_user.name,
                allergies=user_allergies
            )
            allergy_res = AllergyEngine().evaluate_safety(product, user_prof)
            if not allergy_res.is_safe:
                analysis_dict["allergy_warning"] = {
                    "level": allergy_res.warning_level,
                    "matched": allergy_res.matched_allergens,
                    "message": allergy_res.explanation
                }
                analysis_dict["recommendation"] = {
                    "type": "allergy_alert",
                    "message": f"⚠️ ALLERGEN WARNING: Do not consume. Contains {', '.join(allergy_res.matched_allergens).upper()} matching profile allergy."
                }
            else:
                analysis_dict["allergy_warning"] = {
                    "level": "SAFE",
                    "matched": [],
                    "message": allergy_res.explanation or "✓ Safe for your profile allergies: No conflicting allergens detected."
                }

    return {
        "success": True,
        "analysis": analysis_dict
    }