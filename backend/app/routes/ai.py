from fastapi import APIRouter, HTTPException
from app.models.schemas import AIAnalysisRequest, AIAnalysisResponse, AIChatRequest, AIChatResponse
from app.services.ai_service import ai_service
from app.services.threat_detector import ThreatDetector

router = APIRouter(prefix="/ai", tags=["AI"])


@router.post("/analyze")
async def analyze_logs(request: AIAnalysisRequest):
    if not request.log_content.strip():
        raise HTTPException(400, "Log content is required")
    result = ai_service.analyze_logs(request.log_content, request.context)
    return result


@router.post("/analyze/{log_id}")
async def analyze_log_by_id(log_id: str):
    from app.config import db
    from bson import ObjectId
    if not ObjectId.is_valid(log_id):
        raise HTTPException(400, "Invalid log ID")
    doc = await db.logs.find_one({"_id": ObjectId(log_id)})
    if not doc:
        raise HTTPException(404, "Log not found")
    result = ai_service.analyze_logs(doc["content"], f"Log file: {doc['filename']}")
    from datetime import datetime
    await db.incidents.update_one(
        {"log_id": log_id},
        {"$set": {"ai_analysis": result.get("summary", ""), "updated_at": datetime.utcnow()}},
    )
    return result


@router.post("/chat", response_model=AIChatResponse)
async def chat(request: AIChatRequest):
    if not request.message.strip():
        raise HTTPException(400, "Message cannot be empty")
    log_content_context = ""
    if request.log_id:
        from app.config import db
        from bson import ObjectId
        if ObjectId.is_valid(request.log_id):
            doc = await db.logs.find_one({"_id": ObjectId(request.log_id)})
            if doc:
                log_content_context = f"\n\nRelevant log file ({doc['filename']}):\n{doc['content'][:5000]}"
    if log_content_context:
        request.message += log_content_context
    response_text = ai_service.chat(request.message, conversation_history=request.conversation_history)
    return {"response": response_text, "sources": [request.log_id] if request.log_id else []}


@router.get("/threats/{log_id}")
async def get_threats(log_id: str):
    from app.config import db
    from bson import ObjectId
    if not ObjectId.is_valid(log_id):
        raise HTTPException(400, "Invalid log ID")
    doc = await db.logs.find_one({"_id": ObjectId(log_id)})
    if not doc:
        raise HTTPException(404, "Log not found")
    detector = ThreatDetector(doc["content"])
    threats = detector.run_all_detections()
    return {"log_id": log_id, "filename": doc["filename"], "threats": threats}
