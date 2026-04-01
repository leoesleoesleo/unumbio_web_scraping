import re

def generate_filing_id(filing: str) -> str:
    pattern = r"KH/(\d+)/(\d{2})"
    
    match = re.match(pattern, filing)
    if not match:
        raise ValueError(f"Formato inválido: {filing}")
    
    number, year = match.groups()
    
    full_year = f"20{year}"
    
    filing_id = f"KHT{full_year}{number}"
    
    return filing_id