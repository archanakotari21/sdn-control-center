
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import Base, engine, SessionLocal
from models import IntentRecord
from intent_schema import NetworkIntent
from intent_parser import parse_intent
from policy_engine import check_policy
from mock_controller import apply_intent


# Create FastAPI application
app = FastAPI(title="AI-Driven SDN Control Center")


# Enable CORS for React frontend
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


# Create database tables if they do not exist
Base.metadata.create_all(bind=engine)


# Database connection
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Request model for natural-language input
class IntentRequest(BaseModel):
    text: str


# Process and save an intent
def process_intent(intent: NetworkIntent, db: Session):

    # Check policy
    policy_result = check_policy(intent)

    # Apply controller action only if policy allows
    controller_result = None

    if policy_result["allowed"]:
        controller_result = apply_intent(intent)

    # Determine intent status
    if not policy_result["allowed"]:
        status = "rejected"
    elif controller_result and controller_result["success"]:
        status = "applied"
    else:
        status = "controller_failed"

    # Save intent in database
    record = IntentRecord(
        intent_type=intent.intent_type,
        source_host=intent.source_host,
        destination_host=intent.destination_host,
        bandwidth_mbps=intent.bandwidth_mbps,
        max_latency_ms=intent.max_latency_ms,
        description=intent.description,
        policy_allowed=policy_result["allowed"],
        policy_reason=policy_result["reason"],
        controller_success=(
            controller_result["success"] if controller_result else None
        ),
        controller_action=(
            controller_result["action"] if controller_result else None
        ),
        status=status,
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "id": record.id,
        "message": "Intent processed successfully",
        "intent": intent.model_dump(mode="json"),
        "policy": policy_result,
        "controller": controller_result,
        "status": status,
    }


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to the SDN Control Center!",
        "status": "Backend is running",
    }


# Submit a structured intent
@app.post("/intent")
def create_intent(
    intent: NetworkIntent,
    db: Session = Depends(get_db),
):
    result = process_intent(intent, db)

    if not result["policy"]["allowed"]:
        raise HTTPException(
            status_code=403,
            detail=result["policy"]["reason"]
        )

    return result


# Submit a natural-language intent
@app.post("/intents/parse")
def parse_network_intent(
    request: IntentRequest,
    db: Session = Depends(get_db),
):
    try:
        parsed = parse_intent(request.text)
        result = process_intent(parsed, db)

        if not result["policy"]["allowed"]:
            raise HTTPException(
                status_code=403,
                detail=result["policy"]["reason"]
            )

        return result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


# Retrieve saved intents
@app.get("/intents")
def get_intents(db: Session = Depends(get_db)):

    records = (
        db.query(IntentRecord)
        .order_by(IntentRecord.id.desc())
        .all()
    )

    return [
        {
            "id": record.id,
            "intent_type": record.intent_type,
            "source_host": record.source_host,
            "destination_host": record.destination_host,
            "bandwidth_mbps": record.bandwidth_mbps,
            "max_latency_ms": record.max_latency_ms,
            "description": record.description,
            "policy_allowed": record.policy_allowed,
            "policy_reason": record.policy_reason,
            "controller_success": record.controller_success,
            "controller_action": record.controller_action,
            "status": record.status,
        }
        for record in records
    ]


# Clear saved intents
@app.delete("/intents")
def clear_intents(db: Session = Depends(get_db)):

    db.query(IntentRecord).delete()
    db.commit()

    return {
        "message": "All intents cleared successfully"
    }
