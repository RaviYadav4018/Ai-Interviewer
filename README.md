# AI Interviewer

Practise a job interview with an AI video interviewer, or by typing your answers. It takes about 5 minutes.

## 🚀 Live Demo

👉 [Try AI Interviewer](https://ravi-ai-interviewer.streamlit.app/)

## Features

- Three questions written from your target role and your PDF resume
- **Video mode:** speak with an AI avatar interviewer
- **Text mode:** type answers to the same three questions
- Scorecard with:
  - interview score out of 100
  - score and missing points for each question
  - resume fit percentage for the role
  - skills missing from your resume
  - one project idea to add
- Email and password sign-in (SQLite locally, Supabase Auth for deployment)

## Tech Stack

- Python and Streamlit
- Groq API (`openai/gpt-oss-120b`) for questions and scoring
- Beyond Presence for the video avatar
- pypdf for reading resumes
- SQLite / Supabase Auth

## How It Works

1. Enter your name and the role you are applying for.
2. Upload your resume (PDF, up to 5 MB).
3. Choose video or text interview.
4. Answer three questions and read your scorecard.

## Run Locally

```bash
git clone https://github.com/RaviYadav4018/Ai-Interviewer.git
cd Ai-Interviewer
pip install -r requirements.txt
cp .env.example .env    # Windows: copy .env.example .env
streamlit run app.py
```

Add your keys to `.env`:

| Variable | Purpose |
| --- | --- |
| `GROQ_API_KEY` | Questions and scoring |
| `BEY_API_KEY` | Video interviewer |
| `AUTH_BACKEND` | `sqlite` (default) or `supabase` |
| `SUPABASE_URL` | Needed only for Supabase |
| `SUPABASE_ANON_KEY` | Needed only for Supabase |

Never commit your `.env` file.

## Privacy

Resume text is sent to an AI service to write questions and score the interview.
