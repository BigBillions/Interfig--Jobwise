# Architecture

```mermaid
flowchart LR
    U[Job seeker] -->|browser or installed app| W[Flask web app]
    W --> DB[(SQLite database)]
    S[Daily scheduler 07:00] --> A[Job agent]
    W -->|Search now| A
    A -->|1 search| J[Job sources: Remotive, Arbeitnow, RSS feeds]
    A -->|2 rank| M[TF-IDF matching + optional Claude re-rank]
    A -->|3 draft| L[Cover letters: Claude or template]
    A -->|4 apply by permission| E[Email to employer]
    A --> DB
    W --> B[Billing]
    B -->|card| F[Flutterwave, verified server-side]
    B -->|bank transfer| AD[Admin approval]
    W --> LN[Learn: courses, interview practice, virtual lab]
    LN -->|optional| C[Claude coach, daily limit]
```

| Module | Responsibility |
|---|---|
| `app.py` | Routes, sign-in, two-factor login, password reset, profile, tracker, demo mode, scheduler |
| `agent.py` | Search, scoring, letter drafting, applying, reminders, follow-ups |
| `billing.py` | Plans, Flutterwave card payments, bank transfers, admin approval |
| `learn.py`, `learn_content.py` | Courses, quizzes, interview practice, six virtual labs (rule-marked, never executes user code) |
| `demo.py` | One-click sandbox accounts with bundled sample jobs |
| `plans.py` | Plan limits and prices; naira prices follow the dollar price at one exchange rate |
| `models.py` | Database tables |

## Request flow for the daily search
1. The scheduler (or "Search now") calls `run_agent_for_user`.
2. Jobs are fetched, de-duplicated by URL, scored 0 to 100, and sorted.
3. Paid plans get an AI re-rank of the top 10 with a short reason.
4. Letters are drafted within the plan's monthly limit.
5. Depending on the user's permission level, the agent stops at drafts, waits for approval, or applies automatically above the user's score threshold.
6. Applications with a contact email are sent, and a follow-up is booked 7 days later.
