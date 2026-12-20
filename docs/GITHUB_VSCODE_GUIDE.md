# Jobwise: VS Code, GitHub and HTTPS guide

## Part 1. Install the tools (once)
1. **Python 3.11 or newer**: python.org/downloads. On Windows, tick "Add Python to PATH".
2. **Git**: git-scm.com/downloads (accept the defaults).
3. **VS Code**: code.visualstudio.com.
4. In VS Code, open Extensions (Ctrl+Shift+X) and install **Python** (Microsoft).
5. Create a free account at github.com.

## Part 2. Open and run the project in VS Code
1. Unzip `jobagent.zip`.
2. VS Code: **File > Open Folder** and choose the `jobagent` folder. Click "Yes, I trust the authors".
3. Open the terminal: **Terminal > New Terminal** (Ctrl+`).
4. Create a virtual environment:
   - Windows: `python -m venv .venv` then `.venv\Scripts\Activate.ps1`
     (if blocked, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then retry)
   - Mac/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
5. Choose the interpreter: Ctrl+Shift+P, type **Python: Select Interpreter**, pick the one inside `.venv`.
6. Install packages: `pip install -r requirements.txt`
7. Make your settings file: copy `.env.example` to `.env` (`copy .env.example .env` on Windows, `cp .env.example .env` on Mac/Linux). Open `.env` and set at least `SECRET_KEY` (any long random text).
8. Run: `python app.py`, then open http://127.0.0.1:5000 and register.

To stop the app press Ctrl+C. Next time, only steps 4 (activate) and 8 are needed.

## Part 3. Put the project on GitHub
1. On github.com click **+ > New repository**. Name it `jobwise`, choose **Private**, and leave "Add a README" **unticked**. Click Create.
2. Copy the repository address shown (looks like `https://github.com/YOURNAME/jobwise.git`).
3. In the VS Code terminal, tell Git who you are (once):
   ```
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   ```
4. Upload the project:
   ```
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/YOURNAME/jobwise.git
   git push -u origin main
   ```
5. A browser window asks you to sign in to GitHub. Approve it. If asked for a password in the terminal, use a **Personal Access Token** (GitHub > Settings > Developer settings > Personal access tokens) instead of your password.
6. Refresh the repository page. Confirm that **`.env` is not listed**. It is ignored on purpose because it holds your secrets. Never remove it from `.gitignore`.

**Day to day:** edit files, then in the terminal run `git add .`, `git commit -m "what you changed"`, `git push`. You can also use the **Source Control** icon (Ctrl+Shift+G) in VS Code: type a message, click Commit, then Sync Changes.

Keep the repository **private**: this is a commercial product.

## Part 4. Go live with HTTPS (VPS + Docker + Caddy)
Caddy gets a free certificate and renews it for you. You need a domain name and a small Linux server (any VPS provider, Ubuntu 22.04 or newer).

1. **Point your domain at the server.** In your domain's DNS settings add an **A record**: name `jobs` (or `@`), value = your server's IP address. Wait a few minutes.
2. **Install Docker on the server** (follow docs.docker.com/engine/install/ubuntu). Open ports 80 and 443 in the server firewall.
3. **Get the code** on the server:
   ```
   git clone https://github.com/YOURNAME/jobwise.git
   cd jobwise
   cp .env.example .env
   nano .env
   ```
   Fill in: `SECRET_KEY` (long random text), `DOMAIN` (e.g. `jobs.yourdomain.com`), `ADMIN_EMAIL`, the `SMTP_*` email settings, the `FLW_*` Flutterwave keys, the `BANK_*` details and optionally `ANTHROPIC_API_KEY`.
   Generate a secret with: `python3 -c "import secrets; print(secrets.token_hex(32))"`
4. **Start it:** `docker compose up -d --build`
5. Open `https://jobs.yourdomain.com`. The padlock should appear within a minute.
6. **Flutterwave:** in your dashboard, Settings > Webhooks, set the URL to `https://jobs.yourdomain.com/webhooks/flutterwave` and the secret hash to the same value as `FLW_WEBHOOK_HASH` in `.env`.
7. **Make a test payment** in each currency and confirm the plan activates.

**Updating later:** on your laptop commit and push. On the server run `git pull` then `docker compose up -d --build`.
**Logs:** `docker compose logs -f app`. **Restart:** `docker compose restart`.
**Backup:** your database lives in a Docker volume. Back it up regularly, for example:
`docker run --rm -v jobwise_app_data:/data -v "$PWD":/backup alpine tar czf /backup/jobwise-db.tgz /data`
(the volume name starts with the folder name, check it with `docker volume ls`).

Hosting platforms such as Render or Railway also provide HTTPS automatically. If you use one, set `APP_ENV=production` and the other `.env` values as environment variables, and use `gunicorn wsgi:app -w 1 --threads 4` as the start command. Keep it to one worker so the daily search runs once.

## Part 5. Common problems
| Problem | Fix |
|---|---|
| `python` not found | Reinstall Python and tick "Add to PATH", or use `py` on Windows |
| `ModuleNotFoundError` | The virtual environment is not active, or run `pip install -r requirements.txt` |
| "Set a long random SECRET_KEY" | Production mode needs a real `SECRET_KEY` in `.env` |
| Cannot log in locally after setting `APP_ENV=production` | Do not set it on your laptop. It forces HTTPS |
| No emails arrive | Check the `SMTP_*` values. Gmail needs an app password |
| Padlock does not appear | DNS has not reached the server yet, or ports 80/443 are closed |
| Database errors after upgrading | Delete `instance/jobagent.db` (this erases data) or add Flask-Migrate |
