# AeroBay Aero Explorer — aerospace learning chatbot

A student-focused aerospace and STEM chatbot inspired by AeroBay's publicly described hands-on school learning themes. This is an **independent demo, not an official AeroBay service**. It uses **HTML**, **CSS**, **JavaScript**, and **Python + Flask**. The server asks Groq for in-scope answers when configured; if Groq is unavailable, a topic-specific local fallback responds. Tutor responses render sanitized Markdown and readable text math.

## What the students will learn

- How a browser displays a page made from HTML and CSS.
- How JavaScript responds to a form submission and sends JSON to a server.
- How a Python Flask route receives a request and returns JSON.
- How an API key stays on the server and is not sent to the browser.
- How an aerospace-focused local `if`-statement chatbot can be a backup when an API is unavailable.
- How Markdown can format answers and why returned HTML must be sanitized.
- How browser speech recognition can turn a spoken question into text, and speech synthesis can read an answer aloud.
- How browser local storage can save chat history without an account or server-side database.
- How to test, improve, and safely share a small web project.

## Run the project

You need Python 3.10 or newer, internet access while installing packages, and a Groq API key to use AI answers. Python 3.10+ is required for the `str | None` type-hint syntax used in `app.py`. Groq offers an API free tier, but usage limits can change; when the key is absent or the API errors or reaches a limit, the built-in local replies are used instead. Voice input depends on browser support and microphone permission; typing remains available in every browser.

1. Open this project folder in VS Code.
2. Open **Terminal → New Terminal**.
3. Create and activate a virtual environment:
   - Windows PowerShell: `py -m venv .venv` then `.venv\Scripts\Activate.ps1`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install dependencies: `python -m pip install -r requirements.txt`
5. To enable Groq, create a local `.env` file in the project root containing `GROQ_API_KEY=your-key` and `GROQ_MODEL=openai/gpt-oss-20b`. Get the key from the Groq console and keep it private; `.env` is ignored by Git. This step is optional—the aerospace fallback works without a key.
6. Start the website: `python app.py`
7. Open `http://127.0.0.1:5000` in a browser.
8. To stop the local server, focus the terminal and press **Ctrl+C**.

If PowerShell prevents environment activation, use the environment's Python directly: `.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.venv\Scripts\python.exe app.py`.

If you don't add an API key, the site still runs using the local rule-based fallback. To change the model, update `GROQ_MODEL` in `.env` to a model available to your Groq account. The default is `openai/gpt-oss-20b`; available models and free-tier quotas can change.

## Deploy the whole app on Render

**Recommended for this project:** use one Render Web Service for both the Flask API and the HTML/CSS/JavaScript pages. The templates use Flask/Jinja, so deploying only the frontend to Vercel would require splitting the frontend and configuring cross-origin API access. A single Render service is simpler and needs no CORS setup.

1. Push this repository to GitHub and sign in to Render.
2. In Render, choose **New → Blueprint**, connect this repository, and select the `main` branch. Render reads `render.yaml` and proposes the `aerobay-aero-explorer` web service.
3. Apply the Blueprint and wait for the first deploy. It installs `requirements.txt` and starts Gunicorn bound to `0.0.0.0:$PORT`.
4. The Groq key is optional. Without it, the aerospace fallback works. To enable AI answers, open the service's **Environment** settings in Render, add `GROQ_API_KEY`, paste the key there, save, and redeploy. Never put the key in `render.yaml` or GitHub.
5. Open the service's `onrender.com` URL and test the home page, **Start exploring**, a safe aerospace question, and History. Browser microphone permission is needed for voice input.

The included [render.yaml](render.yaml) configures the Python service, health check, Gunicorn start command, and default model. If you specifically want Vercel for the frontend, the project first needs a frontend/API split; do not deploy the current Jinja templates as a static Vercel site unchanged.

If the Render log says `Running 'python app.py'` and then reports that it only opened a port on `localhost`, Render is using a Dashboard start-command override instead of the Blueprint command. In **Render → your service → Settings → Build & Deploy**, change **Start Command** to `gunicorn --bind 0.0.0.0:$PORT app:app`, save, and redeploy. The development command `python app.py` is also configured to bind to Render's `PORT`, but Gunicorn is the recommended production server. The debugger is off unless `FLASK_DEBUG=1` is explicitly set.

## What this tutor covers

- Flight basics, wings and lift, the four forces of flight, aircraft parts, and propellers.
- Rockets and satellites at a conceptual level, orbits, drones, composites, aviation weather, aerospace careers, robotics, and safe classroom paper-glider experiments.
- AeroBay's public school-program themes: hands-on STEM/STEAM, learning spaces, practical curriculum, educators, projects, and program support.
- Current AeroBay pricing, schedules, contacts, and program availability are not guessed. Check the official company website for current details.
- Off-topic questions are redirected to aerospace/STEM. Requests for instructions to build or operate hazardous real aircraft, drones, engines, fuel systems, pressurized devices, or dangerous battery/chemical setups are refused. Students are directed to an adult and safe paper or simulation alternatives.

## How the pieces connect

1. `templates/index.html` is the landing page; its **Get started** link opens `/chat` without login.
2. `templates/chat.html` provides the conversation interface, typing area, and voice controls.
3. `templates/history.html` lists conversations saved in this browser.
4. `static/styles.css` styles all three pages and their responsive layouts.
5. `static/chat.js` sends messages to `/api/chat`, supports speech input/read-aloud, and saves conversations in `localStorage`.
6. `static/history.js` reads, opens, and deletes locally saved conversations.
7. `app.py` checks topic scope and physical safety before asking Groq; it uses the aerospace `make_reply()` fallback when Groq is unavailable. Chat history is stored in this browser only, not on the Python server.

## A classroom build sequence

This can be taught as a series of short lessons. Students should change one thing, save, refresh, and observe what changed.

### Lesson 1 — Plan the conversation

Ask students: Who is the chatbot for? What topics can it help with? What should it say when it does not understand? Sketch the page and write three example question-and-answer pairs. Remind students not to put personal details into a classroom demo.

### Lesson 2 — Make the HTML skeleton

In `templates/index.html`, find the landing page's `<main>` section. Point out the hero and the **Start learning** link. The conversation interface is in `templates/chat.html`; its History button opens a side drawer next to **New conversation**. Explain that HTML gives content meaning and structure; it does not decide the response.

### Lesson 3 — Style it with CSS

Open `static/styles.css`. Change a color in `:root`, then adjust a spacing or border-radius value. Resize the browser to see the mobile layout. CSS controls how the structure looks; the media query changes details for smaller screens.

### Lesson 4 — Add the browser interaction

In `static/chat.js`, trace the `submit` event. JavaScript reads the input and calls `fetch('/api/chat', ...)`. It also handles microphone dictation, read-aloud controls, and saving conversation turns in browser storage. User text is inserted with `textContent`; saved answer markup is filtered through a browser allowlist before display.

### Lesson 5 — Build the local Python fallback

Open `app.py`. Flask serves the landing page at `/`, the chat page at `/chat`, and history at `/history`. The `/api/chat` route receives a POST request. It checks safety and scope before contacting Groq. `make_reply()` converts the message to lowercase and checks for aerospace/STEM keywords with `if` statements. Add a safe new topic branch and test it.

### Lesson 6 — Connect Groq safely

Explain that an API lets the Python server ask another service for an answer. `ask_groq()` sends an in-scope student's question to Groq. The key is read from `.env` on the Python server; it must never be placed in HTML or JavaScript. The route redirects off-topic questions and blocks risky real-world build instructions before the API call. Discuss why the program catches API errors and uses the aerospace fallback when the key is missing, a quota is reached, or the network is down. Students should use a teacher-provided key or their own authorized key and never share it.

### Lesson 7 — Test and improve

Try **Get started**, an unknown topic, an empty submission, and a long message. Test voice input if the browser supports it and allow microphone access only for the local app. Start a conversation, open History from the chat page, then reopen and delete a saved chat. Ask students to explain the trip from the form, to JavaScript, to Python, and back.

## Student challenges

1. Add a **history** topic with a friendly study tip.
2. Add another suggestion button in the HTML and give it a `data-prompt` value.
3. Add a branch for a new keyword in `make_reply()`.
4. Make a response clearer for a beginner by adding a short example.
5. Add a counter showing how many messages have been sent.
6. Let the student choose a favorite subject and use it in the welcome response.
7. Make a short flowchart of the route: receive input → validate → choose reply → return JSON.

## Teacher notes

- AI-generated answers can be incorrect or inappropriate. Treat them as suggestions and verify important facts with trusted class materials or a teacher.
- AeroBay facts here are limited to public descriptions of its school learning ecosystem. This student demo is not endorsed by AeroBay and must not be presented as an official company tool.
- Use adult supervision for hands-on activities. The chatbot is configured to avoid actionable guidance for dangerous aircraft, drone, engine, fuel, pressure, battery, or chemical builds.
- The Groq free tier is subject to rate limits and model availability; it is not unlimited. Local fallback replies still work when Groq is unavailable.
- Never commit, screenshot, share, or put the API key in browser code. `.env` is ignored by Git; do not remove that protection.
- Conversations are saved in browser local storage on the current device; there is no login or server-side history. Do not collect student names, contact details, or sensitive information.
- Voice input uses the browser's speech-recognition feature where available; microphone permissions and browser support vary. Read-aloud uses speech synthesis where available.
- Flask's `debug=True` is for local learning only. Do not expose this development server to the public internet.
- The interface uses a font stack with system fallbacks, so it remains usable without downloading fonts.

## Project map

- `app.py` — Flask routes, input checks, and chatbot rules.
- `templates/index.html` — landing page.
- `templates/chat.html` — conversation page and voice controls.
- `templates/history.html` — local conversation history page.
- `static/styles.css` — visual styling and responsive behavior.
- `static/chat.js` — chat requests, voice input/read-aloud, and local history persistence.
- `static/history.js` — history list rendering and delete actions.
- `render.yaml` — Render Blueprint for deploying the full Flask app.
- `requirements.txt` — Python packages needed to run the app.
