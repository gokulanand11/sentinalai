"""
Report generation service.
"""
import json
from typing import Optional, Dict, Any
from datetime import datetime, timezone
from app.models import IncidentModel
from app.schemas import IncidentReport


class ReportService:
    """Report generation business logic."""
    
    @staticmethod
    def generate_incident_report(incident_id: str) -> dict:
        """Generate comprehensive incident report."""
        incident = IncidentModel.get_by_id(incident_id)
        if not incident:
            return None
        
        report = {
            "incident_id": incident_id,
            "executive_summary": ReportService._generate_executive_summary(incident),
            "threat_analysis": ReportService._generate_threat_analysis(incident),
            "timeline": incident.get("timeline", []),
            "indicators_of_compromise": ReportService._extract_iocs(incident),
            "recommendations": incident.get("recommendations", []),
            "risk_assessment": ReportService._generate_risk_assessment(incident),
            "generated_at": datetime.now(timezone.utc).isoformat()
        }
        
        return report
    
    @staticmethod
    def _generate_executive_summary(incident: dict) -> str:
        """Generate executive summary."""
        severity = incident.get("severity", "unknown").upper()
        risk_score = incident.get("risk_score", 0)
        
        return f"""
EXECUTIVE SUMMARY

Incident Severity: {severity}
Risk Score: {risk_score}/100
Incident Description: {incident.get('description', 'Security incident detected')}

An incident has been detected requiring immediate attention. This report contains detailed analysis and recommendations.
"""
    
    @staticmethod
    def _generate_threat_analysis(incident: dict) -> str:
        """Generate threat analysis."""
        iocs = ReportService._extract_iocs(incident)
        
        analysis = f"""
THREAT ANALYSIS

Event Type: {incident.get('event_type', 'Unknown')}
Source IP: {incident.get('source_ip', 'Unknown')}
Affected Account: {incident.get('user_account', 'Unknown')}

Indicators of Compromise (IOCs):
"""
        for ioc in iocs:
            analysis += f"- {ioc}\n"
        
        analysis += f"""
Risk Assessment: The detected activity indicates a {incident.get('severity', 'unknown')}-severity threat.
Additional investigation is recommended to determine the full scope of the incident.
"""
        return analysis
    
    @staticmethod
    def _extract_iocs(incident: dict) -> list:
        """Extract indicators of compromise."""
        iocs = []
        
        if incident.get("source_ip"):
            iocs.append(f"IP Address: {incident['source_ip']}")
        
        if incident.get("user_account"):
            iocs.append(f"User Account: {incident['user_account']}")
        
        if incident.get("event_type"):
            iocs.append(f"Event Type: {incident['event_type']}")
        
        return iocs
    
    @staticmethod
    def _generate_risk_assessment(incident: dict) -> str:
        """Generate risk assessment."""
        risk_score = incident.get("risk_score", 0)
        severity = incident.get("severity", "unknown")
        
        if risk_score >= 80:
            risk_level = "CRITICAL"
            action = "Immediate action required"
        elif risk_score >= 60:
            risk_level = "HIGH"
            action = "Urgent action required"
        elif risk_score >= 40:
            risk_level = "MEDIUM"
            action = "Prompt investigation required"
        else:
            risk_level = "LOW"
            action = "Monitor closely"
        
        return f"""
RISK ASSESSMENT

Risk Level: {risk_level}
Risk Score: {risk_score}/100
Action Required: {action}

This incident has been categorized as {severity} severity based on the detected indicators and behavior patterns.
"""
    
    @staticmethod
    def export_to_json(report: dict) -> str:
        """Export report as JSON."""
        return json.dumps(report, indent=2, default=str)
    
    @staticmethod
    def export_to_pdf(report: dict) -> bytes:
        """Export report as PDF."""
        try:
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
            from reportlab.lib import colors
            from io import BytesIO
            
            # Create PDF document
            pdf_buffer = BytesIO()
            doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
            elements = []
            styles = getSampleStyleSheet()
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#DC3545'),
                spaceAfter=30
            )
            elements.append(Paragraph("SECURITY INCIDENT REPORT", title_style))
            elements.append(Spacer(1, 0.2*inch))
            
            # Executive Summary
            elements.append(Paragraph("EXECUTIVE SUMMARY", styles['Heading2']))
            elements.append(Paragraph(report.get('executive_summary', ''), styles['BodyText']))
            elements.append(Spacer(1, 0.2*inch))
            
            # Threat Analysis
            elements.append(Paragraph("THREAT ANALYSIS", styles['Heading2']))
            elements.append(Paragraph(report.get('threat_analysis', ''), styles['BodyText']))
            elements.append(Spacer(1, 0.2*inch))
            
            # Recommendations
            elements.append(Paragraph("RECOMMENDATIONS", styles['Heading2']))
            for rec in report.get('recommendations', []):
                elements.append(Paragraph(f"• {rec}", styles['BodyText']))
            elements.append(Spacer(1, 0.2*inch))
            
            # Risk Assessment
            elements.append(Paragraph("RISK ASSESSMENT", styles['Heading2']))
            elements.append(Paragraph(report.get('risk_assessment', ''), styles['BodyText']))
            
            # Build PDF
            doc.build(elements)
            pdf_buffer.seek(0)
            return pdf_buffer.getvalue()
        
        except ImportError:
            # Fallback if reportlab not available
            return json.dumps(report, indent=2, default=str).encode('utf-8')
