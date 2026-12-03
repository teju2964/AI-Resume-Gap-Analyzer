# AI Resume Gap Analyzer

## Features
- Upload a text-based PDF resume
- Paste a job description
- Extract resume text
- Detect skills using a curated NLP skill dictionary
- Compare matched and missing skills
- Calculate TF-IDF cosine similarity
- Recommend sample job roles using skill overlap
- Display a Streamlit dashboard

## Setup
1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create a virtual environment (optional but recommended):
   - Windows: `py -m venv venv`
   - Activate: `venv\\Scripts\\activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Run: `streamlit run app.py`

## Notes
This is an educational prototype. It uses a curated skill dictionary and a small sample jobs CSV. Scanned/image-only PDFs need OCR before text can be extracted. Match scores are indicative, not hiring decisions.
