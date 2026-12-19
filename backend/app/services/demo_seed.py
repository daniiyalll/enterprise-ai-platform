"""Idempotent live-demo seeding.

Only runs when DEMO_PASSWORD is set in the environment. Creates the demo
admin account (if missing) and a handful of sample workflows/decisions
(if the tables are empty), so visitors/teachers see a populated dashboard.
Safe to run on every cold start.
"""
from app.core.config import settings
from app.core.security import hash_password
from app.models.decision import Decision
from app.models.user import User
from app.models.workflow import Workflow

SAMPLE_WORKFLOWS = [
    ("Invoice Approval", "Finance invoices above threshold need manager sign-off", "approved"),
    ("Leave Request", "Employee leave approval chain", "pending"),
    ("Vendor Onboarding", "Compliance and document checks for new vendors", "approved"),
    ("Expense Claim", "Travel and equipment expense reimbursement", "rejected"),
    ("Purchase Order", "Procurement approval for office equipment", "pending"),
    ("Contract Review", "Legal review of client contracts", "approved"),
]

SAMPLE_DECISIONS = [
    ("Approval Agent", "approved", "Amount within policy limit and approver chain complete", 0.94),
    ("Compliance Agent", "approved", "All compliance checks passed", 0.91),
    ("Document Agent", "review_required", "Missing supporting document: tax certificate", 0.72),
    ("Decision Engine", "approved", "Agents agree; low predicted risk", 0.89),
    ("Decision Engine", "rejected", "Budget limit exceeded for this quarter", 0.87),
]


def ensure_demo_data(db):
    if not settings.DEMO_PASSWORD:
        return False
    user = db.query(User).filter(User.username == settings.DEMO_USERNAME).first()
    if user is None:
        db.add(User(
            username=settings.DEMO_USERNAME,
            email=settings.DEMO_EMAIL,
            hashed_password=hash_password(settings.DEMO_PASSWORD),
            role="admin",
        ))
    if db.query(Workflow).count() == 0:
        db.add_all(Workflow(name=n, description=d, status=s, is_active=True)
                   for n, d, s in SAMPLE_WORKFLOWS)
    if db.query(Decision).count() == 0:
        db.add_all(Decision(agent_name=a, decision=d, reason=r, confidence=c,
                            username=settings.DEMO_USERNAME)
                   for a, d, r, c in SAMPLE_DECISIONS)
    db.commit()
    return True
