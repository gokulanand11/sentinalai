"""
Sentinel AI - Seed data script
Run: python seed.py
Prerequisites: MongoDB running locally
"""
import asyncio
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()


SAMPLE_LOGS = """\
2024-11-15T08:12:01 failed password for invalid user admin from 192.168.1.100 port 52341 ssh2
2024-11-15T08:12:02 failed password for invalid user root from 192.168.1.100 port 52342 ssh2
2024-11-15T08:12:03 failed password for invalid user guest from 192.168.1.100 port 52343 ssh2
2024-11-15T08:12:04 failed password for invalid user test from 192.168.1.100 port 52344 ssh2
2024-11-15T08:12:05 failed password for invalid user user from 192.168.1.100 port 52345 ssh2
2024-11-15T08:12:06 failed password for invalid user oracle from 192.168.1.100 port 52346 ssh2
2024-11-15T08:15:00 sudo:  pam_unix(sudo:session): session opened for user root by jdoe(uid=1001)
2024-11-15T08:15:30 accepted password for jdoe from 10.0.0.5 port 50902 ssh2
2024-11-15T08:20:00 privilege escalation detected: uid=1001 attempted to gain root privileges via setuid binary
2024-11-15T08:25:00 user alice: access denied for /etc/shadow
2024-11-15T08:30:00 user bob: access denied for /var/log/auth.log
2024-11-15T09:00:00 failed password for invalid user admin from 45.33.32.156 port 39421 ssh2
2024-11-15T09:00:02 failed password for invalid user root from 45.33.32.156 port 39422 ssh2
2024-11-15T09:00:04 failed password for invalid user test from 45.33.32.156 port 39423 ssh2
2024-11-15T09:00:06 failed password for invalid user guest from 45.33.32.156 port 39424 ssh2
2024-11-15T09:00:08 failed password for invalid user user from 45.33.32.156 port 39425 ssh2
2024-11-15T09:00:10 connection from 45.33.32.156 closed
2024-11-15T09:10:00 su: pam_unix(su:session): session opened for user root by charlie(uid=1003)
2024-11-15T09:15:00 user dave: access denied for /admin/dashboard
2024-11-15T09:20:00 192.168.1.50 - - [15/Nov/2024:09:20:00] "GET /admin HTTP/1.1" 403 210
2024-11-15T09:25:00 192.168.1.50 - - [15/Nov/2024:09:25:00] "GET /admin/users HTTP/1.1" 403 210
2024-11-15T09:30:00 192.168.1.50 - - [15/Nov/2024:09:30:00] "POST /admin/config HTTP/1.1" 403 210
2024-11-15T09:35:00 user eve: unauthorized access attempt to /api/v1/settings
2024-11-15T09:40:00 user mallory: permission denied for /root/.ssh/id_rsa
"""


SAMPLE_LOGS_2 = """\
2024-11-15T10:00:01 INFO: User jdoe logged in from 10.0.0.5 successfully
2024-11-15T10:05:00 INFO: User asmith logged in from 10.0.0.10 successfully
2024-11-15T10:10:00 WARNING: Multiple login attempts detected from 192.168.1.200
2024-11-15T10:15:00 ERROR: Authentication failed for user admin from 192.168.1.200
2024-11-15T10:15:01 ERROR: Authentication failed for user admin from 192.168.1.200
2024-11-15T10:15:02 ERROR: Authentication failed for user admin from 192.168.1.200
2024-11-15T10:15:03 ERROR: Authentication failed for user admin from 192.168.1.200
2024-11-15T10:15:04 ERROR: Authentication failed for user admin from 192.168.1.200
2024-11-15T10:15:05 ERROR: Authentication failed for user admin from 192.168.1.200
2024-11-15T10:15:06 ERROR: Authentication failed for user admin from 192.168.1.200
2024-11-15T10:20:00 WARNING: Account jdoe locked after multiple failed login attempts
2024-11-15T10:25:00 INFO: User asmith accessed /dashboard successfully
2024-11-15T10:30:00 ERROR: User bwilson attempted to access /admin panel - unauthorized
2024-11-15T10:35:00 ERROR: User bwilson attempted to access /admin/users - unauthorized
2024-11-15T10:40:00 CRITICAL: User bwilson attempted privilege escalation via sudo
"""


async def seed_data():
    mongo_url = os.getenv("MONGO_URL", "mongodb://localhost:27017")
    db_name = os.getenv("MONGO_DB", "sentinel_ai")
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]

    await db.users.delete_many({})
    await db.logs.delete_many({})
    await db.incidents.delete_many({})

    users = [
        {"name": "Admin User", "email": "admin@sentinel.ai", "password": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.7IqzJrxQi4eFiK", "role": "admin", "created_at": datetime.utcnow() - timedelta(days=30)},
        {"name": "Security Analyst", "email": "analyst@sentinel.ai", "password": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.7IqzJrxQi4eFiK", "role": "security_analyst", "created_at": datetime.utcnow() - timedelta(days=15)},
    ]
    await db.users.insert_many(users)

    logs = [
        {
            "filename": "auth.log",
            "content": SAMPLE_LOGS,
            "file_type": "log",
            "line_count": len(SAMPLE_LOGS.splitlines()),
            "file_size": len(SAMPLE_LOGS),
            "uploaded_at": datetime.utcnow() - timedelta(hours=2),
        },
        {
            "filename": "access.log",
            "content": SAMPLE_LOGS_2,
            "file_type": "log",
            "line_count": len(SAMPLE_LOGS_2.splitlines()),
            "file_size": len(SAMPLE_LOGS_2),
            "uploaded_at": datetime.utcnow() - timedelta(hours=1),
        },
    ]
    log_results = await db.logs.insert_many(logs)

    from app.services.threat_detector import ThreatDetector
    for i, log in enumerate(logs):
        detector = ThreatDetector(log["content"])
        threats = detector.run_all_detections()
        log_id = str(log_results.inserted_ids[i])
        for t in threats:
            t["log_id"] = log_id
            await db.incidents.insert_one(t)

    client.close()
    print("Seed data inserted successfully!")
    print("Users created: admin@sentinel.ai / Admin@123  analyst@sentinel.ai / Admin@123")


if __name__ == "__main__":
    asyncio.run(seed_data())
