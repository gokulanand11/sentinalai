import re
import hashlib
from typing import Optional, List, Dict
from collections import defaultdict
from datetime import datetime


class ThreatDetector:
    THRESHOLD_FAILED_LOGINS = 5
    THRESHOLD_TIME_WINDOW = 300

    FAILED_LOGIN_PATTERNS = [
        re.compile(r'failed password', re.IGNORECASE),
        re.compile(r'authentication failure', re.IGNORECASE),
        re.compile(r'invalid password', re.IGNORECASE),
        re.compile(r'login failed', re.IGNORECASE),
        re.compile(r'access denied', re.IGNORECASE),
        re.compile(r'auth fail', re.IGNORECASE),
    ]

    PRIVILEGE_ESCALATION_PATTERNS = [
        re.compile(r'sudo:', re.IGNORECASE),
        re.compile(r'su\s+\[', re.IGNORECASE),
        re.compile(r'privilege', re.IGNORECASE),
        re.compile(r'escalat', re.IGNORECASE),
        re.compile(r'setuid', re.IGNORECASE),
        re.compile(r'root access', re.IGNORECASE),
    ]

    UNAUTHORIZED_PATTERNS = [
        re.compile(r'forbidden', re.IGNORECASE),
        re.compile(r'unauthorized', re.IGNORECASE),
        re.compile(r'not authorized', re.IGNORECASE),
        re.compile(r'permission denied', re.IGNORECASE),
        re.compile(r'access violation', re.IGNORECASE),
    ]

    SUSPICIOUS_IP_PATTERNS = [
        re.compile(r'(?P<ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'),
    ]

    USERNAME_PATTERN = re.compile(r'user\s+\w+|for\s+user\s+\w+|\buser=(\w+)', re.IGNORECASE)

    def __init__(self, log_content: str, source_ip_space: str = "0.0.0.0"):
        self.lines = log_content.strip().split('\n')
        self.failed_logins_by_ip: Dict[str, List[datetime]] = defaultdict(list)
        self.failed_logins_by_user: Dict[str, List[datetime]] = defaultdict(list)
        self.ip_activity: Dict[str, List[dict]] = defaultdict(list)
        self.privilege_events: List[dict] = []
        self.unauthorized_events: List[dict] = []
        self._parse()

    def _parse(self):
        for i, line in enumerate(self.lines):
            line_lower = line.lower()
            timestamp = self._extract_timestamp(line)

            for pattern in self.FAILED_LOGIN_PATTERNS:
                if pattern.search(line):
                    ips = re.findall(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', line)
                    ip = ips[0] if ips else "unknown"
                    users = self._extract_users(line)
                    user = users[0] if users else "unknown"
                    event = {"line": line, "timestamp": timestamp, "ip": ip, "user": user}
                    self.failed_logins_by_ip[ip].append(datetime.utcnow())
                    self.failed_logins_by_user[user].append(datetime.utcnow())
                    self.ip_activity[ip].append(event)
                    break

            for pattern in self.PRIVILEGE_ESCALATION_PATTERNS:
                if pattern.search(line):
                    self.privilege_events.append({
                        "line": line, "timestamp": timestamp,
                        "ip": self._extract_ip(line) or "unknown",
                        "user": self._extract_users(line)[0] if self._extract_users(line) else "unknown",
                    })
                    break

            for pattern in self.UNAUTHORIZED_PATTERNS:
                if pattern.search(line):
                    self.unauthorized_events.append({
                        "line": line, "timestamp": timestamp,
                        "ip": self._extract_ip(line) or "unknown",
                        "user": self._extract_users(line)[0] if self._extract_users(line) else "unknown",
                    })
                    break

    def _extract_timestamp(self, line: str) -> str:
        iso_match = re.search(r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}', line)
        if iso_match:
            return iso_match.group()
        ts_match = re.search(r'[A-Z][a-z]{2}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}', line)
        if ts_match:
            return ts_match.group()
        return datetime.utcnow().isoformat()

    def _extract_ip(self, line: str) -> Optional[str]:
        matches = re.findall(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', line)
        return matches[0] if matches else None

    def _extract_users(self, line: str) -> List[str]:
        users: List[str] = []
        for m in self.USERNAME_PATTERN.finditer(line):
            val = m.group().strip()
            val = re.sub(r'^(user\s+|for\s+user\s+|=)', '', val, flags=re.IGNORECASE).strip()
            if val:
                users.append(val)
        return users

    def detect_brute_force(self) -> List[dict]:
        findings = []
        for ip, timestamps in self.failed_logins_by_ip.items():
            if len(timestamps) >= self.THRESHOLD_FAILED_LOGINS:
                times_sorted = sorted(timestamps)
                span = (times_sorted[-1] - times_sorted[0]).total_seconds()
                confidence = min(100, int((len(timestamps) * 10) + (span / 60)))
                findings.append({
                    "threat_name": f"Brute Force Attack Detected from {ip}",
                    "risk_score": confidence,
                    "severity": "critical" if confidence >= 80 else "high",
                    "description": (
                        f"IP {ip} has {len(timestamps)} failed login attempts within "
                        f"{int(span)} seconds ({len(timestamps)} attempts). "
                        "This strongly indicates a brute-force or credential-stuffing attack."
                    ),
                    "evidence": [
                        f"{len(timestamps)} failed authentication attempts",
                        f"Source IP: {ip}",
                        f"Attack window: {times_sorted[0].isoformat()} to {times_sorted[-1].isoformat()}",
                    ],
                    "timeline": [
                        {"time": t.isoformat(), "event": f"Failed login from {ip}", "severity": "high"}
                        for t in times_sorted
                    ],
                    "recommendations": [
                        f"Immediately block IP {ip} at the firewall or IDS level",
                        "Enable account lockout after N failed attempts",
                        "Implement CAPTCHA on login forms",
                        "Monitor for successful login from the same IP",
                        "Review and notify affected accounts",
                    ],
                    "related_ips": [ip],
                })
        return findings

    def detect_suspicious_ips(self) -> List[dict]:
        findings = []
        for ip, activity in self.ip_activity.items():
            if len(activity) >= 3 and ip != "unknown":
                unique_ips = list({a["ip"] for a in activity})
                findings.append({
                    "threat_name": f"Suspicious Activity from {ip}",
                    "risk_score": min(100, len(activity) * 15),
                    "severity": "high" if len(activity) >= 10 else "medium",
                    "description": (
                        f"IP {ip} exhibited {len(activity)} suspicious events in the analyzed log. "
                        f"This could indicate scanning or reconnaissance activity."
                    ),
                    "evidence": [
                        f"{len(activity)} failed/rejected events",
                        f"Source IP: {ip}",
                    ] + [a["line"] for a in activity[:5]],
                    "timeline": [
                        {"time": a.get("timestamp", "unknown"), "event": a["line"], "severity": "medium"}
                        for a in activity[:10]
                    ],
                    "recommendations": [
                        f"Investigate IP {ip} in threat intelligence feeds",
                        "Correlate with SIEM across other systems",
                        "Consider temporary IP rate-limiting",
                    ],
                    "related_ips": unique_ips,
                })
        return findings

    def detect_privilege_escalation(self) -> List[dict]:
        if not self.privilege_events:
            return []
        users = list({e["user"] for e in self.privilege_events})
        ips = list({e["ip"] for e in self.privilege_events})
        return [{
            "threat_name": "Privilege Escalation Activity Detected",
            "risk_score": 85,
            "severity": "critical",
            "description": (
                f"Detected {len(self.privilege_events)} privilege-related events "
                f"from users {', '.join(users)} and IPs {', '.join(ips)}. "
                "This may indicate unauthorized access attempts to sensitive resources."
            ),
            "evidence": [e["line"] for e in self.privilege_events[:10]],
            "timeline": [
                {
                    "time": e.get("timestamp", "unknown"),
                    "event": e["line"],
                    "severity": "critical",
                }
                for e in self.privilege_events[:10]
            ],
            "recommendations": [
                "Immediately investigate affected user accounts",
                "Check for successful privilege changes",
                "Review audit logs for related activity",
                "Rotate credentials for compromised accounts",
            ],
            "related_ips": ips,
        }]

    def detect_unauthorized_access(self) -> List[dict]:
        if not self.unauthorized_events:
            return []
        return [{
            "threat_name": "Unauthorized Access Attempts Detected",
            "risk_score": 70,
            "severity": "high",
            "description": (
                f"Detected {len(self.unauthorized_events)} unauthorized access attempts. "
                "These requests were rejected by the server."
            ),
            "evidence": [e["line"] for e in self.unauthorized_events[:10]],
            "timeline": [
                {
                    "time": e.get("timestamp", "unknown"),
                    "event": e["line"],
                    "severity": "high",
                }
                for e in self.unauthorized_events[:10]
            ],
            "recommendations": [
                "Review access control policies",
                "Audit user permissions",
                "Enable detailed access logging",
            ],
            "related_ips": list({e["ip"] for e in self.unauthorized_events}),
        }]

    def run_all_detections(self) -> List[dict]:
        return (
            self.detect_brute_force()
            + self.detect_privilege_escalation()
            + self.detect_unauthorized_access()
            + self.detect_suspicious_ips()
        )
