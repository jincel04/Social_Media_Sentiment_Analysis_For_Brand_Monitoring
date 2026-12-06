import re

def clean_text(value: object) -> str:
    """Conservative text normalization that preserves sentiment-bearing words."""
    text = "" if value is None else str(value)
    text = re.sub(r"https?://\S+|www\.\S+", " URL ", text)
    text = re.sub(r"@\w+", " USER ", text)
    text = re.sub(r"#(\w+)", r"\1", text)
    return re.sub(r"\s+", " ", text.lower()).strip()
