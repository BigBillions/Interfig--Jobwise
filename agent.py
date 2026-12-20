"""The job agent: search -> score -> draft -> (maybe) apply -> remind -> follow up."""
import os, re, json, smtplib, logging
from collections import Counter
from email.message import EmailMessage
from datetime import datetime, timedelta, date
import requests, feedparser
from models import db, User, Job, Interview, FollowUp
from plans import PLANS
import demo

log = logging.getLogger("agent")
STOP = set("with that this from have will your their about which would there been were what when into them also more than other such".split())
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")

def ai_on():
    """AI is used only when a key is set, and never in public demo mode (to protect API cost) unless DEMO_AI=1."""
    return bool(os.getenv("ANTHROPIC_API_KEY")) and (not demo.on() or os.getenv("DEMO_AI") == "1")

def words(text): return re.findall(r"[a-z][a-z+#.]{2,}", (text or "").lower())

# ---------- 1. Search ----------
def fetch_jobs(query):
    if demo.on(): return demo.sample_jobs(query)  # offline sample listings
    out = []
    try:  # global remote
        r = requests.get("https://remotive.com/api/remote-jobs", params={"search": query}, timeout=20).json()
        for j in r.get("jobs", [])[:30]:
            out.append(dict(title=j["title"], company=j["company_name"], location=j.get("candidate_required_location", "Remote"),
                            url=j["url"], description=re.sub("<[^>]+>", " ", j.get("description", "")), source="remotive"))
    except Exception as e: log.warning("remotive: %s", e)
    try:  # global / Europe
        r = requests.get("https://www.arbeitnow.com/api/job-board-api", timeout=20).json()
        for j in r.get("data", []):
            if query.lower().split()[0] in (j["title"] + j["description"]).lower():
                out.append(dict(title=j["title"], company=j["company_name"], location=j.get("location", ""), url=j["url"],
                                description=re.sub("<[^>]+>", " ", j["description"]), source="arbeitnow"))
    except Exception as e: log.warning("arbeitnow: %s", e)
    for feed in filter(None, os.getenv("RSS_FEEDS", "").split(",")):  # Nigerian boards etc.
        try:
            for e in feedparser.parse(feed.strip()).entries[:40]:
                text = re.sub("<[^>]+>", " ", e.get("summary", ""))
                out.append(dict(title=e.title, company=e.get("author", "See listing"), location="Nigeria",
                                url=e.link, description=text, source="rss"))
        except Exception as ex: log.warning("rss %s: %s", feed, ex)
    return out

# ---------- 2. Score: TF-IDF similarity, then optional AI re-rank ----------
def score_all(user, jobs):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    roles = [r.strip().lower() for r in (user.roles or "").split(",") if r.strip()]
    locs = [l.strip().lower() for l in (user.locations or "").split(",") if l.strip()]
    docs = [user.cv_text + " " + " ".join(roles) * 3] + [(j["title"] + " ") * 3 + j["description"] for j in jobs]
    m = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True, max_features=20000).fit_transform(docs)
    for j, s in zip(jobs, cosine_similarity(m[0], m[1:])[0]):
        title = 20 if any(r in j["title"].lower() for r in roles) else 0
        place = 10 if any(l in (j["location"] or "").lower() for l in locs) else 0
        j["score"], j["reason"] = int(min(s / 0.30, 1) * 70 + title + place), ""

def ai_rerank(user, jobs):
    if not (ai_on() and jobs): return
    try:
        import anthropic
        listing = "\n".join(f"{i}. {j['title']} at {j['company']}: {j['description'][:500]}" for i, j in enumerate(jobs))
        msg = anthropic.Anthropic().messages.create(model=os.getenv("MODEL", "claude-sonnet-4-6"), max_tokens=1500, messages=[{"role": "user", "content":
            "Rate how well each job fits this candidate, 0-100, with a reason under 15 words. Reply with JSON only: "
            '[{"i":0,"score":80,"reason":"..."}]\n\nCV:\n' + user.cv_text[:5000] + "\n\nTARGET ROLES: " + (user.roles or "") + "\n\nJOBS:\n" + listing}])
        for r in json.loads(re.search(r"\[.*\]", msg.content[0].text, re.S).group()):
            j = jobs[int(r["i"])]; j["score"] = int(0.4 * j["score"] + 0.6 * int(r["score"])); j["reason"] = str(r["reason"])[:200]
    except Exception as e: log.warning("AI re-rank failed: %s", e)

# ---------- 3. Draft ----------
def draft_letter(user, job):
    if ai_on():
        try:
            import anthropic
            msg = anthropic.Anthropic().messages.create(
                model=os.getenv("MODEL", "claude-sonnet-4-6"), max_tokens=700,
                messages=[{"role": "user", "content":
                    f"Write a concise, professional cover letter (under 250 words) for {user.name} applying for "
                    f"'{job.title}' at {job.company}. Use only facts in the CV. Do not invent qualifications.\n\n"
                    f"CV:\n{user.cv_text[:6000]}\n\nJOB:\n{job.description[:3000]}"}])
            return msg.content[0].text
        except Exception as e: log.warning("LLM draft failed: %s", e)
    return (f"Dear Hiring Manager,\n\nI am writing to apply for the {job.title} role at {job.company}. "
            f"My background, summarised in the attached CV, aligns closely with the requirements of the position.\n\n"
            f"I would welcome the opportunity to discuss how I can contribute to your team.\n\nYours sincerely,\n{user.name}")

# ---------- 4. Apply / notify ----------
def send_email(to, subject, body, reply_to=None):
    if demo.on(): log.info("demo mode: email to %s not sent", to); return False
    host, usr, pwd = os.getenv("SMTP_HOST"), os.getenv("SMTP_USER"), os.getenv("SMTP_PASS")
    if not (host and usr and pwd): log.info("SMTP not configured; skipped email to %s", to); return False
    m = EmailMessage(); m["From"], m["To"], m["Subject"] = usr, to, subject
    if reply_to: m["Reply-To"] = reply_to
    m.set_content(body)
    with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", 587))) as s:
        s.starttls(); s.login(usr, pwd); s.send_message(m)
    return True

def apply_to_job(user, job):
    """Emails the application if the listing has a contact email; otherwise flags it for manual apply."""
    if job.contact_email and (send_email(job.contact_email, f"Application: {job.title} - {user.name}", job.letter, user.email) or demo.on()):
        job.status = "applied"
        db.session.add(FollowUp(user_id=user.id, company=job.company, contact_email=job.contact_email,
                                note=f"Follow up on {job.title}", due=date.today() + timedelta(days=7)))
    else:
        job.status = "manual"
    db.session.commit()

# ---------- Daily run ----------
def run_agent_for_user(user):
    plan = PLANS[user.active_plan]
    queries = [r.strip() for r in (user.roles or "").split(",") if r.strip()][:3]
    if not queries or not user.cv_text: return 0
    seen, fresh = {j.url for j in Job.query.filter_by(user_id=user.id)}, []
    for q in queries:
        for j in fetch_jobs(q):
            if j["url"] not in seen: seen.add(j["url"]); fresh.append(j)
    if not fresh: return 0
    score_all(user, fresh)
    top = sorted(fresh, key=lambda j: j["score"], reverse=True)[:25]
    if plan["ai_rank"]: ai_rerank(user, top[:10]); top.sort(key=lambda j: j["score"], reverse=True)
    month = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    used = Job.query.filter(Job.user_id == user.id, Job.found_at >= month, Job.letter != "").count()
    for j in top:
        job = Job(user_id=user.id, contact_email=(EMAIL_RE.search(j["description"]) or [None])[0], **j)
        if job.score >= 40 and used < plan["letters"]:
            job.letter, job.status, used = draft_letter(user, job), "drafted", used + 1
        db.session.add(job); db.session.commit()
        if job.status == "drafted" and user.apply_mode == "auto" and "auto" in plan["modes"] and job.score >= user.auto_threshold:
            apply_to_job(user, job)
    send_email(user.email, f"{len(top)} new job matches", "Open your dashboard to review them, then spend 10 minutes on interview practice in the Learn section.")
    return len(top)

def run_all():
    for u in User.query.all():
        if PLANS[u.active_plan]["auto_search"]: run_agent_for_user(u)

def check_reminders():
    now = datetime.now()
    for i in Interview.query.filter(Interview.reminded.is_(False), Interview.when > now, Interview.when < now + timedelta(hours=24)):
        u = db.session.get(User, i.user_id)
        send_email(u.email, f"Interview reminder: {i.company}", f"{i.role} at {i.company} on {i.when:%A %d %b, %H:%M}.\n{i.notes}")
        i.reminded = True
    for f in FollowUp.query.filter(FollowUp.done.is_(False), FollowUp.due <= date.today()):
        u = db.session.get(User, f.user_id)
        if f.contact_email and PLANS[u.active_plan]["auto_followup"] and u.apply_mode != "draft":
            send_email(f.contact_email, "Following up on my application", f"Dear Team,\n\nI am following up on my application. "
                       f"I remain very interested and would be glad to provide anything further.\n\nKind regards,\n{u.name}", u.email)
        else:
            send_email(u.email, f"Time to follow up: {f.company}", f.note or "Follow up with this organisation.")
        f.done = True
    soon = datetime.utcnow() + timedelta(days=3)
    for u in User.query.filter(User.plan != "free", User.expiry_notified.is_(False), User.plan_expires > datetime.utcnow(), User.plan_expires < soon):
        send_email(u.email, "Your Jobwise plan ends soon", f"Your {PLANS[u.plan]['name']} plan ends on {u.plan_expires:%d %b %Y}. "
                   "It will not renew automatically. Log in and open Plan to renew.")
        u.expiry_notified = True
    db.session.commit()
