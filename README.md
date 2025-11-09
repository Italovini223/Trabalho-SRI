# SRI Simplificado (Projeto)

Este projeto implementa um Sistema de Recuperação de Informação (SRI) simplificado conforme o enunciado do trabalho.

- Linguagem: Python 3 (GUI com Tkinter)
- Armazenamento: JSON (em `data/`)

Funcionalidades implementadas:
- Indexação de 20 artigos fictícios (em `data/articles.json`).
- Pré-processamento: tokenização (hífens como letra), normalização (minúsculas), remoção de stopwords (arquivo em `data/stopwords.txt`).
- Cálculo de TF (frequência de termos) e construção de dicionário global de termos.
- Armazenamento das estruturas em `data/index.json`.
- Recuperação: modelo booleano (AND, OR, NOT) e modelo de espaço vetorial (TF-IDF e similaridade cosseno).
- Interface gráfica com Tkinter para consulta e visualização de resultados.

Como rodar
1. Tenha Python 3 instalado.
2. No PowerShell, posicione-se na pasta do projeto:

```powershell
cd 'c:\Users\Gamer\Downloads\aulas-de-programacao\SRI-2'
python -m src.main
```

O sistema criará o índice ao primeiro uso (se não existir) e abrirá a interface gráfica.

Observações
- Código comentado em português.
- Pequenas decisões (lista de stopwords, método TF-IDF) foram tomadas de forma razoável para um trabalho acadêmico; estas escolhas são fáceis de ajustar nos arquivos fonte.
