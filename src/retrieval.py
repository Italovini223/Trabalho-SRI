"""
Módulo de recuperação: queries booleanas e espaço vetorial (TF-IDF + cosseno).
"""
import math
from collections import Counter
from typing import Dict, List, Set


def _doc_set_for_term(inverted: Dict, term: str) -> Set[str]:
    return set(inverted.get(term, {}).keys())


def boolean_query(query_tokens: List[str], inverted: Dict, all_doc_ids: Set[str]) -> Set[str]:
    """Avalia uma consulta booleana simples usando operadores AND, OR, NOT.

    A função usa shunting-yard para respeitar precedência: NOT > AND > OR.
    query_tokens deve conter termos e operadores separados (ex.: ['câncer','AND','NOT','teste']).
    """
    # Operadores e precedência
    prec = {'NOT': 3, 'AND': 2, 'OR': 1}

    # Converte para postfix (shunting-yard)
    output = []
    ops = []
    for tok in query_tokens:
        ut = tok.upper()
        if ut in ('AND', 'OR', 'NOT'):
            while ops and ops[-1] != '(' and prec.get(ops[-1], 0) >= prec[ut]:
                output.append(ops.pop())
            ops.append(ut)
        elif tok == '(':
            ops.append(tok)
        elif tok == ')':
            while ops and ops[-1] != '(':
                output.append(ops.pop())
            if ops and ops[-1] == '(':
                ops.pop()
        else:
            output.append(tok)
    while ops:
        output.append(ops.pop())

    # Avalia postfix
    stack = []
    for tok in output:
        if tok == 'AND':
            b = stack.pop()
            a = stack.pop()
            stack.append(a & b)
        elif tok == 'OR':
            b = stack.pop()
            a = stack.pop()
            stack.append(a | b)
        elif tok == 'NOT':
            a = stack.pop()
            stack.append(all_doc_ids - a)
        else:
            # termo
            stack.append(_doc_set_for_term(inverted, tok))

    return stack[0] if stack else set()


def vector_space_query(query_terms: List[str], inverted: Dict, docs_table: List[Dict]) -> List[tuple]:
    """Calcula similaridade cosseno entre consulta e documentos usando TF-IDF.

    Retorna lista de (docId, score) ordenada por score desc.
    """
    # Número de documentos
    N = len(docs_table)
    # dft: document frequency (número de docs que contêm o termo)
    dft = {term: len(postings) for term, postings in inverted.items()}

    # Construir vetores TF-IDF para cada documento (sparse)
    doc_tfidf = {}
    doc_norm = {}
    for doc in docs_table:
        docid = doc['DocId']
        # Se termo não aparece no inverted, ignora
        vec = {}
        # procurar cada termo que aparece em inverted para este doc
        for term, postings in inverted.items():
            if docid in postings:
                tf = postings[docid]
                # peso TF (log) e IDF
                w = (1 + math.log(tf)) * math.log((N / dft[term]) + 1)
                vec[term] = w
        norm = math.sqrt(sum(v * v for v in vec.values()))
        doc_tfidf[docid] = vec
        doc_norm[docid] = norm if norm != 0 else 1.0

    # Vetor da consulta
    qtf = Counter(query_terms)
    qvec = {}
    for term, tf in qtf.items():
        idf = math.log((N / dft.get(term, 0)) + 1) if dft.get(term, 0) > 0 else 0.0
        qvec[term] = (1 + math.log(tf)) * idf
    qnorm = math.sqrt(sum(v * v for v in qvec.values()))
    if qnorm == 0:
        qnorm = 1.0

    # Calcula similaridade (produto escalar entre vetores esparsos)
    scores = []
    for docid, dvec in doc_tfidf.items():
        # produto escalar
        num = 0.0
        for t, qw in qvec.items():
            dw = dvec.get(t, 0.0)
            num += qw * dw
        denom = doc_norm[docid] * qnorm
        score = (num / denom) if denom != 0 else 0.0
        scores.append((docid, score))

    scores.sort(key=lambda x: x[1], reverse=True)
    return scores
