<<<<<<< HEAD
# 🌐 LinguaSwift: Language Translation Tool

> CodeAlpha Artificial Intelligence Internship · **Task 1**

A clean, responsive web app that translates text between 45+ languages. Users type text, choose source and target languages, and get the translation instantly, with copy-to-clipboard and text-to-speech.

## Problem Statement
Language barriers make it hard to read, write and communicate across regions. A simple, fast translation interface helps users understand content in their own language without switching between tools.

## Objectives
- Provide a UI where the user enters text and selects source and target languages.
- Send the text to a translation API and display the result clearly.
- Add usability features: copy button, text-to-speech, language swap, history.
- Handle errors (empty input, network failure, rate limits) gracefully.

## Features
| Feature | Details |
|---|---|
| Translation | 45+ languages, plus **auto-detect** for the source language |
| Swap languages | One click to reverse direction (moves the translation into the input) |
| Copy button | Copies the translation to the clipboard |
| Text-to-speech | Listen to the original or translated text (browser Web Speech API) |
| Character counter | Live count with a 5000-character limit |
| History | Last 8 translations, stored in the browser (click to reload) |
| Shortcut | `Ctrl + Enter` to translate |
| Responsive UI | White and soft-blue design, works on desktop and mobile |

## Technologies Used
- **Frontend:** HTML5, CSS3, JavaScript (vanilla)
- **Backend:** Python, Flask
- **Translation API:** Google Translate via the [`deep-translator`](https://pypi.org/project/deep-translator/) library (**no API key required**)
- **Config:** python-dotenv

## System Architecture
```
Browser (index.html + script.js)
        │  POST /api/translate  {text, source, target}
        ▼
Flask app (app.py)  ── validates input ──►  translator.py
        ▲                                        │
        │  JSON {translation} / {error}          ▼
        └───────────────────────────────  Google Translate (deep-translator)
```

## Project Structure
```
CodeAlpha_TranslationTool/
├── app.py              # Flask routes and request validation
├── translator.py       # Translation logic, language list, error handling
├── test_app.py         # Automated tests
├── requirements.txt
├── .env.example        # Sample settings (copy to .env)
├── .gitignore
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## Installation (Windows PowerShell)
```powershell
cd CodeAlpha_TranslationTool
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
If activation is blocked, run once:
```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

## Run
```powershell
python app.py
```
Open **http://127.0.0.1:5000** in your browser. An internet connection is required to translate.

## Run the Tests
```powershell
python test_app.py
```

## API Reference
**`POST /api/translate`**
```json
{ "text": "Hello", "source": "auto", "target": "ta" }
```
Success: `{ "translation": "வணக்கம்" }`. Error: `{ "error": "message" }` with status 400 or 500.

**`GET /api/languages`** returns `{ "languages": [{ "name": "Tamil", "code": "ta" }, ...] }`.

## Screenshots
_Add your screenshots here after running the app._
```
![Home](screenshots/home.png)
![Translation result](screenshots/result.png)
```

## Results
- Correctly translates between all supported language pairs, with auto-detection of the source.
- Invalid input (empty, too long, unsupported language) returns a clear error message.
- Network failures and rate limits show friendly messages instead of crashing.

## Future Enhancements
- Official Google Cloud Translation or Microsoft Translator API (with API key in `.env`).
- Voice input (speech-to-text) and document/file translation.
- Detected-language display and favorites.
- Dark mode.

## Notes
- The free Google endpoint is intended for light usage; heavy traffic may trigger rate limits.
- Never commit your `.env` file. It is already listed in `.gitignore`.

## Author
**Srinidhi M (Moham)** · [GitHub](https://github.com/srinidhi-mohan3176) · [LinkedIn](https://linkedin.com/in/srinidhi-m1)

Built as part of the **CodeAlpha AI Internship**.
=======
# CodeAlpha_TranslationTool
>>>>>>> 5176fbacc5dbe2424f1f15ed2c76efa49c2d2234
