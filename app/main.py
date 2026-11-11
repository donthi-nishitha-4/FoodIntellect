# pyrefly: ignore[missing-import]
from fastapi import FastAPI, Request, Depends
# pyrefly: ignore[missing-import]
from fastapi.responses import RedirectResponse
# pyrefly: ignore[missing-import]
from fastapi.staticfiles import StaticFiles
# pyrefly: ignore[missing-import]
from fastapi.templating import Jinja2Templates
# pyrefly: ignore[missing-import]
from sqlalchemy.orm import Session

from dotenv import load_dotenv

load_dotenv()

from app.db.session import engine, Base, get_db
#pyrefly: ignore[missing-import]
from sqlalchemy import text

from app.api.routes_ingest import router as ingest_router
from app.api.routes_analyze import router as analyze_router
from app.api.routes_user import router as user_router
# pyrefly: ignore[missing-import]
from app.api.routes_chat import router as chat_router
#pyrefly: ignore[missing-import]
from app.api.routes_auth import router as auth_router, get_current_user_optional


# Create database tables and ensure schema migrations
Base.metadata.create_all(bind=engine)
with engine.connect() as conn:
    for col, col_type in [("password_hash", "VARCHAR(255)"), ("parent_id", "INTEGER")]:
        try:
            conn.execute(text(f"ALTER TABLE users ADD COLUMN {col} {col_type}"))
            conn.commit()
        except Exception:
            pass


app = FastAPI(
    title="Food Intellect API",
    description="AI Powered Food Intelligence and Alternatives Recommendation Platform",
    version="1.0"
)


# Static files
app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)


# Templates
templates = Jinja2Templates(
    directory="app/templates"
)

app.include_router(chat_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
# API routes
app.include_router(
    ingest_router,
    prefix="/api"
)

app.include_router(
    analyze_router,
    prefix="/api"
)

app.include_router(
    user_router,
    prefix="/api/user"
)




@app.get("/")
def home(request: Request, db: Session = Depends(get_db)):
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"user": user}
    )


@app.get("/result")
def result_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="result.html",
        context={}
    )


@app.get("/profile")
def profile_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={"user": user}
    )


@app.get("/history")
def history_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="history.html",
        context={"user": user}
    )


@app.get("/login")
def login_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user_optional(request, db)
    if user:
        return RedirectResponse(url="/", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )
