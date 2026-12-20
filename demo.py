"""Prototype demo mode: safe sandbox accounts with bundled sample data. No real emails, payments or outside calls."""
import os, time, secrets
from datetime import datetime, timedelta, date
from werkzeug.security import generate_password_hash
from models import db, User, Interview, FollowUp, Job, Progress, Practice, Payment

DOMAIN = "demo.invalid"
BLOCKED = ("billing.card", "billing.bank_start", "delete_account")  # features switched off for demo visitors

def on(): return os.getenv("DEMO_MODE") == "1"
def is_demo(u): return u.email.endswith("@" + DOMAIN)

SAMPLE_CV = ("Customer support specialist with 3 years of experience handling email, chat and phone enquiries for an online retailer. "
             "Skilled in customer service, complaint resolution, CRM tools, Microsoft Excel data entry, scheduling and calendar management, "
             "social media replies and writing clear professional emails. Trained team members on customer care standards. "
             "Comfortable working remotely across time zones with Google Workspace, Zoom and Trello.")
_J = lambda t, c, loc, d: dict(title=t, company=c, location=loc, url="https://example.com/jobs/" + t.lower().replace(" ", "-"), description=d, source="sample")
SAMPLE_JOBS = [
 _J("Customer Support Representative", "Brightline Care (sample)", "Remote", "Answer customer emails and chats, resolve complaints, use CRM tools and keep response times low. Customer service experience required. Apply: careers@example.com"),
 _J("Virtual Assistant", "Kano Digital Services (sample)", "Remote", "Manage inbox and calendar, schedule meetings across time zones, data entry in Excel and Google Sheets, prepare simple reports for the client."),
 _J("Executive Assistant", "Lagos Retail Group (sample)", "Lagos, Nigeria", "Support executives with scheduling, travel, email management and meeting notes. Strong writing and organisation skills. Apply: hr@example.com"),
 _J("Customer Success Associate", "Orbit Apps (sample)", "Remote", "Onboard new customers, answer support tickets, collect feedback and report trends. Experience with customer support and CRM preferred."),
 _J("Data Entry Clerk", "Abuja Records Ltd (sample)", "Abuja, Nigeria", "Enter and check records in Excel, keep files accurate, simple data cleaning and reporting."),
 _J("Social Media Manager", "Green Leaf Foods (sample)", "Abuja, Nigeria", "Plan and publish social media content, reply to customer comments, track engagement and campaign results."),
 _J("Senior Software Engineer", "CodeForge (sample)", "Remote", "Design and build distributed backend services in Go and Kubernetes. Ten years of software engineering experience required."),
 _J("Pastry Chef", "Harbour Bakery (sample)", "Port Harcourt, Nigeria", "Prepare cakes, bread and pastries, manage the oven schedule and kitchen hygiene."),
]
def sample_jobs(query): return [dict(j) for j in SAMPLE_JOBS]

def cleanup(hours=24):
    """Delete demo accounts older than `hours` (the timestamp is part of the demo email)."""
    cutoff = time.time() - hours * 3600
    for u in User.query.filter(User.email.like(f"demo-%@{DOMAIN}")).all():
        try: old = int(u.email.split("-")[1]) < cutoff
        except ValueError: old = True
        if old:
            for m in (Job, Interview, FollowUp, Progress, Practice, Payment): m.query.filter_by(user_id=u.id).delete()
            db.session.delete(u)
    db.session.commit()

def create_demo_user():
    import agent
    cleanup()
    u = User(email=f"demo-{int(time.time())}-{secrets.token_hex(3)}@{DOMAIN}", name="Demo User", country="NG", pw_hash=generate_password_hash(secrets.token_hex(16)),
             cv_text=SAMPLE_CV, roles="customer support, virtual assistant", locations="Nigeria,Remote", apply_mode="approve",
             plan="pro", plan_expires=datetime.utcnow() + timedelta(days=30), email_verified=True)
    db.session.add(u); db.session.commit()
    agent.run_agent_for_user(u)  # the real scoring and letter pipeline, on sample listings
    db.session.add(Interview(user_id=u.id, company="Brightline Care (sample)", role="Customer Support Representative", when=datetime.now() + timedelta(days=3, hours=2), notes="Sample interview"))
    db.session.add(FollowUp(user_id=u.id, company="Lagos Retail Group (sample)", contact_email="hr@example.com", note="Follow up on Executive Assistant", due=date.today() + timedelta(days=5)))
    db.session.commit(); return u
