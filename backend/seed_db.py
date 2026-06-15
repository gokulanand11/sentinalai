"""
Database seeding script for development.
Run with: python seed_db.py
"""
from app.core.database import get_database
from app.core.security import hash_password
from datetime import datetime, timezone, timedelta
import json


def seed_database():
    """Seed database with sample data."""
    db = get_database()
    
    # Clear existing data
    db.users.delete_many({})
    db.logs.delete_many({})
    db.incidents.delete_many({})
    
    # Create sample users
    users = [
        {
            "name": "Admin User",
            "email": "admin@sentinel.ai",
            "password": hash_password("admin123"),
            "role": "admin",
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "name": "Security Analyst",
            "email": "analyst@sentinel.ai",
            "password": hash_password("analyst123"),
            "role": "analyst",
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        }
    ]
    
    result_users = db.users.insert_many(users)
    user_id = str(result_users.inserted_ids[0])
    analyst_id = str(result_users.inserted_ids[1])
    
    print(f"✓ Created {len(users)} sample users")
    
    # Create sample logs
    sample_log_content = """
2024-01-15 10:23:45 [WARN] Failed login attempt for user admin@company.com
2024-01-15 10:24:12 [WARN] Failed login attempt for user admin@company.com
2024-01-15 10:24:45 [WARN] Failed login attempt for user admin@company.com
2024-01-15 10:25:10 [WARN] Failed login attempt for user admin@company.com
2024-01-15 10:25:43 [WARN] Failed login attempt for user admin@company.com
2024-01-15 10:26:15 [ERROR] Account locked due to multiple failed login attempts
2024-01-15 10:27:00 [INFO] Connection from IP 192.168.1.100
2024-01-15 10:27:45 [WARN] Unauthorized access attempt to /admin/settings
2024-01-15 10:28:20 [CRITICAL] Privilege escalation attempt detected for user analyst
2024-01-15 10:29:00 [ERROR] Suspicious sudo command: sudo cat /etc/shadow
    """
    
    logs = [
        {
            "user_id": analyst_id,
            "filename": "auth_logs_2024_01_15.log",
            "content": sample_log_content,
            "event_type": "suspicious_activity",
            "uploaded_at": datetime.now(timezone.utc),
            "analyzed": True
        },
        {
            "user_id": analyst_id,
            "filename": "system_events.log",
            "content": "System log sample content...",
            "event_type": "other",
            "uploaded_at": datetime.now(timezone.utc) - timedelta(hours=2),
            "analyzed": False
        }
    ]
    
    result_logs = db.logs.insert_many(logs)
    log_id = str(result_logs.inserted_ids[0])
    
    print(f"✓ Created {len(logs)} sample logs")
    
    # Create sample incidents
    incidents = [
        {
            "user_id": analyst_id,
            "log_id": log_id,
            "severity": "critical",
            "description": "Multiple Failed Login Attempts - Possible brute force attack detected",
            "risk_score": 95,
            "event_type": "brute_force",
            "source_ip": "192.168.1.100",
            "user_account": "admin@company.com",
            "timeline": [
                {
                    "timestamp": datetime.now(timezone.utc) - timedelta(minutes=5),
                    "event": "First failed login attempt",
                    "severity": "low"
                },
                {
                    "timestamp": datetime.now(timezone.utc) - timedelta(minutes=3),
                    "event": "Multiple failed attempts detected",
                    "severity": "high"
                },
                {
                    "timestamp": datetime.now(timezone.utc) - timedelta(minutes=1),
                    "event": "Account locked",
                    "severity": "critical"
                }
            ],
            "recommendations": [
                "Block IP 192.168.1.100 immediately",
                "Enable Multi-Factor Authentication",
                "Review account access logs",
                "Consider account suspension pending investigation"
            ],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "user_id": analyst_id,
            "log_id": log_id,
            "severity": "critical",
            "description": "Privilege Escalation Indicator - Unauthorized elevation attempt detected",
            "risk_score": 85,
            "event_type": "privilege_escalation",
            "source_ip": "192.168.1.100",
            "user_account": "analyst",
            "timeline": [
                {
                    "timestamp": datetime.now(timezone.utc),
                    "event": "Privilege escalation attempt detected",
                    "severity": "critical"
                }
            ],
            "recommendations": [
                "Immediately investigate administrative activities",
                "Verify all privilege elevation logs",
                "Check for unauthorized privilege changes"
            ],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        }
    ]
    
    result_incidents = db.incidents.insert_many(incidents)
    
    print(f"✓ Created {len(incidents)} sample incidents")
    
    print("\n✓ Database seeding completed successfully!")
    print(f"\nSample Credentials:")
    print(f"  Admin: admin@sentinel.ai / admin123")
    print(f"  Analyst: analyst@sentinel.ai / analyst123")


if __name__ == "__main__":
    try:
        seed_database()
    except Exception as e:
        print(f"✗ Seeding failed: {e}")
