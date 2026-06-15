import re
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from typing import Optional, List
from app.models.schemas import LogResponse, IncidentResponse, ThreatDetection
from app.services.threat_detector import ThreatDetector
from app.services.ai_service import ai_service

router = APIRouter(prefix="/logs", tags=["Logs"])


@router.post("/upload")
async def upload_log(file: UploadFile = File(...)):
    allowed = {".log", ".txt", ".csv", ".json"}
    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in allowed:
        raise HTTPException(400, f"File type {ext} not allowed. Allowed: {allowed}")
    content = (await file.read()).decode("utf-8", errors="ignore")
    from datetime import datetime
    from app.config import db
    log_doc = {
        "filename": file.filename,
        "content": content,
        "file_type": ext.lstrip("."),
        "line_count": len(content.splitlines()),
        "file_size": len(content),
        "uploaded_by": None,
        "uploaded_at": datetime.utcnow(),
    }
    result = await db.logs.insert_one(log_doc)
    log_doc["_id"] = result.inserted_id
    threats = ThreatDetector(content).run_all_detections()
    for t in threats:
        t["log_id"] = str(log_doc["_id"])
        await db.incidents.insert_one(t)
    return {
        "id": str(log_doc["_id"]),
        "filename": file.filename,
        "line_count": log_doc["line_count"],
        "threats_detected": len(threats),
        "message": "Log uploaded and analyzed successfully",
    }


@router.get("/list", response_model=List[LogResponse])
async def list_logs(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0)):
    from app.config import db
    cursor = db.logs.find({}).sort("uploaded_at", -1).skip(offset).limit(limit)
    results = []
    async for doc in cursor:
        results.append(LogResponse(
            id=str(doc["_id"]),
            filename=doc["filename"],
            content=doc["content"],
            file_type=doc.get("file_type", "plain"),
            uploaded_by=doc.get("uploaded_by"),
            uploaded_at=doc["uploaded_at"],
            file_size=doc.get("file_size", 0),
            line_count=doc.get("line_count", 0),
        ))
    return results


@router.get("/search")
async def search_logs(
    q: str = Query("", min_length=1),
    file_type: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    from app.config import db
    filter_dict: dict = {}
    if file_type:
        filter_dict["file_type"] = file_type
    if q:
        filter_dict["content"] = {"$regex": re.escape(q), "$options": "i"}
    cursor = db.logs.find(filter_dict).sort("uploaded_at", -1).skip(offset).limit(limit)
    results = []
    async for doc in cursor:
        results.append(LogResponse(
            id=str(doc["_id"]),
            filename=doc["filename"],
            content=doc["content"],
            file_type=doc.get("file_type", "plain"),
            uploaded_by=doc.get("uploaded_by"),
            uploaded_at=doc["uploaded_at"],
            file_size=doc.get("file_size", 0),
            line_count=doc.get("line_count", 0),
        ))
    return results


@router.get("/{log_id}", response_model=LogResponse)
async def get_log(log_id: str):
    from app.config import db
    from bson import ObjectId
    if not ObjectId.is_valid(log_id):
        raise HTTPException(400, "Invalid log ID")
    doc = await db.logs.find_one({"_id": ObjectId(log_id)})
    if not doc:
        raise HTTPException(404, "Log not found")
    return LogResponse(
        id=str(doc["_id"]),
        filename=doc["filename"],
        content=doc["content"],
        file_type=doc.get("file_type", "plain"),
        uploaded_by=doc.get("uploaded_by"),
        uploaded_at=doc["uploaded_at"],
        file_size=doc.get("file_size", 0),
        line_count=doc.get("line_count", 0),
    )


@router.delete("/{log_id}")
async def delete_log(log_id: str):
    from app.config import db
    from bson import ObjectId
    if not ObjectId.is_valid(log_id):
        raise HTTPException(400, "Invalid log ID")
    result = await db.logs.delete_one({"_id": ObjectId(log_id)})
    if result.deleted_count == 0:
        raise HTTPException(404, "Log not found")
    return {"message": "Log deleted successfully"}
