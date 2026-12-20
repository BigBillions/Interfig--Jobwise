"""Learning content: courses, quizzes, interview questions and lab tasks. Plain data, easy to extend."""
def L(title, body): return dict(title=title, body=body)

TRACKS = {
 "va": dict(name="Virtual assistant and customer support", keywords=["assistant", "customer", "support", "admin", "scheduling", "inbox", "service"],
  blurb="Run inboxes, calendars and customer conversations for clients anywhere.",
  lessons=[
   L("What a virtual assistant does", "A virtual assistant (VA) handles tasks remotely so a client can focus on their business: managing email and calendars, booking travel, data entry, research and answering customers.\n\nClients pay for three things above all: reliability, clear communication and confidentiality. Do what you said you would, update people before they ask, and never share client information.\n\nCommon tools: Google Workspace or Microsoft 365, Zoom, and a task board such as Trello or Notion."),
   L("Writing replies customers trust", "Use four steps: acknowledge the feeling, own the problem, act with a clear next step and time, then close politely.\n\nExample: 'I'm sorry your order is late. I'll check with the courier now and email you by 3pm today.'\n\nKeep sentences short. Avoid blame ('your fault') and stiff phrases ('as per our policy'). Always give a timeframe."),
   L("Working across time zones", "State the time zone every time (for example 10am WAT). Offer two options instead of asking 'when suits you?'. Confirm the final time in writing and send a calendar invite.\n\nKeep a shared task board and send a short end-of-day summary: done, in progress, blocked. This builds trust faster than anything else.")],
  quiz=[("Best opening to an upset customer?", ["Calm down, it is not our fault", "I'm sorry about the delay, and I'll sort it out now", "Please read our policy", "We are busy this week"], 1, "Acknowledge the feeling and own the fix."),
        ("When proposing a meeting across time zones you should:", ["Give one time with no zone", "Offer two options and state the time zone", "Wait for them to choose", "Use only your own clock"], 1, "Two options plus a stated zone avoids confusion."),
        ("Which quality do clients value most in a VA?", ["Reliability and confidentiality", "Always working late", "Using slang", "Avoiding questions"], 0, "Trust is the product."),
        ("After solving a problem you should:", ["Close the chat silently", "Confirm it is resolved and invite further questions", "Ask for a rating first", "Forward them elsewhere"], 1, "Confirming closes the loop.")]),
 "data": dict(name="Data analysis (Excel and Python)", keywords=["data", "analyst", "analysis", "excel", "sql", "python", "reporting", "dashboard"],
  blurb="Clean, summarise and explain data with spreadsheets, then step up to Python.",
  lessons=[
   L("Spreadsheet foundations", "Data sits in rows (records) and columns (fields). Start with the core functions: SUM, AVERAGE, COUNT, MAX, MIN.\n\nConditional functions answer real questions: SUMIF adds values that meet a condition, COUNTIF counts them. Example: =SUMIF(A2:A9,\"Lagos\",B2:B9) totals the sales in Lagos.\n\nKeep one header row, one record per row, and no blank rows inside the data."),
   L("Cleaning and checking data", "Dirty data gives wrong answers. Always keep a copy of the raw file, then check for duplicates, blanks, numbers stored as text, odd spellings (Lagos, lagos, LAGOS) and outliers.\n\nSanity-check totals against a number you trust before sharing results."),
   L("From numbers to a story", "Follow the chain: question, analysis, chart, one-sentence insight. Use a line chart for change over time, a bar chart to compare groups, and avoid 3D or crowded pie charts.\n\nNext step: Python with pandas. read_csv loads a file, groupby summarises it, and plot draws a chart. The ideas are the same as in Excel.")],
  quiz=[("Which formula adds the values in B2:B9?", ["=SUM(B2:B9)", "=ADD(B2:B9)", "=TOTAL(B2:B9)", "=PLUS(B2:B9)"], 0, "SUM is the core addition function."),
        ("SUMIF is used to:", ["Add values that meet a condition", "Count blank cells", "Sort data", "Delete duplicates"], 0, "It sums only the rows that match your criteria."),
        ("Before cleaning a messy dataset you should:", ["Overwrite the original", "Keep a copy of the raw data", "Delete odd rows", "Hide columns"], 1, "Never lose the original."),
        ("Best chart for change over time:", ["Line chart", "Pie chart", "3D donut", "Word cloud"], 0, "Lines show trends clearly.")]),
 "mkt": dict(name="Digital marketing and social media", keywords=["marketing", "social media", "content", "seo", "campaign", "brand", "community", "ads"],
  blurb="Plan content, write captions that get action and measure what works.",
  lessons=[
   L("Know your audience and offer", "Before posting, answer four questions: who is this for, what problem do they have, what are we offering, and where do they spend time?\n\nOne post, one message. A clear offer to a specific audience beats a vague post to everyone."),
   L("Writing captions that get action", "A strong caption has a hook (first line), a benefit, and one call to action such as 'Order today' or 'DM us'. Add 2 to 5 relevant hashtags and keep it short.\n\nMention something local when it fits, such as the city or the days the offer runs. Read it aloud: if it sounds like an advert nobody believes, rewrite it."),
   L("Measuring what works", "Key numbers: impressions (times shown), reach (people), CTR = clicks / impressions, conversion rate = sales / clicks, CPA = spend / conversions.\n\nTest one change at a time (headline, image or audience) so you know what caused the result. Review weekly and keep what works.")],
  quiz=[("CTR is calculated as:", ["Clicks / impressions", "Spend / clicks", "Reach / followers", "Sales / spend"], 0, "Click-through rate."),
        ("A strong caption includes:", ["A hook and one clear call to action", "Only hashtags", "A long story with no ask", "Just the logo"], 0, "Give people one next step."),
        ("To test an ad properly you:", ["Change many things at once", "Change one thing at a time", "Never measure", "Copy a rival exactly"], 1, "Otherwise you cannot tell what worked."),
        ("CPA stands for:", ["Cost per acquisition", "Clicks per ad", "Content posting average", "Customer page access"], 0, "What you pay to win one customer.")]),
 "it": dict(name="IT support and cybersecurity", keywords=["it support", "helpdesk", "help desk", "network", "security", "cyber", "technician", "systems"],
  blurb="Fix problems methodically and keep people safe from common attacks.",
  lessons=[
   L("How IT support works", "Support follows a lifecycle: log the ticket, ask questions, reproduce the problem, fix or escalate, confirm with the user, and document the solution.\n\nGood support is patient and clear. Explain steps in plain words and never make the user feel foolish."),
   L("Troubleshooting networks", "Work from the bottom up. 1) Cable or Wi-Fi connected? 2) Does the computer have an IP address (ipconfig)? 3) Can it reach the router (ping the gateway)? 4) Can it reach the internet by number (ping 8.8.8.8)? 5) Can it resolve names (nslookup)?\n\nIf pinging a number works but names fail, the problem is DNS."),
   L("Security basics and phishing", "Use long, unique passwords with multi-factor authentication, keep software updated, and back up important files.\n\nPhishing red flags: a sender address that does not match the company, urgency or threats, a generic greeting, links to unrelated sites and unexpected attachments. Do not click. Report it.")],
  quiz=[("First check when a PC cannot get online:", ["Reinstall the OS", "Check the cable or Wi-Fi connection", "Buy a new router", "Change the password"], 1, "Start with the simplest layer."),
        ("Pinging 8.8.8.8 works but websites fail by name. Likely cause:", ["DNS problem", "Dead cable", "Faulty screen", "No power"], 0, "Numbers work, names do not."),
        ("A strong password setup is:", ["Long, unique, with MFA", "Your birthday", "Same everywhere", "password123"], 0, "Unique and protected by MFA."),
        ("An unexpected email demands urgent payment. You should:", ["Click to check", "Report it and do not click", "Reply with your details", "Forward it to colleagues"], 1, "Report, never click.")]),
}

INTERVIEW = {
 "general": [("Tell me about yourself.", "experience|skills|role|background"), ("Why do you want to work remotely?", "focus|communicat|discipline|time|trust"),
             ("How do you manage your time without supervision?", "schedule|plan|deadline|update|priorit"), ("Describe a mistake and what you learned.", "learn|fix|improv|changed"),
             ("Why should we hire you?", "skill|result|value|experience")],
 "va": [("Tell me about a time you handled several urgent tasks at once.", "priorit|deadline|organis|organiz|calendar|checklist"), ("How would you handle an angry customer?", "apolog|listen|solution|follow"),
        ("How do you keep client information confidential?", "confiden|password|access|permission"), ("Which tools do you use to stay organised?", "trello|notion|calendar|excel|sheets|asana")],
 "data": [("How would you check a dataset for errors before analysis?", "duplicate|blank|missing|outlier|validate"), ("Explain SUMIF and when you would use it.", "condition|criteria|range|sum"),
          ("Describe a time your analysis changed a decision.", "insight|recommend|chart|decision"), ("How do you present findings to a non-technical audience?", "simple|chart|story|summary")],
 "mkt": [("How would you grow a small business's Instagram?", "audience|content|consistent|engage|hashtag"), ("Which metrics matter for a paid ad, and why?", "ctr|conversion|cpa|reach|roi"),
         ("Tell me about a campaign that underperformed. What did you change?", "test|data|adjust|learn"), ("How do you plan a month of content?", "calendar|theme|schedule|audience")],
 "it": [("Walk me through troubleshooting a user who cannot connect to the internet.", "ping|ipconfig|dns|cable|router|gateway"), ("How do you explain a technical problem to a non-technical user?", "simple|patient|steps|jargon"),
        ("What would you do if you received a suspected phishing email?", "report|click|sender|verify|link"), ("How do you prioritise tickets?", "urgent|impact|sla|priority")],
}

TABLE = {"A": ["Lagos", "Abuja", "Kano", "Lagos", "Abuja", "Lagos", "Kano", "Abuja"], "B": [120000, 85000, 64000, 98000, 112000, 76000, 58000, 91000]}
LABS = {
 "support-reply": dict(track="va", type="text", title="Reply to an upset customer", words=(40, 150),
  brief="A customer wrote: 'I paid NGN 12,000 for my order three days ago and nothing has arrived. This is unacceptable.' Write the reply you would send.",
  rubric=[("Apologises or shows empathy", r"sorry|apolog|understand|frustrat", "Open by acknowledging how they feel.", True),
          ("Takes ownership", r"\bI('ll| will| have|'m)\b|let me", "Say what you will do, not what 'we' might do.", True),
          ("Gives a next step with a time", r"within \d|today|tomorrow|by (mon|tues|wednes|thurs|fri)day|by \d|hours?", "Name a concrete next step and when.", True),
          ("Avoids blame and stiff phrases", r"your fault|policy states|as per our|unfortunately you", "Remove blaming or formal-sounding phrases.", False),
          ("Closes politely", r"thank|regards|sincerely|best wishes", "End with thanks and an offer to help further.", True)]),
 "va-reschedule": dict(track="va", type="text", title="Reschedule a meeting by email", words=(30, 120),
  brief="Your client in London must move tomorrow's 10am WAT call with a supplier. Write the email to the supplier.",
  rubric=[("Apologises briefly", r"sorry|apolog|regret", "One short apology is enough.", True),
          ("Offers two time options", r"(?s)\d{1,2}(:\d{2})?\s?(am|pm).*\d{1,2}(:\d{2})?\s?(am|pm)", "Offer two specific times, not an open question.", True),
          ("Names the time zone", r"WAT|GMT|UTC|CET|EST|time ?zone", "Always state the time zone.", True),
          ("Asks for confirmation", r"confirm|let me know|which (one|works)", "Ask them to confirm one option.", True),
          ("Closes politely", r"thank|regards|sincerely", "Finish with thanks.", True)]),
 "excel-formulas": dict(track="data", type="formula", title="Excel formula lab", table=TABLE,
  brief="Sales data is in A2:B9 (A = region, B = sales in naira). Type a formula for each task. Supported: SUM, AVERAGE, COUNT, MAX, MIN, COUNTIF, SUMIF.",
  tasks=[("Total of all sales", "=SUM(B2:B9)"), ("Average sale", "=AVERAGE(B2:B9)"), ("Total sales in Lagos", '=SUMIF(A2:A9,"Lagos",B2:B9)'), ("Number of sales in Abuja", '=COUNTIF(A2:A9,"Abuja")')]),
 "mkt-caption": dict(track="mkt", type="text", title="Write an Instagram caption", words=(10, 60),
  brief="A Lagos coffee shop is offering 20% off on weekdays from 8am to 11am. Write the Instagram caption.",
  rubric=[("Mentions the 20% offer", r"20\s?%|20 percent", "State the offer clearly.", True),
          ("Has a call to action", r"visit|order|dm|tap|come|call|click|book|grab|try", "Tell people exactly what to do next.", True),
          ("Uses at least 2 hashtags", r"(?s)#\w+.*#\w+", "Add 2 to 5 relevant hashtags.", True),
          ("Mentions place or days", r"lagos|weekday|monday|tuesday|wednesday|thursday|friday", "Add the location or when the offer runs.", True)]),
 "it-network": dict(track="it", type="terminal", title="Network troubleshooting terminal",
  brief="A user says 'the internet is down'. Run commands to find out why, then choose your diagnosis.",
  answer="DNS server problem", options=["Faulty cable or Wi-Fi", "Router or gateway down", "DNS server problem", "Internet provider outage"],
  cmds={"ipconfig": "IPv4 Address . . . : 192.168.1.23\nDefault Gateway . : 192.168.1.1\nDNS Server . . . . : 10.0.0.99", "ping 127.0.0.1": "Reply from 127.0.0.1: time<1ms (4 of 4 received)",
        "ping 192.168.1.1": "Reply from 192.168.1.1: time=2ms (4 of 4 received)", "ping 8.8.8.8": "Reply from 8.8.8.8: time=38ms (4 of 4 received)",
        "ping google.com": "Ping request could not find host google.com. Please check the name and try again.", "nslookup google.com": "Server: 10.0.0.99\nDNS request timed out.",
        "nslookup google.com 8.8.8.8": "Server: 8.8.8.8\nName: google.com\nAddress: 203.0.113.10"}),
 "it-phishing": dict(track="it", type="checklist", title="Spot the phishing email",
  brief="Tick every sign that this email is suspicious.",
  email="From: PayPa1 Security <security@paypa1-support.com>\nSubject: URGENT: account locked\n\nDear customer,\nYour account will be closed in 24 hours unless you verify now.\nClick http://secure-login.example-verify.net/paypal to confirm.\nOpen the attached file Invoice.exe for details.",
  options=[("The sender address does not match the real company", 1, "paypa1-support.com is a lookalike domain."), ("It threatens closure within 24 hours", 1, "Urgency is a pressure tactic."),
           ("It opens with 'Dear customer'", 1, "Real companies usually use your name."), ("The link goes to an unrelated website", 1, "Check where a link really goes before clicking."),
           ("It has an unexpected .exe attachment", 1, "Executable attachments can install malware."), ("The email has a logo at the top", 0, "Logos are easy to copy. On its own it proves nothing."),
           ("It arrived on a weekday morning", 0, "Timing is not a reliable sign.")]),
}

def suggest_track(text):
    t = (text or "").lower(); scores = {k: sum(w in t for w in v["keywords"]) for k, v in TRACKS.items()}
    k = max(scores, key=scores.get); return k if scores[k] else None
