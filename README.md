# Interfig Jobwise (prototype v0.1)

**An AI job-search assistant for Nigerians and remote workers.** Every morning it finds jobs, ranks them against your CV, writes the cover letters,
and applies only as far as you allow. A free Learn section adds courses, interview practice and a virtual lab, so people can get *ready* for the jobs they find.

*Developed by Interfig Resource Global Ltd.* Submitted for assessment. See [LICENSE](LICENSE): view and evaluate only, no commercial reuse.

## The problem
Official unemployment figures look low, but most work is informal and many people are underemployed. Job seekers lose time scrolling job boards,
send generic applications, and arrive at interviews unprepared. Jobwise attacks that **access and readiness gap**. It does not claim to create jobs.

## What it does
| | |
|---|---|
| **Find** | Daily search of remote and Nigerian sources; ranked 0 to 100 against the CV |
| **Apply** | Tailored letter per job; three permission levels: draft only, approve first, auto-apply above a score |
| **Track** | Interview dates with reminders; automatic follow-ups |
| **Learn (free)** | 4 courses (customer support, data analysis, digital marketing, IT support), interview practice with feedback, 6 virtual labs |
| **Pay** | Free, Pro (N6,000 or $4 a month), Premium; card via Flutterwave or bank transfer; plans never auto-renew |
| **Trust** | Two-factor login, email confirmation, data download and account deletion, Terms and Privacy pages |

## Try it in 2 minutes (no keys, no sign-up)
```bash
git clone https://github.com/<your-account>/<this-repo>.git
cd <this-repo>
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env  (demo mode is ON in the example)
python app.py                      # open http://127.0.0.1:5000
```
Click **Try the live demo**. You get a private sandbox with sample jobs, ranked and with letters drafted.

**Suggested walkthrough**
1. Open the top-ranked job and read the letter. Edit it and choose *Approve and apply* (simulated in demo mode).
2. Open **Profile and settings** and see the three permission levels.
3. Open **Learn**, finish a lesson, take the quiz, then try the **Excel formula lab** and the **network terminal**.
4. Try **Interview practice**: answer a question and read the feedback.
5. Open **Interviews and follow-ups** and **Plan** to see the tracker and pricing.
6. Download your data from Profile and settings.

In demo mode jobs are bundled samples, and emails, payments and AI are switched off, so nothing real is sent or charged. Live-demo link: **[add your hosted URL]**.

## Run the tests
```bash
pip install -r requirements-dev.txt
pytest -q          # 14 tests: sign-in, 2FA, password reset, payments, matching, labs, demo sandbox
```
They run automatically on every push through GitHub Actions.

## Technology
Python and Flask, SQLite, scikit-learn (matching), APScheduler (daily jobs), the Claude API (optional letters, re-ranking and coaching),
Flutterwave (cards), Docker with Caddy for automatic HTTPS. Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Security notes: [SECURITY.md](SECURITY.md).

## Honest limits of this prototype
- Tested automatically, but not yet run with real users or on a live server.
- Job sources are free feeds. Many listings have no contact email, so auto-apply reaches only some jobs.
- Matching is keyword-based, a good first pass but not perfect.
- One server and SQLite suit a pilot, not thousands of simultaneous users.
- Store billing for Google Play and Apple, an in-app "change password" button, and full legal review of Terms and Privacy are still to do.

## Roadmap
Pilot with 500 job seekers for 90 days and measure applications sent, interviews won and jobs landed. Then add more Nigerian job sources,
store billing for the mobile apps, employer and training-partner features, and more courses.

## Deploying for real
Set `DEMO_MODE=0`, fill in the other values in `.env`, and follow [docs/GITHUB_VSCODE_GUIDE.md](docs/GITHUB_VSCODE_GUIDE.md) (Part 4) and
[docs/PUBLISHING_AND_APP_STORES.md](docs/PUBLISHING_AND_APP_STORES.md).
