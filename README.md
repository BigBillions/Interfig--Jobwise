# Interfig Jobwise

**An AI-assisted job discovery, application preparation and career-readiness platform.**

Developed by **Interfig Resource Global Ltd.** as a capstone prototype for assessment and demonstration.

[View the source repository](https://github.com/BigBillions/Interfig--Jobwise) · [Architecture](docs/ARCHITECTURE.md) · [Security notes](SECURITY.md) · [License](LICENSE)

## Project overview

Jobwise is designed to help job seekers spend less time searching across job boards and preparing repetitive applications, while improving their readiness for interviews.

The prototype brings job discovery, CV-to-job matching, cover-letter drafting, application tracking and learning activities into one workspace. It is intended to support job seekers in Nigeria and people pursuing remote opportunities.

Jobwise does **not** create jobs or guarantee interviews, employment, or successful applications. Its purpose is to make the job-search process more organised and help users prepare stronger applications.

## The problem

Job seekers often have to:
- Search multiple job boards and sources separately.
- Decide which vacancies are relevant to their skills and experience.
- Rewrite application letters for different roles.
- Keep track of applications, interviews and follow-ups.
- Prepare for interviews without structured practice.

These disconnected activities can take time and make it harder for applicants to stay organised.

## Proposed solution

Jobwise combines the following capabilities in one platform:

| Capability | What the prototype does |
|---|---|
| Job discovery | Retrieves listings from supported sources, including Remotive, Arbeitnow and optional RSS feeds. |
| Job matching | Uses TF-IDF text similarity, target roles and location preferences to produce a match score. |
| Optional AI re-ranking | Can use the Anthropic Claude API to re-rank selected matches and provide short reasons when configured. |
| Cover-letter drafting | Produces a tailored draft using the candidate profile and job description. Claude is optional; a template fallback is available. |
| Application controls | Supports draft-only, approval-first and plan-controlled automatic application modes. |
| Application tracking | Records job status and supports interview and follow-up tracking. |
| Career learning | Includes learning tracks, quizzes, interview practice and virtual labs. |
| Account security | Includes password hashing, login lockout, email verification, optional two-factor authentication, CSRF protection and per-user data checks. |
| Plans and payments | Includes Free, Pro and Premium plan logic, Flutterwave card payment integration and manual bank-transfer approval. Payment processing is disabled in demo mode. |

## How the job-matching workflow works

1. A user creates an account and provides a CV or CV text, target roles and preferred locations.
2. Jobwise retrieves listings from configured sources.
3. The system removes listings already seen by that user.
4. A TF-IDF similarity score is calculated, with additional weight for target-role and location matches.
5. If the relevant paid-plan and API settings allow it, Claude can re-rank selected results.
6. Jobwise drafts a cover letter within the user's plan limits.
7. The application follows the user's selected permission mode. Automatic application is subject to plan permissions and the configured match-score threshold.
8. Interviews and follow-ups can be recorded and tracked.

**Important:** Many listings do not provide a contact email. Where no suitable contact email is available, the prototype marks the application for manual action rather than claiming that an application was sent.

## Demo mode

The repository includes a demo mode intended for safe evaluation.

When `DEMO_MODE=1`:
- Visitors can use the sample-data demonstration flow.
- Bundled sample job listings are used.
- Real emails and payments are disabled.
- External job-source calls are bypassed for the sample-job flow.
- AI use is disabled by default to avoid unexpected API costs.

The sample organisations and vacancies are fictional demonstration data. They are not real vacancies and must not be treated as live job opportunities.

A hosted public demo URL has not yet been added to this repository. The current public deliverable is the source code and local demo setup described below.

## Run Jobwise locally

### Requirements

- Python 3.12 recommended (the Docker image and GitHub Actions workflow use Python 3.12).
- Git.
- Internet access to install Python packages.

### Setup

Clone this repository:

```bash
git clone https://github.com/BigBillions/Interfig--Jobwise.git
cd Interfig--Jobwise
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell, activate it with:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies and create a local environment file:

```bash
pip install -r requirements.txt
cp .env.example .env
```

On Windows PowerShell, use:

```powershell
Copy-Item .env.example .env
```

The example environment file enables demo mode. Start the application:

```bash
python app.py
```

Then open `http://127.0.0.1:5000` and choose **Try the live demo** on the landing page to explore the sample-data workflow. The wording in the interface refers to the in-app demonstration; it does not mean the application is hosted publicly.

Do not put real credentials in source files. Keep local secrets in `.env`, which is excluded by `.gitignore`. Never commit your real `.env` file.

## Suggested evaluation walkthrough

1. Open the landing page and start the demo sandbox.
2. Review the sample job matches and their scores.
3. Open a sample job and inspect its drafted application letter.
4. Review the profile settings and application permission modes.
5. Explore the learning tracks, quizzes and interview practice.
6. Try the virtual labs.
7. Review the interview and follow-up tracker.
8. Inspect the plan page. In demo mode, payment processing is disabled.

## Technology

- **Backend:** Python, Flask and Flask blueprints.
- **Database:** Flask-SQLAlchemy with SQLite as the default local database.
- **Matching:** scikit-learn TF-IDF and cosine similarity.
- **Optional language model:** Anthropic Claude API.
- **Scheduling:** APScheduler.
- **Payments:** Flutterwave integration, with server-side transaction verification.
- **Security:** Flask-WTF CSRF protection, Flask-Login, Werkzeug password hashing, PyOTP and Flask-Talisman.
- **Deployment packaging:** Docker, Gunicorn and Caddy.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the module breakdown and request flow.

## Testing

Install the development dependencies and run the test suite:

```bash
pip install -r requirements-dev.txt
pytest -q
```

A GitHub Actions workflow is configured to run the tests on pushes and pull requests. The test suite and deployment environment should be checked again before any production launch.

## Current prototype limitations

This is a capstone prototype, not a production employment service. Known limitations include:

- Job coverage depends on the supported feeds and any RSS sources configured by the operator.
- Some job listings do not provide a contact email, so those applications require manual submission.
- Baseline matching is text-based and may not understand context as well as a human recruiter.
- AI re-ranking and AI-generated content require a configured API key and may incur usage costs.
- The default SQLite and single-worker deployment setup is suitable for development and a small pilot, not high-concurrency production use.
- Real-world user testing, broader job-source validation, production monitoring, data-protection review and legal review remain necessary.
- A hosted demonstration URL and authentic application screenshots have not yet been added.

## Roadmap

Potential next steps after capstone assessment:
- Validate matching quality with a diverse set of consented, anonymised CV and vacancy examples.
- Add and verify more relevant Nigerian and international job sources.
- Improve accessibility, mobile usability and application feedback.
- Conduct a controlled pilot and measure relevant outcomes such as relevant matches, applications completed and interview invitations.
- Complete security, privacy, payment and legal reviews before production use.

## Project ownership and use

Interfig Jobwise is developed by **Interfig Resource Global Ltd.** The repository includes a project-specific assessment license. Please read [LICENSE](LICENSE) before using or redistributing any part of the source code.
