from fastapi import APIRouter, HTTPException
from app.models.schemas import ReportRequest, ReportResponse
from app.services.ai_service import ai_service
from app.config import db
from bson import ObjectId
from datetime import datetime
import json


router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post("/generate")
async def generate_report(request: ReportRequest):
    if not request.incident_ids:
        raise HTTPException(400, "At least one incident ID is required")
    incidents = []
    for iid in request.incident_ids:
        if not ObjectId.is_valid(iid):
            raise HTTPException(400, f"Invalid incident ID: {iid}")
        doc = await db.incidents.find_one({"_id": ObjectId(iid)})
        if not doc:
            raise HTTPException(404, f"Incident {iid} not found")
        incidents.append({
            "id": str(doc["_id"]),
            "severity": doc["severity"],
            "description": doc["description"],
            "risk_score": doc["risk_score"],
            "threat_type": doc["threat_type"],
            "source_ip": doc.get("source_ip"),
            "status": doc.get("status", "open"),
            "created_at": doc["created_at"].isoformat() if isinstance(doc["created_at"], datetime) else str(doc["created_at"]),
            "recommendations": doc.get("recommendations", []),
            "timeline": doc.get("timeline", []),
        })
    raw = ai_service.generate_report(incidents, request.title)
    try:
        report_data = json.loads(raw)
    except Exception:
        report_data = {"raw_report": raw}
    response = ReportResponse(
        title=request.title,
        executive_summary=report_data.get("executive_summary", "N/A"),
        threat_analysis=report_data.get("threat_analysis", "N/A"),
        timeline=report_data.get("timeline", []),
        indicators_of_compromise=report_data.get("indicators_of_compromise", []),
        recommendations=report_data.get("recommendations", []),
        risk_assessment=report_data.get("risk_assessment", "N/A"),
        generated_at=datetime.utcnow(),
    )
    return response


@router.get("/{incident_id}")
async def get_incident_report(incident_id: str):
    if not ObjectId.is_valid(incident_id):
        raise HTTPException(400, "Invalid incident ID")
    doc = await db.incidents.find_one({"_id": ObjectId(incident_id)})
    if not doc:
        raise HTTPException(404, "Incident not found")
    return {
        "incident_id": incident_id,
        "threat_type": doc["threat_type"],
        "severity": doc["severity"],
        "risk_score": doc["risk_score"],
        "description": doc["description"],
        "timeline": doc.get("timeline", []),
        "indicators_of_compromise": doc.get("related_ips", []),
        "recommendations": doc.get("recommendations", []),
        "ai_analysis": doc.get("ai_analysis"),
        "status": doc.get("status", "open"),
        "generated_at": datetime.utcnow().isoformat(),
    }


@router.get("/export/{incident_id}")
async def export_report(incident_id: str, format: str = "json"):
    if not ObjectId.is_valid(incident_id):
        raise HTTPException(400, "Invalid incident ID")
    doc = await db.incidents.find_one({"_id": ObjectId(incident_id)})
    if not doc:
        raise HTTPException(404, "Incident not found")
    report = {
        "incident_id": incident_id,
        "threat_type": doc["threat_type"],
        "severity": doc["severity"],
        "risk_score": doc["risk_score"],
        "description": doc["description"],
        "timeline": doc.get("timeline", []),
        "indicators_of_compromise": doc.get("related_ips", []),
        "recommendations": doc.get("recommendations", []),
        "ai_analysis": doc.get("ai_analysis"),
        "status": doc.get("status", "open"),
        "generated_at": datetime.utcnow().isoformat(),
    }
    if format == "json":
        return report
    raise HTTPException(400, "Unsupported format. Use 'json'.")
