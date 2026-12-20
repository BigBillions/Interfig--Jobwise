"""Plan catalogue. Prices are per 30 days. Dollar prices are the source of truth; naira prices are
worked out from NGN_PER_USD (set in .env) so the two always stay equivalent."""
import os
NGN_PER_USD = float(os.getenv("NGN_PER_USD", "1500"))
PLANS = {
    "free": dict(name="Free", usd=0, ngn=0, letters=7, coach_daily=5, auto_search=False, modes=("draft",), ai_rank=False, auto_followup=False,
                 perks=["Manual job search", "7 drafted letters a month", "Interview and follow-up tracker", "Courses, interview practice and virtual lab", "5 AI coaching reviews a day"]),
    "pro": dict(name="Pro", usd=4, ngn=0, letters=60, coach_daily=25, auto_search=True, modes=("draft", "approve"), ai_rank=True, auto_followup=False,
                perks=["Automatic daily search", "60 drafted letters a month", "AI fit ranking with reasons", "Apply after your approval", "Follow-up reminders", "25 AI coaching reviews a day"]),
    "premium": dict(name="Premium", usd=10, ngn=0, letters=9999, coach_daily=50, auto_search=True, modes=("draft", "approve", "auto"), ai_rank=True, auto_followup=True,
                    perks=["Everything in Pro", "Unlimited drafted letters", "Auto-apply to strong matches", "Follow-up emails sent for you", "50 AI coaching reviews a day"]),
}
for _p in PLANS.values():
    _p["ngn"] = int(round(_p["usd"] * NGN_PER_USD, -2))  # nearest 100 naira

def currency(user): return "NGN" if user.country == "NG" else "USD"
def amount_for(plan, cur, term="monthly"):
    base = PLANS[plan][cur.lower()]
    return base * 10 if term == "annual" else base  # annual = 2 months free
