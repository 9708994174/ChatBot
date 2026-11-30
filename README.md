# AERIS — Aerospace Intelligence by AeroBay

AERIS is an aerospace information and exploration assistant by AeroBay. It provides conversational guidance across aviation, flight, space, aerospace engineering, and AeroBay's experiential STEM/STEAM learning programs. The interface includes Groq-powered answers, a curated aerospace fallback, voice input/read-aloud where the browser supports them, and conversation history stored locally in the user's browser.

## Capabilities

- Explain flight, aircraft systems, propulsion concepts, satellites, orbits, drones, aerospace materials, weather, and career areas.
- Answer questions about AeroBay's publicly described programs, including aerospace, aeromodelling, space science, robotics, AI, electronics, design, and prototyping.
- Format answers with headings, steps, and readable equations.
- Continue conversations using browser-local history.
- Use microphone dictation and answer read-aloud in supported browsers.
- Use a curated response library when Groq is unavailable or not configured.

AERIS does not replace engineering documentation, certified operational guidance, or professional judgement. It does not provide instructions for hazardous real-world aircraft, propulsion, fuel, pressure, or chemical builds. AI-generated content can be inaccurate; verify technical and operational details with authoritative sources.

## Run locally

Requirements: Python 3.10+, internet access to install packages, and an optional Groq API key.

1. Create and activate a virtual environment:
   - Windows PowerShell: `py -m venv .venv` then `.venv\\Scripts\\Activate.ps1`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
2. Install dependencies: `python -m pip install -r requirements.txt`
3. Optional: create `.env` in the project root and set `GROQ_API_KEY` and `GROQ_MODEL`. Never commit this file or expose the key in client-side code.
4. Start locally with `python app.py`, or run production-style with `gunicorn --bind 0.0.0.0:8000 app:app` on a compatible platform.
5. Open `http://127.0.0.1:5000` when using the local development command.

## Deploy on Render

The entire application is a Flask/Jinja web app, so deploy frontend and API together as one Render Web Service.

1. Connect the GitHub repository to Render and create a Blueprint from `render.yaml`.
2. Deploy the `aeris-aerospace` service. The Blueprint installs `requirements.txt` and starts Gunicorn on Render's assigned `$PORT`.
3. In the Render service's **Environment** settings, add `GROQ_API_KEY` to enable AI answers. `GROQ_MODEL` defaults to `openai/gpt-oss-20b` in the Blueprint. Save and deploy the environment changes.
4. Without a Groq key, the service remains available using the local aerospace response library.
5. Verify `/`, `/chat`, `/history`, and a question sent to `/api/chat` after deployment.

Do not change Render's start command to `unicorn`; the executable is named `gunicorn`. The configured command is `gunicorn --bind 0.0.0.0:$PORT app:app`.

## Configuration

| Variable | Required | Purpose |
| --- | --- | --- |
| `GROQ_API_KEY` | No | Enables Groq-generated answers. Keep this secret and set it in the server environment. |
| `GROQ_MODEL` | No | Groq model ID. Default: `openai/gpt-oss-20b`. |
| `PORT` | Platform-provided | HTTP port used when running Flask directly. |
| `FLASK_DEBUG` | No | Enables Flask debug mode only when explicitly set to `1`, `true`, or `yes`; leave off in production. |

## Data and privacy

Conversation history is stored in the browser's local storage on the current device; it is not stored in a server-side database. When Groq is enabled, in-scope user questions are sent to Groq to generate answers. Do not enter secrets, sensitive personal information, or confidential company data. The local `.env` file is ignored by Git.

## Project structure

- `app.py` — Flask routes, Groq integration, input scope/safety checks, and fallback content.
- `templates/` — AERIS home, conversation, and history pages.
- `static/` — responsive visual design, chat/voice behavior, and browser-local history.
- `render.yaml` — Render Blueprint for production deployment.
- `requirements.txt` — Python dependencies.
