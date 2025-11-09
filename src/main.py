"""
Aplicação principal com interface Tkinter para busca.

Como rodar:
python -m src.main
"""
import os
import json
import tkinter as tk
from tkinter import ttk, messagebox
from typing import List

from .utils import load_stopwords, tokenize, remove_stopwords
from .indexer import index_documents, save_index, load_index
from .retrieval import boolean_query, vector_space_query


BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
ARTICLES_PATH = os.path.join(DATA_DIR, 'articles.json')
STOPWORDS_PATH = os.path.join(DATA_DIR, 'stopwords.txt')
INDEX_PATH = os.path.join(DATA_DIR, 'index.json')


def ensure_index():
    """Garante que o índice exista; se não, cria a partir dos artigos."""
    stopwords = load_stopwords(STOPWORDS_PATH)
    if not os.path.exists(INDEX_PATH):
        # carregar artigos
        with open(ARTICLES_PATH, 'r', encoding='utf-8') as f:
            articles = json.load(f)
        index = index_documents(articles, stopwords)
        save_index(index, INDEX_PATH)
        return index, stopwords
    else:
        with open(INDEX_PATH, 'r', encoding='utf-8') as f:
            index = json.load(f)
        return index, stopwords


class App(tk.Tk):
    def __init__(self, index, stopwords):
        super().__init__()
        self.title('SRI Simplificado - Busca')
        self.geometry('800x500')

        self.index = index
        self.stopwords = stopwords

        self.create_widgets()

    def create_widgets(self):
        frm = ttk.Frame(self)
        frm.pack(fill='both', expand=True, padx=10, pady=10)

        # Entrada de consulta
        ttk.Label(frm, text='Consulta:').grid(column=0, row=0, sticky='w')
        self.qentry = ttk.Entry(frm, width=80)
        self.qentry.grid(column=0, row=1, columnspan=4, sticky='we')

        # Opções de modelo
        self.model = tk.StringVar(value='boolean')
        ttk.Radiobutton(frm, text='Booleano', variable=self.model, value='boolean').grid(column=0, row=2, sticky='w')
        ttk.Radiobutton(frm, text='Espaço Vetorial', variable=self.model, value='vector').grid(column=1, row=2, sticky='w')

        # Botão buscar
        btn = ttk.Button(frm, text='Buscar', command=self.search)
        btn.grid(column=3, row=2, sticky='e')

        # Resultados
        ttk.Label(frm, text='Resultados (Título - Autores):').grid(column=0, row=3, sticky='w', pady=(10,0))
        self.results = tk.Listbox(frm, height=15)
        self.results.grid(column=0, row=4, columnspan=4, sticky='nsew')
        self.results.bind('<Double-1>', self.show_details)

        frm.rowconfigure(4, weight=1)
        frm.columnconfigure(0, weight=1)

    def preprocess_query(self, text):
        tokens = tokenize(text)
        tokens = remove_stopwords(tokens, self.stopwords)
        return tokens

    def search(self):
        qtext = self.qentry.get().strip()
        if not qtext:
            messagebox.showinfo('Info', 'Digite uma consulta.')
            return

        # Preparar dados
        inverted = self.index['inverted']
        docs_table = self.index['docs_table']
        all_doc_ids = {d['DocId'] for d in docs_table}

        if self.model.get() == 'boolean':
            # Para booleano, vamos aceitar operadores AND/OR/NOT e parênteses.
            # Tokenizar a consulta simples: separar por espaços preservando parênteses
            raw = qtext.replace('(', ' ( ').replace(')', ' ) ')
            parts = raw.split()
            # Normalizar termos (mas manter operadores)
            tokens = []
            for p in parts:
                up = p.upper()
                if up in ('AND', 'OR', 'NOT', '(', ')'):
                    tokens.append(up)
                else:
                    # processar termo como no index
                    term_tokens = self.preprocess_query(p)
                    # se uma palavra gera múltiplos tokens, juntamos usando '_' (simples)
                    if len(term_tokens) >= 1:
                        tokens.append(term_tokens[0])
            res = boolean_query(tokens, inverted, all_doc_ids)
            # Exibir resultados
            self.show_result_list(list(res), score_based=False)
        else:
            # Espaço vetorial
            qtoks = self.preprocess_query(qtext)
            scores = vector_space_query(qtoks, inverted, docs_table)
            # Filtrar scores > 0
            results = [docid for docid, sc in scores if sc > 0]
            self.show_result_list(results, score_based=True, scores=dict(scores))

    def show_result_list(self, doc_ids: List[str], score_based=False, scores=None):
        self.results.delete(0, tk.END)
        # Map DocId -> title/authors
        docs_map = {d['DocId']: d for d in self.index['docs_table']}
        # If vector model, we want ordering from scores (passed in), otherwise sort by DocId
        if score_based and scores:
            doc_ids = sorted(doc_ids, key=lambda x: scores.get(x, 0), reverse=True)
        else:
            doc_ids = sorted(doc_ids, key=lambda x: int(x))

        for docid in doc_ids:
            d = docs_map.get(docid)
            if d:
                line = f"{docid}: {d['Title']} - {d['Authors']}"
                self.results.insert(tk.END, line)

    def show_details(self, event):
        sel = self.results.curselection()
        if not sel:
            return
        line = self.results.get(sel[0])
        docid = line.split(':', 1)[0]
        doc = self.index['docs'].get(docid)
        if not doc:
            messagebox.showinfo('Detalhes', 'Documento não encontrado.')
            return
        txt = f"Título: {doc.get('title')}\nAutores: {doc.get('authors')}\nAfiliacão: {doc.get('affiliation')}\n\nResumo:\n{doc.get('abstract')}\n\nPalavras-chave: {doc.get('keywords')}"
        # Mostrar em uma janela
        messagebox.showinfo('Detalhes do Artigo', txt)


def main():
    index, stopwords = ensure_index()
    app = App(index, stopwords)
    app.mainloop()


if __name__ == '__main__':
    main()
