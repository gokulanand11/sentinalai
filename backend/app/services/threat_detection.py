"""
Threat detection service.
Implements security threat detection algorithms.
"""
import re
from typing import List, Dict, Any
from collections import Counter
from app.schemas import SeverityLevel, EventType


class ThreatDetectionService:
    """Threat detection algorithms."""
    
    # Patterns for detecting various threats
    FAILED_LOGIN_PATTERN = re.compile(
        r'(failed|denied|invalid|auth.*fail|login.*fail)',
        re.IGNORECASE
    )
    
    BRUTE_FORCE_THRESHOLD = 5  # Number of failed attempts
    BRUTE_FORCE_TIME_WINDOW = 300  # seconds
    
    @staticmethod
    def analyze_log(log_content: str, log_data: dict = None) -> List[Dict[str, Any]]:
        """Analyze log for threats."""
        threats = []
        lines = log_content.split('\n')
        
        # Detect multiple failed login attempts
        failed_logins = ThreatDetectionService._detect_failed_logins(lines)
        if failed_logins:
            threats.extend(failed_logins)
        
        # Detect brute force patterns
        brute_force = ThreatDetectionService._detect_brute_force(lines)
        if brute_force:
            threats.append(brute_force)
        
        # Detect suspicious IP activity
        suspicious_ips = ThreatDetectionService._detect_suspicious_ips(lines)
        if suspicious_ips:
            threats.extend(suspicious_ips)
        
        # Detect unauthorized access
        unauthorized = ThreatDetectionService._detect_unauthorized_access(lines)
        if unauthorized:
            threats.extend(unauthorized)
        
        # Detect privilege escalation
        priv_esc = ThreatDetectionService._detect_privilege_escalation(lines)
        if priv_esc:
            threats.extend(priv_esc)
        
        return threats
    
    @staticmethod
    def _detect_failed_logins(lines: List[str]) -> List[Dict[str, Any]]:
        """Detect failed login attempts."""
        threats = []
        failed_count = 0
        accounts = {}
        
        for line in lines:
            if ThreatDetectionService.FAILED_LOGIN_PATTERN.search(line):
                failed_count += 1
                
                # Extract account if possible
                email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+', line)
                if email_match:
                    account = email_match.group()
                    accounts[account] = accounts.get(account, 0) + 1
        
        if failed_count >= ThreatDetectionService.BRUTE_FORCE_THRESHOLD:
            top_accounts = sorted(accounts.items(), key=lambda x: x[1], reverse=True)[:3]
            
            for account, count in top_accounts:
                threats.append({
                    "threat_name": "Multiple Failed Login Attempts",
                    "risk_level": SeverityLevel.HIGH,
                    "risk_score": min(count * 10, 90),
                    "evidence": [f"Account {account} has {count} failed login attempts"],
                    "indicators": ["authentication_failure", "account_lockout_risk"],
                    "recommendations": [
                        "Enable Multi-Factor Authentication",
                        "Review access control policies",
                        "Consider implementing rate limiting",
                        "Monitor account for further suspicious activity"
                    ]
                })
        
        return threats
    
    @staticmethod
    def _detect_brute_force(lines: List[str]) -> Dict[str, Any]:
        """Detect brute force attack patterns."""
        failed_attempts = sum(
            1 for line in lines
            if ThreatDetectionService.FAILED_LOGIN_PATTERN.search(line)
        )
        
        if failed_attempts >= ThreatDetectionService.BRUTE_FORCE_THRESHOLD * 2:
            return {
                "threat_name": "Brute Force Attack Pattern",
                "risk_level": SeverityLevel.CRITICAL,
                "risk_score": 95,
                "evidence": [f"Detected {failed_attempts} failed login attempts in short time"],
                "indicators": ["brute_force_attack", "high_failure_rate", "automated_attack"],
                "recommendations": [
                    "Block suspicious IP addresses immediately",
                    "Enable account lockout after failed attempts",
                    "Implement CAPTCHA verification",
                    "Alert security team immediately"
                ]
            }
        
        return None
    
    @staticmethod
    def _detect_suspicious_ips(lines: List[str]) -> List[Dict[str, Any]]:
        """Detect suspicious IP activity."""
        threats = []
        ip_pattern = re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b')
        ip_counts = Counter()
        
        for line in lines:
            ips = ip_pattern.findall(line)
            for ip in ips:
                # Exclude localhost and private IPs for demo
                if not (ip.startswith('127') or ip.startswith('192.168') or ip.startswith('10.')):
                    ip_counts[ip] += 1
        
        # Flag IPs with unusual activity
        for ip, count in ip_counts.most_common(3):
            if count > 10:
                threats.append({
                    "threat_name": "Suspicious IP Activity",
                    "risk_level": SeverityLevel.MEDIUM,
                    "risk_score": 60,
                    "evidence": [f"IP {ip} made {count} connections"],
                    "indicators": ["suspicious_ip", "multiple_connections", "unusual_access_pattern"],
                    "recommendations": [
                        "Review connections from this IP",
                        "Check for data exfiltration",
                        "Verify if IP belongs to known threat actors",
                        "Consider temporary IP block"
                    ]
                })
        
        return threats
    
    @staticmethod
    def _detect_unauthorized_access(lines: List[str]) -> List[Dict[str, Any]]:
        """Detect unauthorized access attempts."""
        threats = []
        unauthorized_pattern = re.compile(
            r'(unauthorized|permission|denied|forbidden|access.*denied)',
            re.IGNORECASE
        )
        
        count = sum(1 for line in lines if unauthorized_pattern.search(line))
        
        if count > 0:
            threats.append({
                "threat_name": "Unauthorized Access Attempts",
                "risk_level": SeverityLevel.HIGH if count > 5 else SeverityLevel.MEDIUM,
                "risk_score": min(count * 8, 80),
                "evidence": [f"Detected {count} unauthorized access attempts"],
                "indicators": ["unauthorized_access", "permission_violation", "security_policy_breach"],
                "recommendations": [
                    "Review access control configuration",
                    "Verify user permissions",
                    "Check for compromised credentials",
                    "Audit recent access logs"
                ]
            })
        
        return threats
    
    @staticmethod
    def _detect_privilege_escalation(lines: List[str]) -> List[Dict[str, Any]]:
        """Detect privilege escalation indicators."""
        threats = []
        priv_esc_pattern = re.compile(
            r'(sudo|elevation|admin|root|privilege|escalat)',
            re.IGNORECASE
        )
        
        suspicious_lines = [line for line in lines if priv_esc_pattern.search(line)]
        
        if len(suspicious_lines) > 2:
            threats.append({
                "threat_name": "Privilege Escalation Indicator",
                "risk_level": SeverityLevel.CRITICAL,
                "risk_score": 85,
                "evidence": [f"Detected {len(suspicious_lines)} privilege escalation indicators"],
                "indicators": ["privilege_escalation", "unauthorized_elevation", "admin_access_abuse"],
                "recommendations": [
                    "Immediately investigate administrative activities",
                    "Check for unauthorized privilege changes",
                    "Review sudo/admin logs in detail",
                    "Verify all administrative account activities",
                    "Consider account suspension pending investigation"
                ]
            })
        
        return threats
