# Agrosentry Farmer Web App

A web application to assist farmers with crop management, monitoring, and decision support. This repository includes a web UI, server-side Flask app, static assets, templates and a chatbot interface to interact with users for queries and recommendations.

---

## Overview

Agrosentry Farmer Web App provides farmers with tools to manage farm records, monitor field conditions, and receive recommendations. The project includes:

- A Flask backend (`app.py`) serving pages and APIs.
- HTML templates and static assets for the frontend (`templates/`, `static/`).
- A chatbot interface for conversational interaction (templated UI + backend route).
- Basic data storage and demonstration features for farm operations.

> Note: This README is written based on the current repository structure (`app.py`, `templates/`, `static/`). If any routes or filenames differ, adjust the commands/paths below accordingly.

---

## Features

- Farmer dashboard and pages (templated HTML served by Flask)
- Chatbot interface for natural language queries and guidance
- Static frontend assets (CSS/JS) in `static/`
- Simple setup using Python and Flask (requirements listed in `requirements.txt`)

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Flask (Python) |
| Frontend | HTML templates (Jinja2), CSS, JavaScript |
| Chatbot UI | Template under `templates/` and JavaScript in `static/` |
| Dependencies | See `requirements.txt` |

---

## Quick Start (local)

1. Clone the repository:
```bash
git clone https://github.com/akilesh234/AgrosentryFarmerWebApp.git
cd AgrosentryFarmerWebApp
```

2. Create and activate virtual environment:
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the Flask app:
```bash
# Linux / macOS
export FLASK_APP=app.py
export FLASK_ENV=development
flask run

# Windows (PowerShell)
$env:FLASK_APP = 'app.py'
$env:FLASK_ENV = 'development'
flask run
```

5. Open your browser at `http://127.0.0.1:5000/` and explore the app. The chatbot interface is available under the chat page (look for a `chat` or `bot` route / template in `templates/`).

---

## Chatbot Interface (Details & Usage)

The repository contains a conversational chatbot UI implemented with an HTML template plus JavaScript to send/receive messages. Typical architecture used here:

1. **Frontend UI**: Template (for example `templates/chat.html`) renders the chat window and sends user messages to the backend via `fetch` or `XMLHttpRequest`.
2. **Backend endpoint**: Flask route (for example `/chat` or `/bot`) receives the message, processes it and returns a JSON response.
3. **Processing logic**: The backend may use rule-based responses, heuristic logic, or call an ML/NLP model or external API depending on the implementation in `app.py`.
4. **Message flow**: Client → POST to backend → backend computes response → JSON returned → client updates chat UI.

If you want to extend the chatbot:
- Add intent handling or small dialogue management in `app.py`.
- Connect to an NLP model or a hosted LLM API for richer answers.
- Persist chat logs (CSV / simple DB) for analytics and training.

---

## Project Structure (expected)

```
AgrosentryFarmerWebApp/
├─ app.py
├─ requirements.txt
├─ templates/
│  ├─ index.html
│  ├─ chat.html         # chatbot UI (name may vary)
│  └─ ...               # other templates
├─ static/
│  ├─ css/
│  ├─ js/
│  └─ images/
└─ .gitignore
```

---

## Customization Tips

- To change the chatbot route, open `app.py` and update the Flask route decorator for the chat endpoint.
- To change frontend behavior, edit the JavaScript in `static/js/` (the file that handles sending messages to the backend).
- To connect the bot to a better NLP model, add a helper function in `app.py` that calls a model (local or remote) and returns the result as JSON.

---

## Troubleshooting

- If Flask does not start, ensure `FLASK_APP` is set to `app.py` and your virtual environment is activated.
- If CSS/JS aren't loading, confirm `static/` path is correct and templates use `url_for('static', filename='...')`.
- For issues with chatbot responses, inspect backend logs (console where Flask runs) to debug errors or exceptions.

---

## Contributors

- Akilesh J S 

---

## References

- Flask documentation: https://flask.palletsprojects.com/
- Jinja2 templating: https://jinja.palletsprojects.com/
- Best practices for conversational UI design and lightweight chatbots.

---

### Repository link
https://github.com/akilesh234/AgrosentryFarmerWebApp
