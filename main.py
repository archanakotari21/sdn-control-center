
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from intent_schema import NetworkIntent
from intent_parser import parse_intent
from database import SessionLocal, engine, Base
from models import IntentRecord
from policy_engine import check_policy
from mock_controller import apply_intent


# Create database tables
Base.metadata.create_all(bind=engine)


# Create FastAPI application
app = FastAPI(title="AI-Driven SDN Control Center")


# Enable CORS for the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request model for natural-language intents
class NaturalLanguageRequest(BaseModel):
    text: str = Field(min_length=1, pattern=r".*\S.*")


# Database session dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Save an approved intent in the database
def save_intent(intent: NetworkIntent, db: Session):
    db_intent = IntentRecord(**intent.model_dump())

    db.add(db_intent)
    db.commit()
    db.refresh(db_intent)

    return {
        "id": db_intent.id,
        "intent_type": db_intent.intent_type,
        "source_host": db_intent.source_host,
        "destination_host": db_intent.destination_host,
        "bandwidth_mbps": db_intent.bandwidth_mbps,
        "max_latency_ms": db_intent.max_latency_ms,
        "description": db_intent.description,
    }


# Check, save, and apply an intent
def process_intent(intent: NetworkIntent, db: Session):

    # 1. Check policy before saving or applying
    policy_result = check_policy(intent)

    if not policy_result["allowed"]:
        raise HTTPException(
            status_code=403,
            detail={
                "message": "Network intent rejected by policy",
                "policy": policy_result,
            },
        )

    # 2. Save the approved intent
    saved_intent = save_intent(intent, db)

    # 3. Apply the intent through the mock controller
    controller_result = apply_intent(intent)

    return {
        "message": "Intent approved and processed",
        "policy": policy_result,
        "intent": saved_intent,
        "controller": controller_result,
    }


# Home route
@app.get("/")
def home():
    return {
        "message": "Welcome to the SDN Control Center!",
        "status": "Backend is running",
    }


# Create intent directly
@app.post("/intents")
def create_intent(
    intent: NetworkIntent,
    db: Session = Depends(get_db),
):
    return process_intent(intent, db)


# Parse natural language and create an intent
@app.post("/intents/parse")
def parse_and_create_intent(
    request: NaturalLanguageRequest,
    db: Session = Depends(get_db),
):
    try:
        intent = parse_intent(request.text)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    return process_intent(intent, db)


# Get all saved intents
@app.get("/intents")
def list_intents(db: Session = Depends(get_db)):

    intents = (
        db.query(IntentRecord)
        .order_by(IntentRecord.id)
        .all()
    )

    return {
        "total": len(intents),
        "intents": [
            {
                "id": item.id,
                "intent_type": item.intent_type,
                "source_host": item.source_host,
                "destination_host": item.destination_host,
                "bandwidth_mbps": item.bandwidth_mbps,
                "max_latency_ms": item.max_latency_ms,
                "description": item.description,
            }
            for item in intents
        ],
    }
