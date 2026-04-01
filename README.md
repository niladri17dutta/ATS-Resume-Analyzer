# ResumeIQ — ATS Resume Analyzer

ResumeIQ is a powerful, locally-hosted tool that uses Natural Language Processing (NLP) to compare your resume against a job description. It extracts meaningful keywords, filters out noise, and calculates an ATS (Applicant Tracking System) match score to help you tailor your resume and land more interviews.

## Features

- **Upload Resume PDF:** Extracts text safely from your resume, ignoring empty pages.
- **Job Description Analysis:** Paste the job description to find missing key terms.
- **Smart Keyword Extraction:** Uses `spaCy` to find alphabetic, non-stopword keywords.
- **Visual Match Score:** Get an instant percentage score with an animated visual ring.
- **Keyword Chips:** Green chips for matched keywords, red chips for missing ones.
- **OpenAI Integration:** Provides 3-5 specific, customized bullet points from OpenAI's `gpt-4o-mini` on exactly how to improve your resume for the target job!
- **Premium Glassmorphism UI:** A sleek, modern browser interface.

## Project Structure

```text
Resume-Analyzer/
├── backend/
│   ├── app.py             # Main Flask REST API
│   ├── analyzer.py        # spaCy NLP keyword extraction and scoring
│   └── parser.py          # pdfplumber utility for reading PDF text
├── frontend/
│   └── index.html         # Premium dark-mode user interface
└── requirements.txt       # Python dependencies
```

## Setup Instructions

### 1. Prerequisites
You need **Python 3.8+** installed on your system.

**API Key Required:** To use the AI Feedback feature, you need an active API key with a loaded credit balance from the [OpenAI Developer Platform](https://platform.openai.com/). 
Create a file named `.env` in the root of your project and add your key like this:
```env
OPENAI_API_KEY=your_copied_api_key_here
```

### 2. Create a Virtual Environment (Recommended)
Open a terminal in the project folder and run:
```bash
python -m venv venv
```
Activate it:
- Windows: `venv\Scripts\activate`
- macOS/Linux: `source venv/bin/activate`

### 3. Install Dependencies
Install the required Python packages:
```bash
pip install -r requirements.txt
```

### 4. Download the spaCy Language Model
The analyzer uses the small English model. Download it by running:
```bash
python -m spacy download en_core_web_sm
```

## How to Run

### Start the Backend
1. Open a terminal in the project folder.
2. (Ensure your virtual environment is active).
3. Navigate to the backend folder:
   ```bash
   cd backend
   ```
4. Start the Flask server:
   ```bash
   python app.py
   ```
   *The server will start on `http://localhost:5000`.*

### Open the Frontend
Since the frontend is a pure HTML/JS file and we're using CORS in the backend, you can simply open it in your browser:

1. Navigate to the `frontend` folder.
2. Double-click `index.html` to open it in your web browser.
3. Upload a PDF resume, paste a job description, and click **Analyze My Resume**.

## Technology Stack
- **Frontend:** HTML, CSS (Vanilla with CSS Variables), JavaScript (Fetch API)
- **Backend:** Python, Flask
- **NLP / AI:** `spaCy`, `pdfplumber`, `openai`

## License
MIT License
