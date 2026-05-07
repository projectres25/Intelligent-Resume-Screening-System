import re
from typing import Dict

def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip().lower()

def extract_contact_info(text: str) -> Dict[str, str]:
    email = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    phone = re.search(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
    
    # Extract name from first few lines
    name = "Candidate"
    lines = text.split('\n')
    for line in lines[:5]:
        line = line.strip()
        if any(x in line.lower() for x in ['email', 'phone', 'address', 'resume', 'cv', '@']):
            continue
        words = line.split()
        if 2 <= len(words) <= 4 and all(w[0].isupper() for w in words if w):
            name = line
            break
    
    return {
        "name": name,
        "email": email.group(0) if email else "Not found",
        "phone": phone.group(0) if phone else "Not found"
    }
