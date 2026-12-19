from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.database.connection import engine, ensure_schema
from app.database.base import Base
from app.database.session import SessionLocal

# Import models so SQLAlchemy knows about tables
from app.models import workflow
from app.models import user
from app.models import decision
from app.models import audit_log

from app.api.router import api_router

from app.ai.prediction_model import workflow_model

from app.core.security import decode_access_token
from app.services.audit_service import create_audit_log


# Create database tables (in DB_SCHEMA when configured)
ensure_schema()
Base.metadata.create_all(bind=engine)

# Optional live-demo account + sample data (only when DEMO_PASSWORD is set)
try:
    from app.services.demo_seed import ensure_demo_data
    _db = SessionLocal()
    try:
        ensure_demo_data(_db)
    finally:
        _db.close()
except Exception as _e:
    print(f"Demo seed warning: {_e}")


app = FastAPI(
    title="Enterprise AI Workflow Platform",
    description="AI powered business process intelligence platform",
    version="1.0.0"
)


# -------------------- CORS (allows the frontend to call this API) --------------------
# Auth uses a Bearer token in the header (not cookies), so credentials aren't
# needed and we can safely allow all origins for local/dev use. Lock this down
# to your real frontend URL(s) before deploying.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------- Audit Middleware --------------------

@app.middleware("http")
async def audit_middleware(request: Request, call_next):

    response = await call_next(request)

    db = SessionLocal()

    try:

        username = "anonymous"

        auth_header = request.headers.get("Authorization")

        if auth_header and auth_header.startswith("Bearer "):

            token = auth_header.split(" ")[1]

            payload = decode_access_token(token)

            if payload:

                username = payload.get("sub", "anonymous")

        create_audit_log(
            db=db,
            username=username,
            method=request.method,
            endpoint=request.url.path,
            action="API Request",
            status_code=response.status_code
        )

    except Exception as e:

        print(f"Audit log warning: {e}")

    finally:

        db.close()

    return response


# Register all API routes
app.include_router(
    api_router,
    prefix="/api/v1"
)


# Home route
@app.get("/")
def home():

    return {
        "message": "Enterprise AI Platform"
    }


# Favicon route
@app.get("/favicon.ico", include_in_schema=False)
def favicon():

    import os
    path = os.path.join(os.path.dirname(__file__), "..", "favicon.ico")
    return FileResponse(os.path.normpath(path))


# Train / Load AI model
@app.on_event("startup")
def train_model_on_startup():

    try:

        workflow_model.ensure_loaded()
        print("AI risk model ready.")

    except Exception as e:

        print(
            f"AI model startup warning: {e}"
        )



# Run application
if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
