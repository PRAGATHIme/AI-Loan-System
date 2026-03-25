# utils/pdf_extractor.py

from utils.parser import extract_text
import re


# ── HELPERS ───────────────────────────────────────────────────

def _clean_number(raw: str) -> int:
    """Strip commas, spaces, decimal part → integer."""
    return int(raw.replace(",", "").replace(" ", "").split(".")[0])


def _find_first(patterns: list, text: str, flags=re.IGNORECASE):
    """Try each regex pattern in order, return first match or None."""
    for pattern in patterns:
        matches = re.findall(pattern, text, flags)
        if matches:
            return matches[0]
    return None


# ── MAIN EXTRACTOR ────────────────────────────────────────────

def extract_application_data(file) -> dict:
    """
    Extract structured fields from a PDF (salary slip, CIBIL report,
    application form). Returns a dict with any fields successfully found.
    """

    raw_text = extract_text(file)

    # ── DEBUG: uncomment to see exactly what PyPDF2 reads ──
    # print("=" * 60)
    # print("RAW EXTRACTED TEXT:")
    # print(raw_text[:3000])
    # print("=" * 60)
    # ────────────────────────────────────────────────────────

    # Normalise: collapse all whitespace to single space for easier matching
    text = re.sub(r'\s+', ' ', raw_text)

    data = {}

    # ── INCOME ───────────────────────────────────────────────
    # Covers every real-world salary slip format:
    #   "Net Salary: Rs. 50,000"
    #   "Rs.50000"  |  "Rs 50,000"  |  "INR 50000"
    #   "Gross Pay: 75,000"  |  "Net Pay 60000"
    #   "Monthly Income: 45000"  |  "Salary: 80,000.00"
    #   "Total Earnings 55000"  |  "Take Home: 48,500"
    income_patterns = [
        # Currency symbol / prefix followed by number
        r'(?:Rs\.?|INR|₹)\s*([\d,]+(?:\.\d{1,2})?)',

        # Keyword: net salary / net pay / take home
        r'(?:net\s*salary|net\s*pay|take\s*home\s*(?:pay|salary)?)\s*[:\-]?\s*'
        r'(?:Rs\.?|INR|₹)?\s*([\d,]+(?:\.\d{1,2})?)',

        # Keyword: gross salary / gross pay / gross earnings
        r'(?:gross\s*(?:salary|pay|earnings?))\s*[:\-]?\s*'
        r'(?:Rs\.?|INR|₹)?\s*([\d,]+(?:\.\d{1,2})?)',

        # Keyword: monthly income / monthly salary
        r'(?:monthly\s*(?:income|salary|ctc|emoluments?))\s*[:\-]?\s*'
        r'(?:Rs\.?|INR|₹)?\s*([\d,]+(?:\.\d{1,2})?)',

        # Keyword: total earnings / total pay / take home
        r'(?:total\s*(?:earnings?|pay|emoluments?)|take\s*home)\s*[:\-]?\s*'
        r'(?:Rs\.?|INR|₹)?\s*([\d,]+(?:\.\d{1,2})?)',

        # Keyword: salary / income as standalone
        r'(?:^|\s)(?:salary|income)\s*[:\-]\s*'
        r'(?:Rs\.?|INR|₹)?\s*([\d,]+(?:\.\d{1,2})?)',

        # CTC (cost to company) — annual, divide by 12
        r'(?:annual\s*ctc|ctc\s*per\s*annum|yearly\s*ctc)\s*[:\-]?\s*'
        r'(?:Rs\.?|INR|₹)?\s*([\d,]+(?:\.\d{1,2})?)',
    ]

    income_raw = _find_first(income_patterns, text)
    if income_raw:
        try:
            val = _clean_number(income_raw)
            # If looks like annual CTC (> 3,00,000), convert to monthly
            if val > 300000:
                val = val // 12
            if val > 1000:  # sanity check — ignore tiny numbers
                data["income"] = val
        except ValueError:
            pass

    # ── CREDIT / CIBIL SCORE ─────────────────────────────────
    # CIBIL scores: 300–900
    #   "CIBIL Score: 750"  |  "Credit Score 720"
    #   "Score: 780"  |  bare "750" near score-related words
    credit_patterns = [
        r'(?:cibil\s*score|credit\s*score|your\s*score|transunion\s*score)'
        r'\s*[:\-]?\s*([3-9]\d{2})',

        r'(?:score)\s*[:\-]?\s*([3-9]\d{2})',

        # bare 3-digit in 300–900 range as last resort
        r'\b([3-9]\d{2})\b',
    ]

    credit_raw = _find_first(credit_patterns, text)
    if credit_raw:
        try:
            score = int(credit_raw)
            if 300 <= score <= 900:
                data["credit_score"] = score
        except ValueError:
            pass

    # ── AGE ──────────────────────────────────────────────────
    #   "Age: 32"  |  "Age 32"  |  "32 Years"  |  "32 years old"
    age_patterns = [
        r'(?:age|applicant\s*age)\s*[:\-]?\s*(\d{1,2})\s*(?:years?)?',
        r'(\d{1,2})\s*years?\s*(?:old|of\s*age)',
    ]

    age_raw = _find_first(age_patterns, text)
    if age_raw:
        try:
            age_val = int(age_raw)
            if 18 <= age_val <= 75:
                data["age"] = age_val
        except ValueError:
            pass

    # ── APPLICANT NAME ───────────────────────────────────────
    name_patterns = [
        r'(?:applicant\s*name|employee\s*name|name\s*of\s*(?:applicant|employee))'
        r'\s*[:\-]?\s*([A-Z][a-zA-Z]+(?:\s[A-Z][a-zA-Z]+){1,3})',

        r'(?:^|name\s*[:\-]\s*)([A-Z][a-z]+(?:\s[A-Z][a-z]+)+)',
    ]

    name_raw = _find_first(name_patterns, raw_text)  # use raw_text to preserve case
    if name_raw:
        data["applicant_name"] = name_raw.strip()

    # ── LOAN AMOUNT REQUESTED ────────────────────────────────
    loan_patterns = [
        r'(?:loan\s*amount|amount\s*(?:requested|applied|sought)|principal\s*amount)'
        r'\s*[:\-]?\s*(?:Rs\.?|INR|₹)?\s*([\d,]+(?:\.\d{1,2})?)',
    ]

    loan_raw = _find_first(loan_patterns, text)
    if loan_raw:
        try:
            data["loan_amount_requested"] = _clean_number(loan_raw)
        except ValueError:
            pass

    # ── EMPLOYER NAME ────────────────────────────────────────
    employer_patterns = [
        r'(?:employer|company|organization|organisation)\s*[:\-]?\s*'
        r'([A-Z][a-zA-Z\s&.,()]{3,50}?)(?:\n|$|Ltd|Pvt|Inc|LLP)',
    ]

    employer_raw = _find_first(employer_patterns, raw_text)
    if employer_raw:
        data["employer"] = employer_raw.strip()

    return data