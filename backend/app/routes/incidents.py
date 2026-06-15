from fastapi import APIRouter, Query, HTTPException
from typing import Optional, List
from app.config import db
from bson import ObjectId
from app.models.schemas import IncidentResponse

router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.get("/list", response_model=List[IncidentResponse])
async def list_incidents(
    severity: Optional[str] = None,
    min_risk: float = Query(0.0, ge=0, le=100),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    filter_dict = {"risk_score": {"$gte": min_risk}}
    if severity:
        filter_dict["severity"] = severity
    cursor = db.incidents.find(filter_dict).sort("risk_score", -1).skip(offset).limit(limit)
    results = []
    async for doc in cursor:
        results.append(IncidentResponse(
            id=str(doc["_id"]),
            severity=doc["severity"],
            description=doc["description"],
            risk_score=doc["risk_score"],
            threat_type=doc["threat_type"],
            source_ip=doc.get("source_ip"),
            log_id=str(doc["log_id"]) if doc.get("log_id") else None,
            timeline=doc.get("timeline", []),
            recommendations=doc.get("recommendations", []),
            ai_analysis=doc.get("ai_analysis"),
            status=doc.get("status", "open"),
            assigned_to=doc.get("assigned_to"),
            created_at=doc["created_at"],
            updated_at=doc["updated_at"],
        ))
    return results


@router.get("/stats")
async def incident_stats():
    pipeline = [
        {
            "$group": {
                "_id": "$severity",
                "count": {"$sum": 1},
                "avg_risk": {"$avg": "$risk_score"},
            }
        }
    ]
    stats = {}
    async for doc in db.incidents.aggregate(pipeline):
        stats[doc["_id"]] = {"count": doc["count"], "avg_risk": round(doc["avg_risk"], 2)}
    total = sum(v["count"] for v in stats.values())
    return {"total_incidents": total, "by_severity": stats}


@router.get("/{incident_id}", response_model=IncidentResponse)
async def get_incident(incident_id: str):
    if not ObjectId.is_valid(incident_id):
        raise HTTPException(400, "Invalid incident ID")
    doc = await db.incidents.find_one({"_id": ObjectId(incident_id)})
    if not doc:
        raise HTTPException(404, "Incident not found")
    return IncidentResponse(
        id=str(doc["_id"]),
        severity=doc["severity"],
        description=doc["description"],
        risk_score=doc["risk_score"],
        threat_type=doc["threat_type"],
        source_ip=doc.get("source_ip"),
        log_id=str(doc["log_id"]) if doc.get("log_id") else None,
        timeline=doc.get("timeline", []),
        recommendations=doc.get("recommendations", []),
        ai_analysis=doc.get("ai_analysis"),
        status=doc.get("status", "open"),
        assigned_to=doc.get("assigned_to"),
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
    )


@router.patch("/{incident_id}/status")
async def update_incident_status(incident_id: str, status: str = Query(..., regex="^(open|investigating|resolved|closed)$")):
    if not ObjectId.is_valid(incident_id):
        raise HTTPException(400, "Invalid incident ID")
    from datetime import datetime
    result = await db.incidents.update_one(
        {"_id": ObjectId(incident_id)},
        {"$set": {"status": status, "updated_at": datetime.utcnow()}},
    )
    if result.matched_count == 0:
        raise HTTPException(404, "Incident not found")
    return {"message": f"Incident status updated to {status}"}
