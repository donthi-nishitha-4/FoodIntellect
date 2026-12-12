#pyrefly: ignore[missing-import]
from fastapi import APIRouter, Depends, HTTPException, Request
#pyrefly: ignore[missing-import]
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import User
from app.api.routes_auth import get_current_user_optional
from src.core.llm import LLMClient
from schemas.contracts import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest, http_request: Request, db: Session = Depends(get_db)):
    try:
        user_context = ""
        current_user = get_current_user_optional(http_request, db)
        if current_user:
            target_user = current_user
            if request.user_id and request.user_id != current_user.id:
                candidate = db.query(User).filter(User.id == request.user_id).first()
                if candidate and candidate.parent_id == current_user.id:
                    target_user = candidate
            user_context = (
                f"\nUser Profile:\n"
                f"- Dietary preference: {target_user.dietary_preference or 'None specified'}\n"
                f"- Known allergies: {target_user.allergies or 'None specified'}\n"
                f"- Age: {target_user.age or 'Not specified'}\n"
            )

        system_prompt = (
            "You are FoodIntellect, an expert AI nutritionist and food safety assistant. "
            "Help the user understand food ingredients, nutrition labels, additive safety, and allergen risks. "
            "Always be clear, evidence-based, concise, and helpful. "
            f"{user_context}"
        )

        answer = LLMClient().complete(request.prompt, system_prompt=system_prompt)
        
        if "[ERROR]" in answer:
            answer = "I'm having temporary trouble connecting to the AI service. Please try asking again in a few moments."

        return ChatResponse(success=True, answer=answer)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))