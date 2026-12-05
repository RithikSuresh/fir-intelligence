# FIR Intelligence

A tool for analysing First Information Reports (FIRs) using Google Gemini. It matches and summarises FIR records and provides analytics on the results.

## Features

- Analyse FIR text with the Gemini API (`src/bob_client.py`)
- Match and compare FIR records (`src/matcher.py`)
- Extract entities and language features (`src/nlp.py`)
- View analytics on FIR data (`src/analytics.py`)
- Sample data included in `data/mock_firs.json`

## Requirements

- Python 3.10 or newer
- A Google Gemini API key from [Google AI Studio](https://aistudio.google.com/)

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
```

### 2. Create a virtual environment

Windows (PowerShell):
```powershell
python -m venv venv
venv\Scripts\activate
```

macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your API key

Create a file named `.env` in the project root (the same folder as `app.py`). Add this line, replacing the placeholder with your own key:

```
GEMINI_API_KEY="your_key_here"
```

Notes:
- The file must be named exactly `.env`, not `.env.txt`.
- Never commit `.env` or share your key. It is already listed in `.gitignore`.
- Each user needs their own key. Create one at Google AI Studio.

## Running the app

```bash
python app.py
```

If the app is built with Streamlit, use this instead:

```bash
streamlit run app.py
```

## Troubleshooting

- **`GEMINI_API_KEY is not configured`**: the `.env` file is missing, misnamed, or in the wrong folder. Check that it sits next to `app.py`.
- **`404 NOT_FOUND` for a model**: the model name in the code is out of date. Update it to a currently available model.
- **`ModuleNotFoundError`**: activate the virtual environment and run `pip install -r requirements.txt` again.

## Project structure

```
app.py              Entry point
src/
  bob_client.py     Gemini API client
  matcher.py        FIR matching logic
  nlp.py            Text processing
  analytics.py      Analytics helpers
data/
  mock_firs.json    Sample FIR data
requirements.txt    Python dependencies
```
