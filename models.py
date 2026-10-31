
from sqlalchemy import Column, Integer, String, Float
from database import Base


class IntentRecord(Base):
    __tablename__ = "intents"

    id = Column(Integer, primary_key=True, index=True)

    intent_type = Column(String, nullable=False)
    source_host = Column(String, nullable=False)
    destination_host = Column(String, nullable=False)

    bandwidth_mbps = Column(Float, nullable=True)
    max_latency_ms = Column(Float, nullable=True)
    description = Column(String, nullable=True)
