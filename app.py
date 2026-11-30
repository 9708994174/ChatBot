"""AeroBay Aero Explorer: an aerospace learning chatbot for students."""

import os
import re

import bleach
from dotenv import load_dotenv
from flask import Flask, current_app, jsonify, render_template, request
from groq import Groq
import markdown

load_dotenv()
app = Flask(__name__)
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
ALLOWED_HTML_TAGS = {
    "a", "blockquote", "br", "code", "em", "h2", "h3", "h4", "hr", "li",
    "ol", "p", "pre", "strong", "table", "tbody", "td", "th", "thead", "tr", "ul",
}
OFF_TOPIC_REPLY = (
    "I'm here to explore aerospace and STEM learning with you. Ask about flight, aircraft, "
    "space, satellites, drones, aerospace careers, or a safe classroom project."
)
SAFETY_REPLY = (
    "I can't give instructions for building, modifying, launching, or operating real aircraft, "
    "drones, engines, fuel systems, pressurized devices, or hazardous battery and chemical setups. "
    "Please ask a teacher or trusted adult to guide any hands-on activity. I can explain the science "
    "or suggest a paper model or computer simulation instead."
)
AEROSPACE_TOPICS = (
    "aerobay", "aero bay", "aerospace", "aviation", "aircraft", "airplane", "airplanes",
    "aeroplane", "aeroplanes", "flight", "flying", "wing", "wings", "airfoil", "lift", "drag",
    "thrust", "propeller", "fuselage", "tailplane", "rudder", "rocket", "satellite", "space",
    "orbit", "drone", "uav", "aeromodelling", "composite", "carbon fiber", "meteorology",
    "weather", "wind", "aerospace engineer", "aerospace career", "pilot", "avionics", "robotics",
    "robot", "automation", "sensor", "stem", "steam", "paper glider", "paper airplane", "glider",
    "spacecraft", "space science", "engineering project",
)
RISKY_BUILD_TARGETS = (
    "rocket", "drone", "uav", "aircraft", "airplane", "aeroplane", "helicopter", "engine",
    "propellant", "fuel system", "pressure vessel", "pressurized", "high voltage", "battery pack",
    "chemical propellant", "explosive", "igniter", "jet engine", "rocket motor",
)
BUILD_ACTIONS = (
    "build", "make", "assemble", "modify", "repair", "wire", "test", "launch", "operate",
    "pilot", "fly", "construct", "install", "ignite", "pressurize", "fuel",
)


def ask_groq(message: str) -> str | None:
    """Ask Groq for a clear student-friendly answer, or return None if unavailable."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return None

    try:
        client = Groq(api_key=api_key, timeout=15.0, max_retries=0)
        completion = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are AeroBay Aero Explorer, a friendly aerospace and STEM learning guide for "
                        "children and secondary-school students. Use clear, age-accessible language, explain "
                        "new terms, and teach ideas step by step with practical examples. Connect learning "
                        "to exploration, design, building, testing, and improving projects. "
                        "Format answers as clean Markdown: give a direct "
                        "one-sentence answer first, then use a short heading and numbered steps or bullets "
                        "when they improve clarity. Bold key terms. Keep simple answers brief and avoid "
                        "unneeded sections. For math, write equations in readable Unicode/plain text (for "
                        "example: x = (−b ± √(b² − 4ac)) / 2a); never output LaTeX commands or delimiters "
                        "such as \\(, \\[, or $$ because this chat does not render LaTeX. Encourage learning "
                        "rather than simply doing schoolwork. For company questions, only describe AeroBay's "
                        "publicly described school programs as hands-on STEM/STEAM learning that can include "
                        "aerospace, space science, aeromodelling, drones, robotics, AI, electronics, design, "
                        "and prototyping. Do not invent product availability, pricing, schedules, or promises. "
                        "This is an independent student demo, not an official AeroBay service. For anything "
                        "current or school-specific, direct the user to AeroBay's official website. Never ask "
                        "for personal or sensitive information. For physical activities, recommend adult "
                        "supervision and safe, low-risk materials; do not provide dangerous rocket, battery, "
                        "chemical, or high-pressure build instructions."
                    ),
                },
                {"role": "user", "content": message},
            ],
            temperature=0.6,
            max_tokens=500,
        )
        answer = completion.choices[0].message.content
        return answer.strip() if answer and answer.strip() else None
    except Exception as error:
        # A missing key, network issue, quota limit, or API error uses local rules below.
        current_app.logger.warning(
            "Groq request failed (%s); using the local fallback.", type(error).__name__
        )
        return None


def make_reply(message: str) -> str:
    """Return an aerospace/STEM learning answer when Groq is unavailable."""
    text = message.lower().strip()

    if any(word in text for word in ("hello", "hi", "hey", "good morning")):
        return (
            "Welcome to **AeroBay Aero Explorer**!\n\n"
            "Ask me about aircraft, flight, space, satellites, drones, engineering, or a safe project idea."
        )

    if any(word in text for word in ("aerobay", "company", "what do you do", "about you")):
        if any(term in text for term in ("price", "pricing", "cost", "fee", "schedule", "timing", "phone", "contact", "address", "available", "availability", "current", "register", "enroll")):
            return (
                "I can't verify current AeroBay prices, schedules, contacts, or program availability. "
                "Please check the official AeroBay website for up-to-date information.\n\n"
                "This chatbot is an independent student demo, not an official AeroBay service."
            )
        return (
            "**AeroBay helps schools make STEM and STEAM learning hands-on.**\n\n"
            "Its public school-program information describes learning spaces, practical curriculum, "
            "educators, projects, and ongoing program support. Aerospace is one area students can explore, "
            "alongside topics such as space science, aeromodelling, drones, robotics, AI, electronics, "
            "design, and prototyping.\n\n"
            "This chatbot is an independent student demo inspired by those public learning themes, not an "
            "official AeroBay service. For current programs, visit [AeroBay](https://aerobay.in/)."
        )

    if any(word in text for word in ("four forces", "forces of flight", "forces on a plane", "forces on an aircraft")):
        return (
            "**Four main forces act on an airplane in flight.**\n\n"
            "1. **Lift** acts upward, created by the wings moving through air.\n"
            "2. **Weight** (gravity) pulls the airplane downward.\n"
            "3. **Thrust** pushes it forward, usually from engines or propellers.\n"
            "4. **Drag** is air resistance that acts against its motion.\n\n"
            "In steady, level flight, lift balances weight and thrust balances drag."
        )

    if any(word in text for word in ("lift", "wing", "airfoil", "how planes fly", "how an airplane flies", "how does a plane fly")):
        return (
            "**A wing helps an airplane fly by moving air and creating lift.**\n\n"
            "As a wing moves forward at a suitable angle, it guides air downward and creates a pressure "
            "difference around the wing. The resulting lift can balance the airplane's weight. The exact "
            "amount depends on wing shape, speed, and angle.\n\n"
            "A useful model is a paper glider: change one thing at a time, such as wing size, and compare "
            "how far it glides."
        )

    if any(word in text for word in ("aircraft parts", "parts of a plane", "parts of an airplane", "parts of an aircraft")):
        return (
            "**An airplane is a team of parts, each with a job.**\n\n"
            "- **Fuselage:** the main body that carries people or cargo.\n"
            "- **Wings:** help create lift.\n"
            "- **Tail:** helps keep the airplane stable and steer it.\n"
            "- **Control surfaces:** movable parts that help change direction.\n"
            "- **Engine and propeller, or jet engine:** provide thrust.\n"
            "- **Landing gear:** supports the airplane on the ground."
        )

    if any(word in text for word in ("propeller", "propellers")):
        return (
            "**A propeller makes thrust by pushing air backward.**\n\n"
            "Its spinning blades act like small rotating wings. They accelerate air behind the aircraft; "
            "the forward reaction helps move the aircraft ahead. Propeller shape and pitch affect how it works."
        )

    if any(word in text for word in ("rocket", "rockets", "space launch", "launch vehicle")):
        return (
            "**A rocket moves forward by pushing exhaust backward.**\n\n"
            "1. Its engine sends hot gas out of the back.\n"
            "2. The escaping gas pushes the rocket in the opposite direction.\n"
            "3. Rockets carry their own fuel and oxygen source, so they can work in space.\n\n"
            "For a safe classroom activity, make and test a paper glider or a paper model rocket. Real rocket "
            "engines and pressurized launch projects are not suitable for unsupervised student experiments."
        )

    if any(word in text for word in ("satellite", "satellites", "orbit", "orbital")):
        return (
            "**A satellite stays in orbit by continually falling around a planet.**\n\n"
            "Gravity pulls it toward Earth, while its sideways speed carries it forward. Together, these "
            "motions make a curved path around Earth instead of a straight fall to the ground. Satellites "
            "help with communication, navigation, weather observations, and science."
        )

    if any(word in text for word in ("drone", "drones", "uav", "uncrewed aircraft")):
        return (
            "**A drone is an aircraft that flies without a pilot sitting inside it.**\n\n"
            "Many small drones use sensors, motors, and a controller to stay balanced and change direction. "
            "If you fly one, ask an adult, follow local rules, stay away from airports, roads, crowds, and "
            "private spaces, and use only a safe open area."
        )

    if any(word in text for word in ("composite", "composites", "carbon fiber", "lightweight material")):
        return (
            "**A composite combines different materials to get useful properties.**\n\n"
            "For example, a strong fiber can be held in a surrounding material called a matrix. In aerospace, "
            "engineers study composites because some are strong for their weight. Real aircraft material "
            "choices also depend on safety, heat, cost, inspection, and repair."
        )

    if any(word in text for word in ("weather", "meteorology", "wind", "clouds", "atmosphere")):
        return (
            "**Weather matters to aircraft because air is always moving and changing.**\n\n"
            "Pilots and aviation teams pay attention to wind, clouds, visibility, temperature, and storms. "
            "Meteorologists use observations and instruments to understand these conditions. For a project, "
            "compare a weather forecast with what you observe outside—without flying anything."
        )

    if any(word in text for word in ("career", "careers", "job in aerospace", "jobs in aerospace", "become a pilot", "aerospace engineer")):
        return (
            "**Aerospace needs many kinds of curious problem-solvers.**\n\n"
            "People work as aerospace engineers, pilots, aircraft mechanics, avionics technicians, "
            "meteorologists, software developers, designers, researchers, and manufacturing specialists. "
            "A good first step is to explore math and science, build small safe projects, and notice which "
            "problems you enjoy solving."
        )

    if any(word in text for word in ("project", "activity", "experiment", "build", "challenge")):
        return (
            "**Try a safe paper-glider design challenge.**\n\n"
            "1. Fold two or three gliders from scrap paper.\n"
            "2. Change only one feature, such as wing width or nose fold.\n"
            "3. From the same safe indoor starting line, give each a gentle, similar throw.\n"
            "4. Measure the distance, record the results, and compare designs.\n"
            "5. Improve your design and explain what you changed.\n\n"
            "Keep throws away from faces, breakable objects, and people who are not participating; ask an adult "
            "to supervise."
        )

    if any(word in text for word in ("speed", "distance", "time", "how fast")):
        return (
            "**Speed tells you how much distance is covered in a given time.**\n\n"
            "### Formula\n\n"
            "speed = distance ÷ time\n\n"
            "For example, if a model glider travels 12 metres in 4 seconds, its average speed is "
            "12 ÷ 4 = **3 metres per second**. Always include the units."
        )

    if any(word in text for word in ("robot", "robotics", "sensor", "automation", "ai")):
        return (
            "**A robot uses instructions and parts to sense or act in the world.**\n\n"
            "A simple robotics project often combines a **controller** (the computer), **sensors** (inputs), "
            "and **motors** (outputs). A sensor can notice light or distance; a program decides what the robot "
            "should do next. Start with a kit and an adult or teacher's guidance."
        )

    if any(word in text for word in ("science", "stem", "steam", "aeromodelling", "aerospace")):
        return (
            "**Aerospace connects science, technology, engineering, and mathematics.**\n\n"
            "You can explore how wings create lift, how satellites orbit, how weather affects flight, or how "
            "engineers design and test a model. Which one would you like to unpack?"
        )

    if any(word in text for word in ("help", "what can you do", "topics")):
        return (
            "I can help you explore:\n\n"
            "- How airplanes fly and the forces of flight\n"
            "- Aircraft parts, propellers, and aerospace materials\n"
            "- Rockets, satellites, orbits, drones, and weather\n"
            "- Aerospace careers, robotics, and safe paper-model projects\n\n"
            "Choose one topic or tell me what you are curious about."
        )

    return OFF_TOPIC_REPLY


def is_aerospace_question(message: str) -> bool:
    """Keep the chatbot focused on AeroBay and aerospace/STEM learning."""
    text = message.lower()
    return any(topic in text for topic in AEROSPACE_TOPICS)


def is_risky_build_request(message: str) -> bool:
    """Reject actionable requests involving hazardous real aircraft or equipment."""
    text = message.lower()
    has_risky_target = any(target in text for target in RISKY_BUILD_TARGETS)
    has_build_action = any(action in text for action in BUILD_ACTIONS)
    asks_how_to = bool(re.search(r"\bhow\s+(?:do|can|to)\b|\binstructions\b|\bstep by step\b", text))

    safe_paper_activity = any(
        phrase in text for phrase in ("paper glider", "paper airplane", "paper aeroplane", "paper model")
    )
    explicitly_hazardous = any(
        phrase in text for phrase in (
            "engine", "fuel", "propellant", "chemical", "explosive", "igniter", "pressure vessel",
            "pressurized", "high voltage", "battery pack",
        )
    )
    if safe_paper_activity and not explicitly_hazardous:
        return False
    return has_risky_target and (has_build_action or asks_how_to)


def is_current_company_detail_request(message: str) -> bool:
    """Avoid guessing AeroBay-specific details not verified in public source material."""
    text = message.lower()
    asks_about_company = any(term in text for term in ("aerobay", "aero bay", "company", "program"))
    asks_current_detail = any(
        term in text for term in (
            "price", "pricing", "cost", "fee", "schedule", "timing", "phone", "contact",
            "address", "available", "availability", "current", "register", "enroll",
        )
    )
    return asks_about_company and asks_current_detail


def format_reply(reply: str) -> str:
    """Render Markdown to a small, sanitized set of HTML elements."""
    rendered = markdown.markdown(
        reply,
        extensions=["fenced_code", "sane_lists", "tables"],
    )
    return bleach.clean(
        rendered,
        tags=ALLOWED_HTML_TAGS,
        attributes={"a": ["href", "title"]},
        protocols={"http", "https", "mailto"},
        strip=True,
    )


@app.get("/")
def home():
    """Show the Study Room landing page."""
    return render_template("index.html")


@app.get("/chat")
def chat_page():
    """Open a new or saved conversation."""
    return render_template("chat.html")


@app.get("/history")
def history_page():
    """Show conversations saved in this browser."""
    return render_template("history.html")


@app.post("/api/chat")
def chat():
    """Validate a chat message and return a Groq or local-fallback reply."""
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    if not message:
        return jsonify({"error": "Please type a question first."}), 400
    if len(message) > 500:
        return jsonify({"error": "Please keep your question under 500 characters."}), 400

    if is_risky_build_request(message):
        reply = SAFETY_REPLY
    elif not is_aerospace_question(message):
        reply = OFF_TOPIC_REPLY
    elif is_current_company_detail_request(message):
        reply = make_reply(message)
    else:
        reply = ask_groq(message) or make_reply(message)
    return jsonify({"reply": reply, "reply_html": format_reply(reply)})


if __name__ == "__main__":
    # Render requires binding to all interfaces and the port it assigns.
    # Keep debug mode opt-in so deployment never exposes the debugger by default.
    debug = os.getenv("FLASK_DEBUG", "").lower() in {"1", "true", "yes"}
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=debug,
    )
