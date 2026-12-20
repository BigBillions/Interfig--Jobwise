import json, re, pyotp
from types import SimpleNamespace
from conftest import register

def test_registration_needs_consent(client):
    r = client.post("/register", data=dict(name="T", email="a1@t.com", password="longpassword1"), follow_redirects=True)
    assert b"accept the Terms" in r.data

def test_password_reset_flow(appmod, client, monkeypatch):
    sent = []; monkeypatch.setattr(appmod.agent, "send_email", lambda to, s, b, reply_to=None: (sent.append(b), True)[1])
    register(client, "reset@t.com"); client.post("/logout"); appmod._last_sent.clear(); sent.clear()
    client.post("/forgot", data=dict(email="reset@t.com"))
    link = re.search(r"/reset/\S+", sent[0])[0]
    assert client.post(link, data=dict(password="brandnewpass1", confirm="brandnewpass1")).status_code == 302
    assert client.post("/login", data=dict(email="reset@t.com", password="brandnewpass1")).status_code == 302
    client.post("/logout")
    assert b"invalid or has expired" in client.get(link, follow_redirects=True).data  # single use

def test_two_factor_and_backup_code(client):
    register(client, "tfa@t.com"); client.get("/security")
    with client.session_transaction() as s: key = s["new_totp"]
    codes = re.findall(rb"<li>([0-9a-f]{8})</li>", client.post("/security", data=dict(code=pyotp.TOTP(key).now())).data)
    assert len(codes) == 8
    client.post("/logout"); client.post("/login", data=dict(email="tfa@t.com", password="longpassword1"))
    assert client.get("/dashboard").status_code == 302          # password alone is not enough
    client.post("/login/2fa", data=dict(code=codes[0].decode()))
    assert client.get("/dashboard").status_code == 200           # backup code works
    client.post("/logout"); client.post("/login", data=dict(email="tfa@t.com", password="longpassword1"))
    client.post("/login/2fa", data=dict(code=codes[0].decode()))
    assert client.get("/dashboard").status_code == 302           # ...once only

def test_naira_prices_follow_dollar_prices():
    from plans import PLANS
    assert PLANS["pro"]["usd"] == 4 and PLANS["pro"]["ngn"] == 6000 and PLANS["free"]["letters"] == 7
    assert all(p["ngn"] == p["usd"] * 1500 for p in PLANS.values())

def test_card_payment_is_verified_with_flutterwave(appmod, client, monkeypatch):
    import billing; from models import Payment, User
    R = lambda j: SimpleNamespace(json=lambda: j)
    register(client, "card@t.com")
    monkeypatch.setattr(billing.requests, "post", lambda *a, **k: R({"data": {"link": "https://flw.test/pay"}}))
    assert client.post("/billing/card/pro").headers["Location"] == "https://flw.test/pay"
    with appmod.app.app_context(): p = Payment.query.filter_by(method="card").order_by(Payment.id.desc()).first(); ref, amt = p.reference, p.amount
    monkeypatch.setattr(billing.requests, "get", lambda *a, **k: R({"data": {"status": "successful", "tx_ref": ref, "currency": "NGN", "amount": 1}}))
    client.get(f"/billing/callback?status=successful&tx_ref={ref}&transaction_id=1")
    with appmod.app.app_context(): assert Payment.query.filter_by(reference=ref).first().status == "pending"   # underpayment refused
    monkeypatch.setattr(billing.requests, "get", lambda *a, **k: R({"data": {"status": "successful", "tx_ref": ref, "currency": "NGN", "amount": amt}}))
    client.get(f"/billing/callback?status=successful&tx_ref={ref}&transaction_id=2")
    with appmod.app.app_context(): assert User.query.filter_by(email="card@t.com").first().active_plan == "pro"

def test_bank_transfer_needs_admin_approval(appmod, client):
    from models import Payment, User
    register(client, "bank@t.com"); ref = client.post("/billing/bank/premium", data=dict(term="annual")).headers["Location"].split("/")[-1]
    assert client.get("/admin/payments").status_code == 404
    admin = appmod.app.test_client(); register(admin, "admin@test.com")
    with appmod.app.app_context(): pid = Payment.query.filter_by(reference=ref).first().id
    admin.post(f"/admin/payments/{pid}/approve")
    with appmod.app.app_context(): assert User.query.filter_by(email="bank@t.com").first().active_plan == "premium"

def test_webhook_rejects_bad_secret(client):
    assert client.post("/webhooks/flutterwave", json={}, headers={"verif-hash": "nope"}).status_code == 401

def test_matching_ranks_relevant_job_first(appmod):
    import agent
    u = SimpleNamespace(cv_text="customer support complaint resolution CRM email scheduling", roles="customer support", locations="Remote")
    jobs = [dict(title="Pastry Chef", location="Paris", description="baking bread kitchen"), dict(title="Customer Support Representative", location="Remote", description="customer support email CRM complaints")]
    agent.score_all(u, jobs); assert jobs[1]["score"] > jobs[0]["score"] + 40

def test_formula_evaluator_is_safe_and_correct():
    import learn, learn_content as C
    assert learn.eval_formula('=SUMIF(A2:A9,"Lagos",B2:B9)', C.TABLE) == 120000 + 98000 + 76000
    for bad in ('=__import__("os").system("x")', "=SUM(B2:B9)+1", "=exit()"):
        try: learn.eval_formula(bad, C.TABLE); assert False
        except ValueError: pass

def test_learn_lab_and_interview(client):
    register(client, "learn@t.com")
    r = client.post("/lab/excel-formulas", data={"f0": "=SUM(B2:B9)", "f1": "=AVERAGE(B2:B9)", "f2": '=SUMIF(A2:A9,"Lagos",B2:B9)', "f3": '=COUNTIF(A2:A9,"Abuja")'})
    assert b'class="big">100%' in r.data
    assert b'class="big">' in client.post("/interview", data=dict(track="va", q="0", answer="I am good.")).data

def test_data_export_has_no_secrets(client):
    register(client, "export@t.com"); r = client.get("/account/export")
    assert "attachment" in r.headers["Content-Disposition"] and json.loads(r.data)["profile"]["email"] == "export@t.com"
    assert b"pw_hash" not in r.data and b"scrypt" not in r.data and b"totp" not in r.data

def test_public_feedback_needs_no_login(appmod, client):
    from models import Feedback
    assert client.post("/feedback", data=dict(kind="Complaint", message="The page is slow on my phone")).status_code == 302
    with appmod.app.app_context(): assert Feedback.query.filter_by(kind="Complaint").count() >= 1

def test_account_deletion_erases_data(appmod, client):
    from models import User
    register(client, "gone@t.com")
    client.post("/account/delete", data=dict(confirm="DELETE", password="longpassword1"))
    with appmod.app.app_context(): assert User.query.filter_by(email="gone@t.com").first() is None

def test_demo_sandbox(appmod, client):
    from models import User; import demo
    r = client.post("/demo", follow_redirects=True)
    assert b"Prototype demo" in r.data and b"Customer Support Representative" in r.data
    assert client.post("/billing/card/pro").status_code == 302 and client.post("/account/delete", data={}).status_code == 302   # switched off
    other = appmod.app.test_client(); other.post("/demo")
    with appmod.app.app_context():
        emails = [u.email for u in User.query.filter(User.email.like("demo-%@demo.invalid"))]; assert len(set(emails)) >= 2
        appmod.db.session.add(User(email="demo-1000-abc123@demo.invalid", name="old", pw_hash="x")); appmod.db.session.commit()
        demo.cleanup(); assert User.query.filter_by(email="demo-1000-abc123@demo.invalid").first() is None
