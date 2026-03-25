# utils/parser.py

from PyPDF2 import PdfReader
import re


def extract_text(file) -> str:
    """
    Extract all text from a PDF file object.
    Normalises unicode and encoding artifacts that PyPDF2 commonly produces.
    """
    reader = PdfReader(file)
    pages  = []

    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)

    full_text = "\n".join(pages)

    # ── Normalise common PDF encoding artifacts ──────────────
    # PyPDF2 frequently mangles ₹ into \u20b9 or drops it entirely
    replacements = {
        "\u20b9": "Rs.",   # ₹ → Rs.
        "\u20a8": "Rs.",   # ₨ → Rs.
        "\u00a0": " ",     # non-breaking space
        "\u2013": "-",
        "\u2014": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\ufb01": "fi",    # ligature fi
        "\ufb02": "fl",    # ligature fl
    }

    for char, replacement in replacements.items():
        full_text = full_text.replace(char, replacement)

    # Also replace the literal ₹ symbol → Rs. as fallback
    full_text = full_text.replace("₹", "Rs.")

    # Collapse whitespace
    full_text = re.sub(r'[ \t]+', ' ', full_text)
    full_text = re.sub(r'\n{3,}', '\n\n', full_text)

    return full_text.strip()