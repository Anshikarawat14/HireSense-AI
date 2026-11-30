
# HireSense AI 🚀
### AI-Powered Resume Analyzer & Job Matching Platform

HireSense AI is a full-stack web application that analyzes a candidate's resume against a job description to evaluate how well their skills and experience align with the role.

It combines skill-based resume matching with AI-powered feedback to help candidates identify missing skills, understand their gaps, and improve their resumes.

## 🌐 Live Demo

- **Frontend:** https://hire-sense-ai-phi.vercel.app/
- **Backend API:** https://hiresense-ai-islc.onrender.com/
- **API Documentation:** https://hiresense-ai-islc.onrender.com/docs

## ✨ Features

- **Resume Upload:** Upload resumes in PDF and DOCX formats.
- **Job Description Analysis:** Compare your resume against a target job description.
- **Resume Match Score:** Get a score based on the alignment between your skills and job requirements.
- **Skill Gap Analysis:** Identify matched and missing skills.
- **AI-Powered Feedback:** Get AI-generated insights, improvement suggestions, and analysis of your resume.
- **PDF Report Generation:** Download a report containing your analysis results.

## 🛠️ Tech Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | Supabase PostgreSQL |
| AI Integration | Groq API |
| Resume Processing | PDF and DOCX Parsing |
| PDF Generation | ReportLab |
| Frontend Deployment | Vercel |
| Backend Deployment | Render |

## ⚙️ How It Works

1. Upload your resume.
2. The application extracts text from the uploaded document.
3. Enter the job description you want to target.
4. The backend compares resume skills with job requirements.
5. A matching score and skill-gap analysis are generated.
6. Groq AI generates additional insights and improvement suggestions.
7. View your results and download the PDF report.

## 🏗️ Project Structure

```text
HireSense-AI/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── analysis.py
│   │   │   ├── job.py
│   │   │   ├── resume.py
│   │   │   └── user.py
│   │   ├── routes/
│   │   │   ├── job.py
│   │   │   ├── resume.py
│   │   │   └── user.py
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── analysis.py
│   │   │   ├── job.py
│   │   │   ├── resume.py
│   │   │   └── user.py
│   │   ├── services/
│   │   │   ├── ai_analyzer.py
│   │   │   ├── job_matcher.py
│   │   │   ├── report_generator.py
│   │   │   └── resume_parser.py
│   │   ├── __init__.py
│   │   ├── database.py
│   │   └── main.py
│   ├── migrations/
│   │   ├── env.py
│   │   ├── README
│   │   └── script.py.mako
│   ├── .env
│   ├── alembic.ini
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   └── BackendStatus.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.css
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── .gitignore
│   ├── eslint.config.js
│   ├── index.html
│   ├── package-lock.json
│   ├── package.json
│   ├── README.md
│   └── vite.config.js
└── .gitignore
```
## 💻 Run Locally

### 1. Clone the Repository

```bash
git clone https://github.com/Anshikarawat14/HireSense-AI.git
cd HireSense-AI
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
```

Activate the virtual environment:

**Windows:**
```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file inside the `backend` directory:

```env
DATABASE_URL=your_database_url
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_groq_model
```

Start the backend:

```bash
python -m uvicorn app.main:app --reload
```

Backend runs at: `http://127.0.0.1:8000`

API documentation: `http://127.0.0.1:8000/docs`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
```

Create a `.env` file inside the `frontend` directory:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Start the frontend:

```bash
npm run dev
```

Frontend runs at: `http://localhost:5173`

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | Supabase PostgreSQL connection string |
| `GROQ_API_KEY` | Groq API authentication key |
| `GROQ_MODEL` | Groq model configuration |
| `VITE_API_URL` | Backend API base URL |

**Note:** Never commit `.env` files or expose API keys and database credentials publicly.

## 🎯 Project Objective

HireSense AI aims to simplify resume evaluation by combining automated skill matching with AI-powered feedback.

It helps candidates understand how well their resumes align with job descriptions, identify skill gaps, and discover areas for improvement.

## 👩‍💻 Author

**Anshika Rawat**

- GitHub: [Anshikarawat14](https://github.com/Anshikarawat14)

---

⭐ If you find this project interesting, consider giving it a star!
