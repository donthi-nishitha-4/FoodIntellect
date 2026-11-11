#pyrefly: ignore[missing-import]
from fastapi import APIRouter, Depends, HTTPException
#pyrefly: ignore[missing-import]
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import User
from src.core.llm import LLMClient
from schemas.contracts import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    try:
        user_context = ""
        if request.user_id:
            user = db.query(User).filter(User.id == request.user_id).first()
            if user:
                user_context = (
                    f"\nUser Profile:\n"
                    f"- Dietary preference: {user.dietary_preference or 'None specified'}\n"
                    f"- Known allergies: {user.allergies or 'None specified'}\n"
                    f"- Age: {user.age or 'Not specified'}\n"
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