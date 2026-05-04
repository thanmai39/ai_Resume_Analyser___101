# 📄 AI Resume Analyzer

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B?logo=streamlit&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-412991?logo=openai&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## What Is This?

AI Resume Analyzer is a web application that compares your resume against any job description and tells you — in plain English — exactly how well you match and what to fix. It uses OpenAI's GPT-4o-mini to calculate an ATS compatibility score, highlight skill gaps, rewrite your bullet points with measurable impact, and give you concrete tips to get past automated screening systems. Whether you're a fresh graduate trying to land your first role or a senior engineer switching companies, this tool gives you the kind of feedback a professional career coach would charge hundreds of dollars for.

---

## 🔗 Live Demo

> 🔗 **Live App:** [Click here to view](#) *(update this link after deploying to Streamlit Cloud)*

---

## Features

- **ATS Compatibility Score** — a 0–100% score with a color-coded progress bar and a plain-English explanation of what's driving it
- **Matched Skills** — green tags showing every skill from the job description already present in your resume
- **Missing Skills** — red tags highlighting the exact keywords and technologies you need to add
- **Resume Strengths** — five specific things your resume already does well, so you know what not to change
- **Actionable Improvements** — five targeted suggestions organized by area (e.g., "Technical Skills", "Work Experience", "Formatting") with no generic advice
- **AI-Generated Bullet Points** — five ready-to-paste, metrics-driven bullet points written in STAR format, tailored to the job description
- **ATS Optimization Tips** — five technical tips for passing automated resume screening (keyword placement, formatting rules, etc.)
- **Secure API Key Input** — your OpenAI key is entered in the sidebar for the session only and is never stored, logged, or sent anywhere except OpenAI's API

---

## Tech Stack

| Technology | Purpose |
|---|---|
| **Python 3.9+** | Core language |
| **Streamlit** | Web UI framework — turns a Python script into an interactive web app |
| **OpenAI GPT-4o-mini** | AI engine that performs the resume analysis |
| **pdfplumber** | Extracts text from uploaded PDF resumes |
| **python-dotenv** | Loads the `.env` file for local development |

---

## Project Structure

```
ai-resume-analyzer/
├── app.py              # Main Streamlit application — all UI and logic lives here
├── requirements.txt    # Python package dependencies
├── .env.example        # Template for your environment variables
├── .gitignore          # Prevents secrets and clutter from being committed
└── README.md           # This file
```

---

## Getting Started

### Prerequisites

- Python 3.9 or higher — download from [python.org](https://python.org)
- An OpenAI API key — get one at [platform.openai.com](https://platform.openai.com) (a free account with a small credit works fine)
- Git — download from [git-scm.com](https://git-scm.com)

---

### Step 1 — Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/ai-resume-analyzer.git
cd ai-resume-analyzer
```

---

### Step 2 — Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` appear at the start of your terminal prompt. This keeps the project's packages separate from your system Python.

---

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

This installs Streamlit, the OpenAI SDK, pdfplumber, and python-dotenv. It usually takes about 30–60 seconds.

---

### Step 4 — Configure Your API Key (Optional)

The app accepts your API key directly through the sidebar UI, so this step is optional. If you'd prefer to load it automatically:

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Then open `.env` in any text editor and replace `your_openai_api_key_here` with your actual key:

```
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxx
```

> **Important:** Never commit the `.env` file to GitHub. It's already listed in `.gitignore`, so as long as you don't force-add it, you're safe.

---

### Step 5 — Run the App

```bash
streamlit run app.py
```

Streamlit will print a local URL (usually `http://localhost:8501`) and open it in your default browser automatically. The app is ready to use.

---

## How It Works

1. **Upload** — you drag and drop a PDF resume into the file uploader
2. **Extract** — pdfplumber reads every page of the PDF and pulls out the raw text
3. **Input** — you paste the job description into the text area
4. **Submit** — clicking "Analyze Resume" sends both texts to OpenAI's API along with a detailed system prompt that instructs GPT-4o-mini to return a structured JSON analysis
5. **Parse** — the app validates the JSON response and checks that all expected fields are present
6. **Display** — results are rendered as a score card, colored skill tags, expandable cards for strengths and improvements, ready-to-copy bullet points, and an ATS tips section

The whole round-trip to OpenAI typically takes 10–20 seconds on a standard internet connection.

---

## Screenshots

> Add screenshots here after running the app locally.
>
> Suggested shots:
> - The main input screen (resume uploaded + JD filled in)
> - The score card (high match, ~85%)
> - The matched/missing skills section
> - The AI-generated bullet points
>
> To add: drag your screenshot into the GitHub README editor, or use `![Alt text](screenshots/your-image.png)` after uploading to a `screenshots/` folder.

---

## API Response Structure

GPT-4o-mini is instructed to return a strict JSON object. Here is the schema:

```json
{
  "score": 78,
  "score_rationale": "The resume matches 8 of 12 required skills and shows 4 years of relevant experience, but lacks cloud infrastructure keywords and has no quantifiable metrics in the work history.",
  "matched_skills": ["Python", "REST APIs", "PostgreSQL", "Git", "Agile"],
  "missing_skills": ["AWS", "Docker", "Kubernetes", "CI/CD", "Terraform"],
  "strengths": [
    "Strong academic background with a relevant CS degree",
    "Demonstrated experience with Python in production environments",
    "Clear project section with real-world impact described",
    "Good use of action verbs throughout",
    "Concise one-page format appropriate for the role"
  ],
  "improvements": [
    {
      "area": "Cloud Skills",
      "suggestion": "Add a 'Cloud & DevOps' skills section listing AWS services you've used (EC2, S3, Lambda). Even personal project experience counts."
    }
  ],
  "suggested_bullets": [
    "Redesigned the data ingestion pipeline using Python and PostgreSQL, reducing processing time by 40% and cutting infrastructure costs by $1,200/month."
  ],
  "ats_tips": [
    "Mirror the exact job title from the posting in your resume headline — ATS systems score on exact phrase match."
  ]
}
```

---

## Contributing

Contributions are welcome. Here's the workflow:

1. Fork the repository on GitHub
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes and test them locally with `streamlit run app.py`
4. Commit with a clear message: `git commit -m "Add: description of your change"`
5. Push your branch: `git push origin feature/your-feature-name`
6. Open a Pull Request against `main` and describe what you changed and why

Please keep pull requests focused — one feature or fix per PR makes review much faster.

---

## License

This project is licensed under the **MIT License** — you're free to use, modify, and distribute it for personal or commercial purposes. See the [LICENSE](LICENSE) file for the full text.

---

## Author

Developed by **[Your Name]** — [Your GitHub Profile](https://github.com/YOUR_USERNAME)

---

## Acknowledgements

- [OpenAI](https://openai.com) — for GPT-4o-mini and the developer API
- [Streamlit](https://streamlit.io) — for making it possible to build interactive data apps in pure Python
- [pdfplumber](https://github.com/jsvine/pdfplumber) — for reliable PDF text extraction without requiring any external binaries
