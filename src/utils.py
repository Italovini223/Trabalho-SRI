"""
Utilities para tokenização, normalização e carregamento de stopwords.
"""
import re
from collections import Counter
from typing import List


def load_stopwords(path: str) -> set:
    """Carrega stopwords do NLTK (pt), com fallback para arquivo local."""
    try:
        from nltk.corpus import stopwords
        try:
            words = stopwords.words('portuguese')  
        except LookupError:
            import nltk
            nltk.download('stopwords', quiet=True)
            words = stopwords.words('portuguese')
        return {w.lower() for w in words}
    except Exception:
        with open(path, 'r', encoding='utf-8') as f:
            return {line.strip().lower() for line in f if line.strip()}


def tokenize(text: str) -> List[str]:
    """Tokeniza o texto considerando hífen como letra e preservando acentuação.

    A regex captura sequências de letras (incluindo acentuadas), dígitos e hífen.
    """
    if not text:
        return []
    # Captura letras latinas (com acentuação), dígitos e hífen
    pattern = r"[A-Za-zÀ-ÖØ-öø-ÿ0-9\-]+"
    tokens = re.findall(pattern, text, flags=re.UNICODE)
    # Normaliza para minúsculas (mantém acentuação)
    tokens = [t.lower() for t in tokens]
    return tokens


def remove_stopwords(tokens: List[str], stopwords: set) -> List[str]:
    """Remove stopwords da lista de tokens."""
    return [t for t in tokens if t not in stopwords]


def term_frequency(tokens: List[str]) -> Counter:
    """Retorna Counter com frequência de termos (TF)."""
    return Counter(tokens)
