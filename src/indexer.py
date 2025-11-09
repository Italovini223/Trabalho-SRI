"""
Indexador: processa documentos, extrai TF e constrói índices básicos.
"""
from collections import defaultdict
import json
from typing import Dict, List
from .utils import tokenize, remove_stopwords, term_frequency


def index_documents(docs: List[Dict], stopwords: set) -> Dict:
    """Indexa uma lista de documentos (cada um é dict com campo 'abstract').

    Retorna um dicionário com:
      - terms: dict termo -> total ocorrências (int)
      - inverted: dict termo -> {docId: tf}
      - docs_table: list de {DocId, Title, Authors, TotalTerms}
      - docs: dict DocId -> original doc
    """
    inverted = defaultdict(dict)  # termo -> {docId: tf}
    terms_total = defaultdict(int)  # termo -> total ocorrências
    docs_table = []
    docs_store = {}

    for i, doc in enumerate(docs, start=1):
        doc_id = str(i)
        # Extrai resumo e processa
        abstract = doc.get('abstract', '')
        tokens = tokenize(abstract)
        tokens = remove_stopwords(tokens, stopwords)
        tf = term_frequency(tokens)

        # Preenche inverted index e termos totais
        for term, freq in tf.items():
            inverted[term][doc_id] = freq
            terms_total[term] += freq

        docs_table.append({
            'DocId': doc_id,
            'Title': doc.get('title', ''),
            'Authors': doc.get('authors', ''),
            'TotalTerms': sum(tf.values())
        })
        docs_store[doc_id] = doc

    index = {
        'terms': dict(terms_total),
        'inverted': {k: v for k, v in inverted.items()},
        'docs_table': docs_table,
        'docs': docs_store,
        'last_id': len(docs)
    }
    return index


def save_index(index: Dict, path: str):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False, indent=2)


def load_index(path: str) -> Dict:
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)
