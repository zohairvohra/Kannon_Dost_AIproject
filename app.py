
# ============================================================
# Kanoon Dost - AI-Powered Legal Document Scanner
# Stack: Tesseract OCR + Ollama (Llama 3.2) + Gradio UI
# ============================================================

import pytesseract
from PIL import Image
import ollama
import gradio as gr
import os

# ============================================================
# WINDOWS: Tell Python where Tesseract is installed
# ============================================================
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


# ============================================================
# OCR: Extract text from an image file
# ============================================================
def extract_text_from_image(image, lang="eng") -> str:
    """Run Tesseract OCR on an image and return the extracted text."""
    if image is None:
        return ""
    try:
        text = pytesseract.image_to_string(image, lang=lang).strip()
        return text if text else "[No text detected in the image. Please try a clearer scan.]"
    except Exception as e:
        return f"[OCR Error] {str(e)}"


# ============================================================
# AI: Send extracted text to local Llama 3.2 for legal review
# ============================================================
def analyze_legal_text(extracted_text: str, doc_type: str, language: str) -> str:
    """Sends the extracted text to Ollama (Llama 3.2) for legal analysis."""
    if not extracted_text or "[OCR Error]" in extracted_text or "[No text detected" in extracted_text:
        return "Could not read text from the document. Please try a clearer scan."

    lang_instruction = (
        "Write your ENTIRE response in Urdu (Roman Urdu is acceptable)."
        if language == "Urdu"
        else "Write your ENTIRE response in simple, clear English — avoid legal jargon."
    )

    prompt = (
        f"You are a legal assistant specializing in Pakistani law.\n"
        f"The user has uploaded a **{doc_type}** document.\n"
        f"Here is the extracted text from the document:\n\n"
        f"---\n{extracted_text}\n---\n\n"
        f"Please perform the following analysis:\n\n"
        f"1. **Document Summary**: Give a 2-3 sentence plain-language summary of what this document is about.\n"
        f"2. **Unfair or One-Sided Clauses**: List any clauses that heavily favour one party. "
        f"   For each, explain WHY it is problematic in simple terms.\n"
        f"3. **Missing Protections**: Identify any standard protections or clauses that are missing "
        f"   (e.g., notice period, dispute resolution, liability limits).\n"
        f"4. **Overall Risk Level**: Rate the document as LOW / MEDIUM / HIGH risk for the signing party, "
        f"   with a one-sentence justification.\n"
        f"5. **Recommendations**: Give 2-3 actionable suggestions the user should ask for before signing.\n\n"
        f"IMPORTANT: {lang_instruction}\n"
        f"Use bullet points and clear section headings. Be concise and practical."
    )

    try:
        response = ollama.chat(
            model='llama3.2',
            messages=[{'role': 'user', 'content': prompt}]
        )
        return response['message']['content']
    except Exception as e:
        return (
            f" **Could not connect to Ollama.**\n\n"
            f"Make sure Ollama is installed and running:\n"
            f"- Install: https://ollama.com\n"
            f"- Run in terminal: `ollama serve`\n"
            f"- Pull model: `ollama pull llama3.2`\n\n"
            f"**Error details:** {str(e)}"
        )


# ============================================================
# Main Pipeline: Image → OCR → AI → Return Results
# ============================================================
def run_pipeline(image, doc_type, language, progress=gr.Progress()):
    if image is None:
        return " Please upload a document image first.", ""

    progress(0.1, desc="Reading document...")
    ocr_lang = "urd+eng" if language == "Urdu" else "eng"
    raw_text = extract_text_from_image(image, lang=ocr_lang)

    if not raw_text or "[OCR Error]" in raw_text:
        return raw_text, "Could not extract text — no AI analysis performed."

    progress(0.5, desc="Analysing with Llama 3.2...")
    analysis = analyze_legal_text(raw_text, doc_type, language)

    progress(1.0, desc="Done!")
    return raw_text, analysis


# ============================================================
# Custom CSS — Dark Mode, Pakistani Green Accent
# ============================================================
custom_css = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

* { font-family: 'Inter', sans-serif !important; }

body, .gradio-container {
    background: #0d1117 !important;
    color: #e6edf3 !important;
}

.gradio-container {
    max-width: 1100px !important;
    margin: 0 auto !important;
}

/* Header */
#header-box {
    background: linear-gradient(135deg, #01411C 0%, #00703c 50%, #01411C 100%);
    border-radius: 16px;
    padding: 32px 24px;
    text-align: center;
    margin-bottom: 8px;
    box-shadow: 0 8px 32px rgba(0, 112, 60, 0.3);
}

#header-box h1 {
    font-size: 2.4rem;
    font-weight: 700;
    color: #ffffff;
    margin: 0;
    letter-spacing: -0.5px;
}

#header-box p {
    color: rgba(255,255,255,0.82);
    font-size: 1rem;
    margin: 8px 0 0 0;
}

/* Panels */
.panel-card {
    background: #161b22 !important;
    border: 1px solid #30363d !important;
    border-radius: 12px !important;
    padding: 16px !important;
}

/* Upload area */
.upload-area {
    border: 2px dashed #30363d !important;
    border-radius: 12px !important;
    background: #0d1117 !important;
    transition: border-color 0.2s ease;
}
.upload-area:hover { border-color: #00703c !important; }

/* Buttons */
button.primary-btn, #scan-btn {
    background: linear-gradient(135deg, #00703c, #00a859) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    padding: 12px 28px !important;
    cursor: pointer !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 15px rgba(0, 112, 60, 0.35) !important;
}
#scan-btn:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(0, 112, 60, 0.5) !important;
}

/* Textboxes */
textarea, .gr-textbox textarea {
    background: #0d1117 !important;
    color: #e6edf3 !important;
    border: 1px solid #30363d !important;
    border-radius: 8px !important;
    font-size: 0.9rem !important;
    line-height: 1.6 !important;
}

/* Labels */
label span, .gr-form label {
    color: #8b949e !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.5px !important;
}

/* Dropdowns & Radio */
.gr-dropdown select, select {
    background: #161b22 !important;
    color: #e6edf3 !important;
    border: 1px solid #30363d !important;
    border-radius: 8px !important;
}

/* Status bar */
#status-bar {
    background: #161b22;
    border-left: 4px solid #00703c;
    border-radius: 0 8px 8px 0;
    padding: 10px 16px;
    font-size: 0.85rem;
    color: #8b949e;
    margin-top: 4px;
}

/* Risk badge colours in output */
.risk-low { color: #3fb950; }
.risk-medium { color: #d29922; }
.risk-high { color: #f85149; }

/* Footer */
#footer {
    text-align: center;
    color: #484f58;
    font-size: 0.78rem;
    margin-top: 24px;
    padding-bottom: 16px;
}
"""

# ============================================================
# Gradio UI
# ============================================================
with gr.Blocks(title="Kanoon Dost - AI Legal Scanner") as app:

    # ── Header ────────────────────────────────────────────────
    gr.HTML("""
    <div id="header-box">
        <h1>⚖️ Kanoon Dost</h1>
        <p>AI-Powered Legal Document Scanner &nbsp;·&nbsp; Powered by Tesseract OCR &amp; Llama 3.2</p>
        <p style="font-size:0.82rem; margin-top:6px; opacity:0.65;">
            Upload a rent agreement, stamp paper, or any contract — get an instant plain-language legal review.
        </p>
    </div>
    """)

    # ── Main Layout ───────────────────────────────────────────
    with gr.Row(equal_height=False):

        # Left Column — Upload + Settings
        with gr.Column(scale=1):
            gr.Markdown("### 📄 Upload Document")
            image_input = gr.Image(
                type="pil",
                label="Document Image",
                elem_classes=["upload-area"],
                height=280,
            )

            with gr.Group():
                doc_type = gr.Dropdown(
                    label="Document Type",
                    choices=[
                        "Rent Agreement",
                        "Employment Contract",
                        "Sale/Purchase Agreement",
                        "Stamp Paper / Affidavit",
                        "Partnership Deed",
                        "Loan Agreement",
                        "Other Legal Document",
                    ],
                    value="Rent Agreement",
                )

                language = gr.Radio(
                    label="Analysis Language",
                    choices=["English", "Urdu"],
                    value="English",
                    interactive=True,
                )

            scan_btn = gr.Button("🔍  Scan & Analyse", elem_id="scan-btn", variant="primary")

            gr.HTML("""
            <div id="status-bar">
                🟢 Ready &nbsp;·&nbsp; Ollama must be running locally &nbsp;·&nbsp;
                Model: <strong>llama3.2</strong>
            </div>
            """)

            gr.Markdown("""
            ---
            **How to use:**
            1. Take a clear photo / scan of your document
            2. Upload it above
            3. Choose the document type & language
            4. Hit **Scan & Analyse**

            > 🔒 Your document is processed **100% locally**. Nothing is sent to the cloud.
            """)

        # Right Column — Results
        with gr.Column(scale=2):
            gr.Markdown("### 🤖 AI Legal Analysis")
            analysis_output = gr.Markdown(
                value="*Your legal analysis will appear here after scanning...*",
                label="",
            )

            with gr.Accordion("📝 Raw OCR Text (click to expand)", open=False):
                ocr_output = gr.Textbox(
                    label="Extracted Text",
                    placeholder="The text extracted from your document will appear here...",
                    lines=12,
                    interactive=False,
                )

    # ── Footer ────────────────────────────────────────────────
    gr.HTML("""
    <div id="footer">
        Kanoon Dost v1.0 &nbsp;·&nbsp; For informational purposes only — not a substitute for professional legal advice.
        &nbsp;·&nbsp; Built with ❤️ for Pakistani citizens
    </div>
    """)

    # ── Event Binding ─────────────────────────────────────────
    scan_btn.click(
        fn=run_pipeline,
        inputs=[image_input, doc_type, language],
        outputs=[ocr_output, analysis_output],
    )


# ============================================================
# Launch
# ============================================================
if __name__ == "__main__":
    print("\n" + "="*55)
    print("  Kanoon Dost -- AI Legal Document Scanner")
    print("="*55)
    print("  >> Opening browser at http://127.0.0.1:7860")
    print("  >> Make sure Ollama is running: ollama serve")
    print("="*55 + "\n")

    app.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        inbrowser=True,
        css=custom_css,
        theme=gr.themes.Base(
            primary_hue=gr.themes.colors.green,
            neutral_hue=gr.themes.colors.slate,
            font=gr.themes.GoogleFont("Inter"),
        ),
    )
