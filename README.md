# 📄 AI Resume Generator

A professional AI-powered resume builder built with **Python + Streamlit**, using **Groq AI (LLaMA 3.3-70B)** for content enhancement and **ReportLab** for PDF generation.

---

## ✨ Features

- **7-Step Guided Builder** — Personal Details → Education → Experience → Skills → Projects → Design → Preview
- **8 Professional Templates** — Classic, Modern, Professional, Creative, Elegant, Student, Tech, Two Column
- **AI Enhancement** — Powered by Groq's LLaMA 3.3-70B model to improve your resume content and make it ATS-friendly
- **Live Preview** — See your resume update in real-time as you type
- **PDF Download** — Download a professional PDF with your name in the filename
- **Profile Photo Support** — Optional photo in the resume header
- **Dark Sidebar UI** — Clean progress tracker showing your current step

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/sapariyadhruvi28-pixel/AI_Resume_Generator.git
cd AI_Resume_Generator
```

### 2. Create a virtual environment

```bash
python -m venv venv
venv\Scripts\activate   # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your API key

Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key_here
```

> Get your free API key at [https://console.groq.com](https://console.groq.com)

### 5. Run the app

```bash
streamlit run app.py
```

Open your browser at **http://localhost:8501**

---

## 🗂️ Project Structure

```
AI_Resume_Generator/
│
├── app.py              # Main Streamlit application
├── ai_helper.py        # Groq AI integration
├── pdf_generator.py    # ReportLab PDF utilities
├── style.css           # Premium UI styling
├── requirements.txt    # Python dependencies
├── .env                # API keys (NOT committed)
├── .gitignore
│
├── assets/
│   ├── logo.png        # App logo
│   └── ...             # Step icons
│
└── output/             # Generated PDFs (local only)
```

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `streamlit` | Web UI framework |
| `groq` | AI API client (LLaMA 3.3-70B) |
| `reportlab` | PDF generation |
| `pillow` | Image processing |
| `python-dotenv` | Environment variable loading |

---

## 🎨 Resume Templates

| Template | Style | Layout |
|----------|-------|--------|
| Classic | Traditional gray | Single Column |
| Modern | Blue professional | Single Column |
| Professional | Purple corporate | Single Column |
| Creative | Orange bold | Single Column |
| Elegant | Warm minimal | Single Column |
| Student | Green fresh | Single Column |
| Tech | Cyan IT-focused | Single Column |
| Two Column | Blue sidebar | Two Column |

---

## 📸 Screenshots

> Run the app and navigate through the 7 steps to see the full experience.

---

## 🔑 Getting a Groq API Key

1. Go to [https://console.groq.com](https://console.groq.com)
2. Sign up for a free account
3. Generate an API key
4. Add it to your `.env` file

---

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

---

Made with ❤️ using Python, Streamlit & Groq AI
