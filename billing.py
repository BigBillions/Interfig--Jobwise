"""Subscriptions: Flutterwave card payments and manual bank transfers (admin-confirmed)."""
import os, hmac, secrets, requests
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from models import db, User, Payment
from plans import PLANS, currency, amount_for
from agent import send_email

bp = Blueprint("billing", __name__)
FLW = "https://api.flutterwave.com/v3"
def _auth(): return {"Authorization": f"Bearer {os.getenv('FLW_SECRET_KEY', '')}"}
def _plan(plan):
    if plan not in PLANS or plan == "free": abort(404)
    return plan
def _term():
    t = request.form.get("term", "monthly")
    return t if t in ("monthly", "annual") else "monthly"

def _new(plan, method, term="monthly"):
    cur = currency(current_user)
    p = Payment(user_id=current_user.id, plan=plan, method=method, amount=amount_for(plan, cur, term), currency=cur, term=term,
                reference="JW-" + secrets.token_hex(5).upper())
    db.session.add(p); db.session.commit(); return p

def activate(p):
    """Idempotent: safe to call from callback, webhook and admin approval."""
    if p.status == "paid": return
    u = db.session.get(User, p.user_id); now = datetime.utcnow()
    start = u.plan_expires if u.plan == p.plan and u.plan_expires and u.plan_expires > now else now
    u.expiry_notified = False
    u.plan, u.plan_expires, p.status = p.plan, start + timedelta(days=365 if p.term == "annual" else 30), "paid"
    db.session.commit()
    send_email(u.email, "Your Jobwise plan is active", f"Your {PLANS[p.plan]['name']} plan is active until {u.plan_expires:%d %b %Y}.")

def verify(p, tid):
    """Never trust the redirect alone: ask Flutterwave and check reference, currency and amount."""
    try: d = requests.get(f"{FLW}/transactions/{tid}/verify", headers=_auth(), timeout=20).json().get("data") or {}
    except Exception: return False
    return (d.get("status") == "successful" and d.get("tx_ref") == p.reference and d.get("currency") == p.currency
            and float(d.get("amount", 0)) >= p.amount)

@bp.route("/billing")
@login_required
def billing():
    pending = Payment.query.filter_by(user_id=current_user.id, method="bank", status="pending").all()
    cur = currency(current_user)
    term = "annual" if request.args.get("term") == "annual" else "monthly"
    return render_template("billing.html", term=term, cur=cur, sym="₦" if cur == "NGN" else "$", pending=pending)

@bp.route("/billing/card/<plan>", methods=["POST"])
@login_required
def card(plan):
    p = _new(_plan(plan), "card", _term())
    try:
        r = requests.post(f"{FLW}/payments", headers=_auth(), timeout=20, json=dict(
            tx_ref=p.reference, amount=p.amount, currency=p.currency, payment_options="card",
            redirect_url=url_for("billing.callback", _external=True),
            customer=dict(email=current_user.email, name=current_user.name),
            customizations=dict(title="Jobwise subscription", description=f"{PLANS[plan]['name']} plan, {p.term}")))
        return redirect(r.json()["data"]["link"])
    except Exception:
        flash("Card payment is unavailable right now. Try bank transfer or contact support."); return redirect(url_for("billing.billing"))

@bp.route("/billing/callback")
@login_required
def callback():
    p = Payment.query.filter_by(reference=request.args.get("tx_ref", ""), user_id=current_user.id).first_or_404()
    if request.args.get("status") == "successful" and request.args.get("transaction_id") and verify(p, request.args["transaction_id"]):
        activate(p); flash("Payment confirmed. Your plan is active.")
    else: flash("We could not confirm that payment. If you were charged, it will activate automatically within minutes.")
    return redirect(url_for("billing.billing"))

@bp.route("/webhooks/flutterwave", methods=["POST"])
def webhook():
    secret = os.getenv("FLW_WEBHOOK_HASH", "")
    if not secret or not hmac.compare_digest(request.headers.get("verif-hash", ""), secret): abort(401)
    d = (request.get_json(silent=True) or {}).get("data", {})
    p = Payment.query.filter_by(reference=d.get("tx_ref"), method="card").first()
    if p and p.status != "paid" and d.get("id") and verify(p, d["id"]): activate(p)
    return "", 200

@bp.route("/billing/bank/<plan>", methods=["POST"])
@login_required
def bank_start(plan):
    p = Payment.query.filter_by(user_id=current_user.id, plan=_plan(plan), method="bank", status="pending", term=_term()).first() or _new(plan, "bank", _term())
    return redirect(url_for("billing.bank_view", ref=p.reference))

@bp.route("/billing/bank/ref/<ref>", methods=["GET", "POST"])
@login_required
def bank_view(ref):
    p = Payment.query.filter_by(reference=ref, user_id=current_user.id, method="bank").first_or_404()
    if request.method == "POST" and p.status == "pending":
        p.proof_note = request.form.get("note", "")[:500]; db.session.commit()
        if os.getenv("ADMIN_EMAIL"): send_email(os.getenv("ADMIN_EMAIL"), f"Bank transfer to confirm: {p.reference}", f"{current_user.email} reports paying {p.amount} {p.currency}.\n{p.proof_note}")
        flash("Thanks. We will confirm your transfer within one business day.")
    bank = {k: os.getenv(k, "") for k in ("BANK_NAME", "BANK_ACCOUNT_NAME", "BANK_ACCOUNT_NUMBER", "BANK_NOTE")}
    return render_template("pay_bank.html", p=p, bank=bank)

@bp.route("/admin/payments")
@login_required
def admin_payments():
    if not current_user.is_admin: abort(404)
    rows = Payment.query.filter_by(method="bank").order_by(Payment.created_at.desc()).limit(50).all()
    return render_template("admin_payments.html", rows=rows, users={u.id: u for u in User.query.filter(User.id.in_({r.user_id for r in rows}))})

@bp.route("/admin/payments/<int:pid>/<act>", methods=["POST"])
@login_required
def admin_decide(pid, act):
    if not current_user.is_admin or act not in ("approve", "reject"): abort(404)
    p = db.get_or_404(Payment, pid)
    if act == "approve": activate(p)
    elif p.status == "pending": p.status = "rejected"; db.session.commit()
    return redirect(url_for("billing.admin_payments"))
