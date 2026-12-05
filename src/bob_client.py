import json
import os
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()


# =========================================================
# STANDARD CRIME CATEGORIES
# =========================================================

CRIME_CATEGORIES = [
    "Online Scam",
    "Cyber Crime",
    "Theft",
    "Robbery",
    "Burglary",
    "Assault",
    "Murder",
    "Kidnapping",
    "Sexual Offence",
    "Drug Offence",
    "Extortion",
    "Cheating / Fraud",
    "Property Dispute",
    "Missing Person",
    "Traffic Offence",
    "Other",
]


# =========================================================
# CRIME NORMALIZATION
# =========================================================

def has_term(value, terms):
    """Match whole words or phrases only."""

    return any(
        re.search(rf"\b{re.escape(term)}\b", value)
        for term in terms
    )


def normalize_crime_type(crime_type):
    """Convert the model's crime label into one standard category."""

    if not crime_type:
        return "Other"

    value = str(crime_type).lower().strip()

    # Already standardized
    for category in CRIME_CATEGORIES:
        if value == category.lower():
            return category

    # Online scam / financial fraud
    if has_term(value, [
        "online scam", "online fraud", "otp fraud", "upi fraud",
        "bank fraud", "banking fraud", "payment fraud", "phishing",
        "digital payment fraud", "financial fraud",
        "cyber financial fraud", "internet scam", "online cheating",
    ]):
        return "Online Scam"

    # Cyber crime
    if has_term(value, [
        "cyber crime", "cybercrime", "hacking", "hacked", "malware",
        "unauthorized computer access", "unauthorised computer access",
        "computer crime", "account hacking", "cyber attack",
        "computer hacking",
    ]):
        return "Cyber Crime"

    # Robbery (checked before theft)
    if has_term(value, ["robbery", "armed robbery", "rob"]):
        return "Robbery"

    # Burglary
    if has_term(value, [
        "burglary", "breaking into", "break-in", "break in",
        "house break", "housebreaking", "shop break-in",
    ]):
        return "Burglary"

    # Theft
    if has_term(value, [
        "theft", "stealing", "stolen", "vehicle theft",
        "property theft", "stole",
    ]):
        return "Theft"

    # Murder
    if has_term(value, ["murder", "homicide", "killing", "killed"]):
        return "Murder"

    # Kidnapping
    if has_term(value, ["kidnap", "kidnapping", "abduction", "abducted"]):
        return "Kidnapping"

    # Sexual offence
    if has_term(value, [
        "rape", "sexual assault", "sexual harassment", "molestation",
        "sexual offence", "sexual offense",
    ]):
        return "Sexual Offence"

    # Drugs
    if has_term(value, [
        "drug", "drugs", "narcotic", "narcotics", "cocaine", "heroin",
        "ganja", "marijuana", "illegal drug",
    ]):
        return "Drug Offence"

    # Extortion
    if has_term(value, ["extortion", "blackmail", "blackmailing"]):
        return "Extortion"

    # Assault
    if has_term(value, [
        "assault", "physical attack", "beating", "attacked",
        "injury caused by attack",
    ]):
        return "Assault"

    # Property dispute
    if has_term(value, [
        "property dispute", "land dispute", "property disagreement",
        "land disagreement",
    ]):
        return "Property Dispute"

    # Missing person
    if has_term(value, ["missing person", "missing"]):
        return "Missing Person"

    # Traffic
    if has_term(value, [
        "traffic offence", "traffic offense", "road accident",
        "drunk driving", "hit and run", "vehicle accident",
        "rash driving", "dangerous driving",
    ]):
        return "Traffic Offence"

    # General fraud / cheating
    if has_term(value, [
        "fraud", "cheating", "scam", "deception", "dishonest inducement",
    ]):
        return "Cheating / Fraud"

    return "Other"


# =========================================================
# GEMINI CLIENT
# =========================================================

def get_client():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    return genai.Client(api_key=api_key)


def build_prompt(fir_text):
    categories = "\n".join(f"- {c}" for c in CRIME_CATEGORIES)

    return f"""Analyze the FIR below and extract structured intelligence.

FIR TEXT:
{fir_text}

Classify crime_type as EXACTLY one of these categories:
{categories}

Classification rules:
- OTP, UPI, phishing, fake bank calls and online payment scams are "Online Scam".
- Hacking and computer intrusion are "Cyber Crime".
- Stealing without force is "Theft". Stealing with force or threat is "Robbery".
- Breaking into a building to steal is "Burglary".
- Do not classify every financial crime as Cyber Crime.
- Use the most specific category possible.

Extraction rules:
- Do not invent facts. Use empty lists or "Unknown" when information is missing.
- Keep every string on a single line.

Return a JSON object with exactly these keys:
- crime_type (string, one of the categories above)
- accused (list of strings)
- locations (list of strings)
- station (string, the police station name, or "Unknown")
- modus_operandi (list of strings)
- victim_profile (string)
- evidence (list of strings)
"""


# =========================================================
# ANALYSIS
# =========================================================

def analyze_fir_with_bob(fir_text):
    """
    Analyze one FIR and return structured intelligence.
    The name is kept so app.py needs no changes.
    """

    if not fir_text or not str(fir_text).strip():
        raise ValueError("FIR text is empty.")

    client = get_client()

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=build_prompt(str(fir_text).strip()),
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0,
        ),
    )

    try:
        data = json.loads(response.text)
    except (json.JSONDecodeError, TypeError) as exc:
        raise RuntimeError(
            f"Gemini returned invalid JSON:\n{response.text}"
        ) from exc

    if not isinstance(data, dict):
        raise RuntimeError("Gemini response is not a JSON object.")

    defaults = {
        "crime_type": "",
        "accused": [],
        "locations": [],
        "station": "Unknown",
        "modus_operandi": [],
        "victim_profile": "",
        "evidence": [],
    }

    for key, default in defaults.items():
        data.setdefault(key, default)

    data["crime_type"] = normalize_crime_type(data["crime_type"])

    return data