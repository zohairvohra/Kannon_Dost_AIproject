---
description: How to build, edit, and run the Kanoon Dost app entirely inside Antigravity
---

# Kanoon Dost — Antigravity-Only Workflow

All steps below are done inside Antigravity. No VS Code terminal needed.

---

## 1. Activate the Virtual Environment & Install Dependencies

// turbo
Run this once to set up the Python environment:
```powershell
cd C:\Desktop\Zohair && python -m venv env && .\env\Scripts\activate && pip install pytesseract pillow ollama gradio
```

---

## 2. Edit Code

Just tell Antigravity what to change in `app.py`.
Antigravity will edit the file directly using its file editing tools.
You never need to open VS Code.

Example requests:
- "Change the prompt to also check for missing clauses"
- "Add Urdu language support to OCR"
- "Show a separate box for raw OCR text"

---

## 3. Run the App

// turbo
```powershell
cd C:\Desktop\Zohair && .\env\Scripts\activate && python app.py
```

This will open a browser tab at http://127.0.0.1:7860 automatically.
Ollama must already be installed and running in the background (it auto-starts after install).

---

## 4. Stop the App

Tell Antigravity: "Stop the app" and it will terminate the running process.
Or just close the browser tab — the app keeps running until you stop the terminal process.

---

## 5. Install a New Python Package

Tell Antigravity: "Install the package `xyz`" and it will run:
```powershell
cd C:\Desktop\Zohair && .\env\Scripts\activate && pip install xyz
```

---

## 6. Pull a New Ollama Model

// turbo
```powershell
ollama pull llama3.2
```

---

## Quick Reference

| You want to...          | Just say...                                      |
|-------------------------|--------------------------------------------------|
| Change AI prompt        | "Update the prompt to also check X"              |
| Add a UI element        | "Add a dropdown for document type"               |
| Fix an error            | "Got this error: [paste error]"                  |
| Run the app             | "Run the app"                                    |
| Install a package       | "Install [package name]"                         |
| Check installed packages| "List installed packages"                        |
