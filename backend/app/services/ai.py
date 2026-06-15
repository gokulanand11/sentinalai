"""
AI analysis and integration service.
"""
import json
from typing import Optional, List, Dict, Any
from app.core.config import get_settings
from app.models import IncidentModel, ChatHistoryModel


class AIService:
    """AI analysis and integration business logic."""
    
    @staticmethod
    def analyze_log_with_ai(log_content: str, threats: List[Dict]) -> dict:
        """Use OpenAI to analyze log and provide insights."""
        settings = get_settings()
        
        # If no API key, return basic analysis
        if not settings.openai_api_key:
            return AIService._generate_local_analysis(log_content, threats)
        
        try:
            import openai
            openai.api_key = settings.openai_api_key
            if settings.openai_base_url != "https://api.openai.com/v1":
                openai.api_base = settings.openai_base_url
            
            # Create analysis prompt
            prompt = AIService._create_analysis_prompt(log_content, threats)
            
            # Call OpenAI
            response = openai.ChatCompletion.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": "You are a cybersecurity expert analyzing security logs."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1500
            )
            
            analysis_text = response.choices[0].message.content
            return AIService._parse_analysis_response(analysis_text, threats)
        
        except Exception as e:
            # Fallback to local analysis
            print(f"AI Service Error: {str(e)}")
            return AIService._generate_local_analysis(log_content, threats)
    
    @staticmethod
    def chat_with_ai(user_id: str, incident_id: Optional[str], message: str) -> str:
        """Chat with AI assistant about incidents."""
        settings = get_settings()
        
        # Get conversation history
        history = []
        if incident_id:
            history = ChatHistoryModel.get_by_incident(incident_id, limit=10)
            incident = IncidentModel.get_by_id(incident_id)
        else:
            incident = None
        
        # Build conversation context
        system_prompt = "You are a helpful cybersecurity assistant analyzing security incidents. Provide clear, actionable advice."
        
        if incident:
            system_prompt += f"\nCurrent Incident: {incident.get('description', '')}\nRisk Score: {incident.get('risk_score', 0)}"
        
        # If no API key, return local response
        if not settings.openai_api_key:
            return AIService._generate_local_chat_response(message, incident)
        
        try:
            import openai
            openai.api_key = settings.openai_api_key
            
            # Build messages
            messages = [{"role": "system", "content": system_prompt}]
            
            # Add history
            for h in history:
                messages.append({"role": h.get("role", "user"), "content": h.get("content", "")})
            
            # Add current message
            messages.append({"role": "user", "content": message})
            
            # Call OpenAI
            response = openai.ChatCompletion.create(
                model=settings.openai_model,
                messages=messages,
                temperature=0.7,
                max_tokens=800
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            print(f"Chat AI Error: {str(e)}")
            return AIService._generate_local_chat_response(message, incident)
    
    @staticmethod
    def _create_analysis_prompt(log_content: str, threats: List[Dict]) -> str:
        """Create prompt for log analysis."""
        threats_summary = json.dumps(threats, indent=2)
        
        return f"""
Analyze the following security log and detected threats. Provide:
1. Summary of findings
2. Severity assessment
3. Recommended immediate actions
4. Long-term recommendations

Log Content (first 1000 chars):
{log_content[:1000]}

Detected Threats:
{threats_summary}

Provide a comprehensive security analysis.
"""
    
    @staticmethod
    def _parse_analysis_response(response_text: str, threats: List[Dict]) -> dict:
        """Parse AI response into structured format."""
        return {
            "summary": response_text[:500],
            "investigation_notes": response_text,
            "recommended_actions": [
                action for threat in threats
                for action in threat.get("recommendations", [])
            ][:5]
        }
    
    @staticmethod
    def _generate_local_analysis(log_content: str, threats: List[Dict]) -> dict:
        """Generate local analysis without AI API."""
        summary = f"Detected {len(threats)} security threat(s) in log analysis. "
        
        if threats:
            critical = sum(1 for t in threats if t.get("risk_level") == "critical")
            high = sum(1 for t in threats if t.get("risk_level") == "high")
            
            if critical > 0:
                summary += f"CRITICAL: {critical} critical issue(s). "
            if high > 0:
                summary += f"HIGH: {high} high severity issue(s). "
        
        summary += "Review recommendations for each threat."
        
        recommendations = []
        for threat in threats:
            recommendations.extend(threat.get("recommendations", []))
        
        return {
            "summary": summary,
            "investigation_notes": f"Local analysis of {len(threats)} detected threat(s)",
            "recommended_actions": list(set(recommendations))[:5]
        }
    
    @staticmethod
    def _generate_local_chat_response(message: str, incident: Optional[dict]) -> str:
        """Generate local chat response without AI API."""
        message_lower = message.lower()
        
        if "suspicious" in message_lower or "threat" in message_lower:
            if incident:
                return f"Based on the current incident, I found: {incident.get('description', 'Suspicious activity detected')}. The risk score is {incident.get('risk_score', 0)}/100. I recommend reviewing the incident timeline and implementing the suggested mitigations."
            else:
                return "I can help you analyze suspicious activity. Please upload logs or select an incident to analyze."
        
        elif "explain" in message_lower or "what" in message_lower:
            if incident:
                return f"This incident involves: {incident.get('description', 'Security threat detected')}. Severity: {incident.get('severity', 'Unknown')}. Risk Score: {incident.get('risk_score', 0)}/100."
            else:
                return "Please select an incident to get detailed explanation."
        
        elif "summary" in message_lower or "today" in message_lower:
            return "To provide a summary, please ensure logs are uploaded and incidents are analyzed."
        
        elif "highest" in message_lower or "critical" in message_lower:
            if incident and incident.get("severity") == "critical":
                return f"The highest risk event is: {incident.get('description', 'Critical threat')} with a risk score of {incident.get('risk_score', 0)}/100."
            else:
                return "No critical incidents found in the current dataset."
        
        else:
            return "I'm here to help analyze security incidents. Ask me about threats, suspicious activities, or recommendations for incident response."
