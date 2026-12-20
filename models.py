import os
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(200), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    pw_hash = db.Column(db.String(300), nullable=False)
    cv_text = db.Column(db.Text, default="")
    roles = db.Column(db.String(300), default="")       # comma-separated target roles
    locations = db.Column(db.String(300), default="Nigeria,Remote")
    apply_mode = db.Column(db.String(20), default="approve")  # draft | approve | auto
    auto_threshold = db.Column(db.Integer, default=80)
    country = db.Column(db.String(8), default="NG")
    expiry_notified = db.Column(db.Boolean, default=False)
    email_verified = db.Column(db.Boolean, default=False); backup_codes = db.Column(db.Text, default="")
    plan = db.Column(db.String(20), default="free"); plan_expires = db.Column(db.DateTime)
    totp_secret = db.Column(db.String(64)); totp_enabled = db.Column(db.Boolean, default=False)
    failed_logins = db.Column(db.Integer, default=0)
    locked_until = db.Column(db.DateTime)

    @property
    def active_plan(self):
        return self.plan if self.plan != "free" and self.plan_expires and self.plan_expires > datetime.utcnow() else "free"

    @property
    def is_admin(self):
        a = os.getenv("ADMIN_EMAIL", "").strip().lower()
        return bool(a) and self.email == a

class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(300)); company = db.Column(db.String(200))
    location = db.Column(db.String(200)); url = db.Column(db.String(600))
    description = db.Column(db.Text); contact_email = db.Column(db.String(200))
    source = db.Column(db.String(50)); score = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default="new")  # new|drafted|applied|manual|skipped
    letter = db.Column(db.Text, default=""); reason = db.Column(db.String(300), default="")
    found_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint("user_id", "url"),)

class Interview(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    company = db.Column(db.String(200)); role = db.Column(db.String(200))
    when = db.Column(db.DateTime, nullable=False); notes = db.Column(db.Text, default="")
    reminded = db.Column(db.Boolean, default=False)

class FollowUp(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    company = db.Column(db.String(200)); contact_email = db.Column(db.String(200))
    note = db.Column(db.Text, default=""); due = db.Column(db.Date, nullable=False)
    done = db.Column(db.Boolean, default=False)

class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    plan = db.Column(db.String(20)); method = db.Column(db.String(10))  # card | bank
    amount = db.Column(db.Integer); currency = db.Column(db.String(3))
    term = db.Column(db.String(10), default="monthly")
    reference = db.Column(db.String(40), unique=True)
    status = db.Column(db.String(12), default="pending")  # pending | paid | rejected
    proof_note = db.Column(db.Text, default=""); created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    kind = db.Column(db.String(20)); message = db.Column(db.Text)
    name = db.Column(db.String(120)); email = db.Column(db.String(200))
    user_id = db.Column(db.Integer); status = db.Column(db.String(12), default="new")  # new | done
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Progress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False); item = db.Column(db.String(40))
    done_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint("user_id", "item"),)

class Practice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    kind = db.Column(db.String(12)); ref = db.Column(db.String(40)); score = db.Column(db.Integer)
    ai_used = db.Column(db.Boolean, default=False); created_at = db.Column(db.DateTime, default=datetime.utcnow)
