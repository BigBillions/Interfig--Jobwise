import os, io, json, time, base64, secrets
import pyotp, qrcode
from datetime import datetime, timedelta
from dateutil import parser as dparse
from dotenv import load_dotenv
load_dotenv()
from flask import Flask, render_template, request, redirect, url_for, flash, abort, session, send_from_directory, Response, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_wtf.csrf import CSRFProtect
from werkzeug.middleware.proxy_fix import ProxyFix
from flask_talisman import Talisman
from itsdangerous import URLSafeTimedSerializer, BadSignature
from werkzeug.security import generate_password_hash, check_password_hash
from apscheduler.schedulers.background import BackgroundScheduler
from models import db, User, Job, Interview, FollowUp, Payment, Feedback
import agent, demo
from plans import PLANS
from billing import bp as billing_bp, webhook
from learn import bp as learn_bp
import learn_content

PROD = os.getenv("APP_ENV") == "production"
app = Flask(__name__)
if PROD:
    if os.getenv("SECRET_KEY", "dev-only-change-me") == "dev-only-change-me":
        raise RuntimeError("Set a long random SECRET_KEY in .env before running in production")
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)  # trust the HTTPS proxy in front of us
app.config.update(SECRET_KEY=os.getenv("SECRET_KEY", "dev-only-change-me"),
                  SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "sqlite:///jobagent.db"), MAX_CONTENT_LENGTH=4_000_000,
                  SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                  SESSION_COOKIE_SECURE=PROD, REMEMBER_COOKIE_SECURE=PROD)
Talisman(app, force_https=PROD, strict_transport_security=PROD, session_cookie_secure=PROD,
         content_security_policy={"default-src": "'self'", "img-src": ["'self'", "data:"],
                                  "style-src": ["'self'", "'unsafe-inline'"], "script-src": "'self'"})
db.init_app(app); csrf = CSRFProtect(app)
app.register_blueprint(billing_bp); app.register_blueprint(learn_bp); csrf.exempt(webhook)
login = LoginManager(app); login.login_view = "login"
@login.user_loader
def load(uid): return db.session.get(User, int(uid))
with app.app_context(): db.create_all()

def own(model, oid):
    obj = db.get_or_404(model, oid)
    if obj.user_id != current_user.id: abort(404)
    return obj

@app.route("/")
def home():
    if current_user.is_authenticated: return redirect(url_for("dashboard"))
    return render_template("landing.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email, pw, name = request.form["email"].strip().lower(), request.form["password"], request.form["name"].strip()
        if not request.form.get("agree"): flash("Please accept the Terms and Privacy Policy to continue.")
        elif len(pw) < 10: flash("Use a password of at least 10 characters.")
        elif User.query.filter_by(email=email).first(): flash("That email is already registered. Log in instead.")
        else:
            u = User(email=email, name=name, country=request.form.get("country", "NG"), pw_hash=generate_password_hash(pw)); db.session.add(u); db.session.commit()
            send_verification(u); login_user(u); return redirect(url_for("profile"))
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = User.query.filter_by(email=request.form["email"].strip().lower()).first()
        if u and u.locked_until and u.locked_until > datetime.utcnow(): flash("Too many attempts. Try again in 15 minutes.")
        elif u and check_password_hash(u.pw_hash, request.form["password"]):
            u.failed_logins = 0; db.session.commit()
            if u.totp_enabled:
                session["pre2fa"], session["tries"] = u.id, 0; return redirect(url_for("login_2fa"))
            login_user(u); return redirect(url_for("dashboard"))
        else:
            if u:
                u.failed_logins += 1
                if u.failed_logins >= 5: u.locked_until = datetime.utcnow() + timedelta(minutes=15); u.failed_logins = 0
                db.session.commit()
            flash("Email or password is incorrect.")
    return render_template("auth.html", mode="login")

@app.route("/logout", methods=["POST"])
@login_required
def logout(): logout_user(); return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    jobs = Job.query.filter(Job.user_id == current_user.id, Job.status != "skipped").order_by(Job.score.desc()).all()
    nxt = Interview.query.filter(Interview.user_id == current_user.id, Interview.when > datetime.now()).order_by(Interview.when).first()
    return render_template("dashboard.html", jobs=jobs, nxt=nxt)

@app.route("/run", methods=["POST"])
@login_required
def run_now():
    n = agent.run_agent_for_user(current_user); flash(f"Search finished. {n} new jobs added."); return redirect(url_for("dashboard"))

@app.route("/jobs/<int:jid>", methods=["GET", "POST"])
@login_required
def job(jid):
    j = own(Job, jid)
    if request.method == "POST":
        act = request.form["action"]; j.letter = request.form.get("letter", j.letter)
        if act == "apply": agent.apply_to_job(current_user, j); flash("Applied by email." if j.status == "applied" else "No contact email found. Apply on the listing page.")
        elif act == "skip": j.status = "skipped"
        db.session.commit(); return redirect(url_for("dashboard"))
    return render_template("job.html", j=j)

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    u = current_user
    if request.method == "POST":
        f = request.files.get("cv_file")
        if f and f.filename.lower().endswith(".pdf"):
            from pypdf import PdfReader
            u.cv_text = "\n".join(p.extract_text() or "" for p in PdfReader(f).pages)
        elif request.form.get("cv_text"): u.cv_text = request.form["cv_text"]
        u.roles, u.locations = request.form["roles"], request.form["locations"]
        mode = request.form["apply_mode"]
        if mode not in PLANS[u.active_plan]["modes"]:
            flash("That permission level needs a higher plan. Set to draft only."); mode = "draft"
        u.apply_mode = mode
        u.auto_threshold = max(50, min(100, int(request.form.get("auto_threshold") or 80)))
        db.session.commit(); flash("Settings saved.")
    return render_template("profile.html", u=u)

@app.route("/tracker", methods=["GET", "POST"])
@login_required
def tracker():
    if request.method == "POST":
        if request.form["kind"] == "interview":
            try: when = dparse.parse(request.form.get("invite") or request.form["when"], fuzzy=True)
            except Exception: flash("Could not read that date. Use the date picker."); return redirect(url_for("tracker"))
            db.session.add(Interview(user_id=current_user.id, company=request.form["company"], role=request.form["role"], when=when))
        else:
            db.session.add(FollowUp(user_id=current_user.id, company=request.form["company"],
                                    contact_email=request.form.get("email"), due=dparse.parse(request.form["due"]).date()))
        db.session.commit(); return redirect(url_for("tracker"))
    q = lambda m, o: m.query.filter_by(user_id=current_user.id).order_by(o).all()
    return render_template("tracker.html", interviews=q(Interview, Interview.when), followups=q(FollowUp, FollowUp.due))

@app.route("/followups/<int:fid>/done", methods=["POST"])
@login_required
def fu_done(fid): own(FollowUp, fid).done = True; db.session.commit(); return redirect(url_for("tracker"))

def make_backup_codes(u):
    codes = [secrets.token_hex(4) for _ in range(8)]
    u.backup_codes = json.dumps([generate_password_hash(c) for c in codes]); db.session.commit()
    return codes

def use_backup_code(u, code):
    hashes = json.loads(u.backup_codes or "[]")
    for h in hashes:
        if check_password_hash(h, code.lower()):
            hashes.remove(h); u.backup_codes = json.dumps(hashes); db.session.commit(); return True
    return False

def _signer(): return URLSafeTimedSerializer(app.config["SECRET_KEY"], salt="verify-email")

def send_verification(u):
    link = url_for("verify_email", token=_signer().dumps(u.email), _external=True)
    if agent.send_email(u.email, "Confirm your Jobwise email", f"Hello {u.name},\n\nConfirm your email here:\n{link}\n\nThe link works for 2 days."): return
    if not PROD or demo.on(): u.email_verified = True; db.session.commit()  # local testing / demo without SMTP

@app.route("/verify/<token>")
def verify_email(token):
    try: email = _signer().loads(token, max_age=172800)
    except BadSignature: flash("That link is invalid or expired. Log in and choose Send it again."); return redirect(url_for("login"))
    u = User.query.filter_by(email=email).first_or_404(); u.email_verified = True; db.session.commit()
    flash("Email confirmed."); return redirect(url_for("dashboard" if current_user.is_authenticated else "login"))

@app.route("/verify/resend", methods=["POST"])
@login_required
def resend_verification():
    send_verification(current_user); flash("Confirmation link sent." if not current_user.email_verified else "Email confirmed."); return redirect(url_for("dashboard"))

@app.before_request
def require_verified_email():
    if current_user.is_authenticated and not current_user.email_verified:
        applying = request.endpoint == "job" and request.method == "POST" and request.form.get("action") == "apply"
        if applying or request.endpoint in ("run_now", "billing.card", "billing.bank_start"):
            flash("Confirm your email first. Use the link we sent you."); return redirect(url_for("dashboard"))

_last_sent = {}
def throttled(key, secs=60):
    """Stops people using the reset form to spam an inbox (in-memory; fine for one worker)."""
    now = time.time()
    if now - _last_sent.get(key, 0) < secs: return True
    _last_sent[key] = now; return False

def _reset_signer(): return URLSafeTimedSerializer(app.config["SECRET_KEY"], salt="reset-password")

def send_reset(u):
    # The token carries the tail of the current password hash, so it stops working once the password changes.
    link = url_for("reset", token=_reset_signer().dumps({"e": u.email, "f": u.pw_hash[-16:]}), _external=True)
    sent = agent.send_email(u.email, "Reset your Jobwise password",
                            f"Hello {u.name},\n\nChoose a new password here (the link works for 1 hour):\n{link}\n\nIf you did not ask for this, ignore this email. Your password stays the same.")
    if not sent and not PROD: app.logger.warning("DEV reset link (SMTP not configured): %s", link)

@app.route("/forgot", methods=["GET", "POST"])
def forgot():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        if not (throttled("ip:" + (request.remote_addr or "")) or throttled("em:" + email)):
            u = User.query.filter_by(email=email).first()
            if u: send_reset(u)
        flash("If that email has an account, we have sent a reset link. It works for 1 hour.")  # same message either way
        return redirect(url_for("login"))
    return render_template("forgot.html")

@app.route("/reset/<token>", methods=["GET", "POST"])
def reset(token):
    bad = lambda: (flash("That reset link is invalid or has expired. Request a new one."), redirect(url_for("forgot")))[1]
    try: d = _reset_signer().loads(token, max_age=3600)
    except BadSignature: return bad()
    u = User.query.filter_by(email=d.get("e", "")).first()
    if not u or u.pw_hash[-16:] != d.get("f"): return bad()
    if request.method == "POST":
        pw = request.form["password"]
        if len(pw) < 10: flash("Use a password of at least 10 characters.")
        elif pw != request.form["confirm"]: flash("The two passwords do not match.")
        else:
            u.pw_hash, u.failed_logins, u.locked_until, u.email_verified = generate_password_hash(pw), 0, None, True
            db.session.commit()
            agent.send_email(u.email, "Your Jobwise password was changed", "Your password was just changed. If this was not you, reset it again now and contact support.")
            flash("Password updated. Log in with your new password."); return redirect(url_for("login"))
    return render_template("reset.html")

@app.context_processor
def inject():
    return dict(DEMO=demo.on(), demo_user=current_user.is_authenticated and demo.is_demo(current_user), suggest_track=learn_content.suggest_track, TR=learn_content.TRACKS, support_email=os.getenv("SUPPORT_EMAIL") or os.getenv("ADMIN_EMAIL") or "[support email]", PLANS=PLANS, plan=PLANS[current_user.active_plan] if current_user.is_authenticated else None)

def qr_uri(text):
    b = io.BytesIO(); qrcode.make(text).save(b, format="PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()

@app.route("/login/2fa", methods=["GET", "POST"])
def login_2fa():
    u = db.session.get(User, session.get("pre2fa") or 0)
    if not u: return redirect(url_for("login"))
    if request.method == "POST":
        session["tries"] = session.get("tries", 0) + 1
        code = request.form["code"].strip()
        if pyotp.TOTP(u.totp_secret).verify(code, valid_window=1) or use_backup_code(u, code):
            session.pop("pre2fa"); login_user(u); return redirect(url_for("dashboard"))
        if session["tries"] >= 5: session.pop("pre2fa"); flash("Too many wrong codes. Log in again."); return redirect(url_for("login"))
        flash("That code is incorrect. Check your authenticator app.")
    return render_template("twofa.html")

@app.route("/security", methods=["GET", "POST"])
@login_required
def security():
    u = current_user
    if request.method == "POST":
        code, act = request.form["code"].strip(), request.form.get("action", "")
        if u.totp_enabled:
            if not pyotp.TOTP(u.totp_secret).verify(code, valid_window=1): flash("That code is incorrect.")
            elif act == "regen": return render_template("security.html", codes=make_backup_codes(u))
            elif act == "off":
                u.totp_enabled, u.totp_secret, u.backup_codes = False, None, ""; db.session.commit(); flash("Two-factor login is off.")
        elif session.get("new_totp") and pyotp.TOTP(session["new_totp"]).verify(code, valid_window=1):
            u.totp_secret, u.totp_enabled = session.pop("new_totp"), True; db.session.commit()
            return render_template("security.html", codes=make_backup_codes(u))
        else: flash("That code is incorrect. Scan the code again and retry.")
        return redirect(url_for("security"))
    qr = key = None
    if not u.totp_enabled:
        key = session.setdefault("new_totp", pyotp.random_base32())
        qr = qr_uri(pyotp.TOTP(key).provisioning_uri(name=u.email, issuer_name="Jobwise"))
    return render_template("security.html", qr=qr, key=key)

@app.route("/account/export")
@login_required
def export_data():
    """Lets a user download everything we hold about them (no password hashes or secrets)."""
    u = current_user
    pick = lambda o, cols: {c: getattr(o, c) for c in cols}
    q = lambda m: m.query.filter_by(user_id=u.id).all()
    data = dict(exported_at=datetime.utcnow(),
        profile=pick(u, ["name", "email", "country", "roles", "locations", "apply_mode", "auto_threshold", "plan", "plan_expires", "cv_text"]),
        jobs=[pick(j, ["title", "company", "location", "url", "source", "score", "status", "reason", "letter", "found_at"]) for j in q(Job)],
        interviews=[pick(i, ["company", "role", "when", "notes"]) for i in q(Interview)],
        follow_ups=[pick(f, ["company", "contact_email", "note", "due", "done"]) for f in q(FollowUp)],
        payments=[pick(p, ["plan", "term", "method", "amount", "currency", "reference", "status", "created_at"]) for p in q(Payment)])
    return Response(json.dumps(data, indent=2, default=str), mimetype="application/json",
                    headers={"Content-Disposition": "attachment; filename=jobwise-my-data.json"})

@app.route("/.well-known/assetlinks.json")
def assetlinks():
    """Proves to Android that the Play Store app and this website belong together (needed for the Android app)."""
    pkg, fps = os.getenv("ANDROID_PACKAGE"), [f.strip() for f in os.getenv("ANDROID_SHA256", "").split(",") if f.strip()]
    if not (pkg and fps): abort(404)
    return jsonify([{"relation": ["delegate_permission/common.handle_all_urls"],
                     "target": {"namespace": "android_app", "package_name": pkg, "sha256_cert_fingerprints": fps}}])

@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    """Public: anyone (signed in or not) can send a comment, complaint, idea or question."""
    if request.method == "POST":
        msg = request.form.get("message", "").strip()[:2000]
        if request.form.get("website"): return redirect(url_for("home"))  # hidden field only bots fill in
        if len(msg) < 5: flash("Please write a little more so we can help.")
        elif throttled("fb:" + (request.remote_addr or ""), 20): flash("Please wait a moment before sending another message.")
        else:
            kind = request.form.get("kind") if request.form.get("kind") in ("Comment", "Complaint", "Idea", "Question") else "Comment"
            f = Feedback(kind=kind, message=msg, name=request.form.get("name", "")[:120], email=request.form.get("email", "").strip()[:200],
                         user_id=current_user.id if current_user.is_authenticated else None)
            db.session.add(f); db.session.commit()
            if os.getenv("ADMIN_EMAIL"): agent.send_email(os.getenv("ADMIN_EMAIL"), f"Jobwise {kind.lower()}", f"{f.name or 'Anonymous'} ({f.email or 'no email'}):\n\n{msg}")
            flash("Thank you. Your message has reached us."); return redirect(url_for("feedback"))
    return render_template("feedback.html")

@app.route("/admin/feedback", methods=["GET", "POST"])
@login_required
def admin_feedback():
    if not current_user.is_admin: abort(404)
    if request.method == "POST":
        f = db.get_or_404(Feedback, int(request.form["id"])); f.status = "done"; db.session.commit(); return redirect(url_for("admin_feedback"))
    return render_template("admin_feedback.html", rows=Feedback.query.order_by(Feedback.created_at.desc()).limit(200).all())

@app.route("/demo", methods=["POST"])
def start_demo():
    """One click, no sign-up: a private sandbox account filled with sample jobs, letters and an interview."""
    if not demo.on(): abort(404)
    if current_user.is_authenticated: logout_user()
    login_user(demo.create_demo_user()); flash("Welcome to the Jobwise prototype. Everything here is sample data."); return redirect(url_for("dashboard"))

@app.before_request
def demo_limits():
    if current_user.is_authenticated and demo.is_demo(current_user) and (request.endpoint in demo.BLOCKED or (request.endpoint == "security" and request.method == "POST")):
        flash("That feature is switched off in the prototype demo."); return redirect(url_for("dashboard"))

@app.route("/terms")
def terms(): return render_template("terms.html")

@app.route("/privacy")
def privacy(): return render_template("privacy.html")

@app.route("/account/delete", methods=["POST"])
@login_required
def delete_account():
    """Erases personal data. The row is kept, anonymised, so payment records stay consistent for accounting."""
    u = current_user
    if request.form.get("confirm", "").strip().upper() != "DELETE" or not check_password_hash(u.pw_hash, request.form.get("password", "")):
        flash("Type DELETE and enter your correct password to delete your account."); return redirect(url_for("profile"))
    for m in (Job, Interview, FollowUp): m.query.filter_by(user_id=u.id).delete()
    u.email, u.name, u.cv_text, u.roles, u.locations = f"deleted-{u.id}@deleted.invalid", "Deleted user", "", "", ""
    u.pw_hash, u.totp_secret, u.totp_enabled, u.backup_codes, u.plan, u.plan_expires = generate_password_hash(secrets.token_hex(16)), None, False, "", "free", None
    db.session.commit(); logout_user(); flash("Your account and personal data have been deleted."); return redirect(url_for("home"))

@app.route("/sw.js")
def sw(): return send_from_directory(app.static_folder, "sw.js", mimetype="application/javascript")

def _job(fn):
    def run():
        with app.app_context(): fn()
    return run

def start_scheduler():
    s = BackgroundScheduler(daemon=True)
    s.add_job(_job(agent.run_all), "cron", hour=7)
    s.add_job(_job(agent.check_reminders), "interval", minutes=30)
    s.start()

if __name__ == "__main__":
    start_scheduler()
    app.run(debug=False, ssl_context="adhoc" if os.getenv("DEV_HTTPS") else None)  # DEV_HTTPS=1 needs: pip install cryptography
