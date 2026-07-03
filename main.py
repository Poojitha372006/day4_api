from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from pymongo import MongoClient
from bson import ObjectId
from typing import List, Optional
from datetime import datetime

app = FastAPI(
    title="Automated AI Governance: Risk Library API",
    description="Production-grade API component for cataloging and querying enterprise AI system risks.",
    version="1.0.0"
)

# 1. MongoDB Client Initialization
# Assumes a running MongoDB container on the default port 27017
client: MongoClient = MongoClient("mongodb://localhost:27017/")
db = client["governance_db"]
risk_collection = db["risks"]

# 2. Pydantic Models with Type Hints and Field Validation
class RiskBase(BaseModel):
    name: str = Field(..., description="The unique name of the identified risk pattern")
    description: str = Field(..., description="Detailed technical or operational definition of the risk")
    category: str = Field(..., description="Must be one of: business, technical, security, compliance, deployment")
    severity: str = Field(..., description="Must be one of: critical, high, medium, low")
    archetype: str = Field(..., description="The specific system archetype, e.g., RAG, Agentic")
    trust_attribute: str = Field(..., description="The exact trust attribute violated (accuracy, safety, etc.)")

class RiskCreate(RiskBase):
    pass

class RiskResponse(RiskBase):
    id: str
    version: int
    created_at: str

# Helper function to format MongoDB documents into Pydantic models
def format_risk_document(doc: dict) -> dict:
    """Formats raw MongoDB BSON documents into serializable API dictionaries."""
    doc["id"] = str(doc["_id"])
    if isinstance(doc.get("created_at"), datetime):
        doc["created_at"] = doc["created_at"].isoformat()
    return doc

# 3. API Route Endpoints with Explicit Docstrings

@app.post("/risks", response_model=RiskResponse, status_code=status.HTTP_201_CREATED)
def create_risk(risk: RiskCreate) -> dict:
    """
    Registers a new risk signature into the global database.
    Appends version controls and internal timestamps automatically.
    """
    new_risk_dict = risk.model_dump()
    new_risk_dict["version"] = 1
    new_risk_dict["created_at"] = datetime.utcnow()
    
    result = risk_collection.insert_one(new_risk_dict)
    inserted_doc = risk_collection.find_one({"_id": result.inserted_id})
    
    if not inserted_doc:
        raise HTTPException(status_code=500, detail="Database insertion error occurred.")
        
    return format_risk_document(inserted_doc)

@app.get("/risks", response_model=List[RiskResponse])
def list_and_search_risks(
    archetype: Optional[str] = None, 
    severity: Optional[str] = None
) -> List[dict]:
    """
    Retrieves all registered risks. Optional parameters allow granular filtering 
    by system archetype architecture and severity levels.
    """
    query_filter = {}
    if archetype:
        query_filter["archetype"] = archetype
    if severity:
        query_filter["severity"] = severity
        
    cursor = risk_collection.find(query_filter)
    return [format_risk_document(doc) for doc in cursor]

@app.get("/risks/{risk_id}", response_model=RiskResponse)
def get_single_risk(risk_id: str) -> dict:
    """
    Retrieves a single distinct risk record by its database Hex string ID.
    Raises a 404 error if no matching record is found.
    """
    if not ObjectId.is_valid(risk_id):
        raise HTTPException(status_code=400, detail="Provided ID format is invalid.")
        
    doc = risk_collection.find_one({"_id": ObjectId(risk_id)})
    if not doc:
        raise HTTPException(status_code=404, detail=f"Risk signature with ID {risk_id} not found.")
        
    return format_risk_document(doc)