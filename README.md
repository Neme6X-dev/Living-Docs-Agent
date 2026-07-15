# Living Docs Agent

Agent CLI qui détecte les modifications de fonctions C/C++ dans un dépôt Git,
analyse leurs signatures et leurs AST, et utilise Google Gemini (Gemini API) pour
proposer des mises à jour de la documentation Markdown correspondante.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
.venv\Scripts\activate      # Windows
pip install -r requirements.txt
cp .env.example .env
# Éditez .env et renseignez GEMINI_API_KEY
```

## Usage

```bash
docagent update --repo . --base main --head HEAD
```

Ou depuis un fichier diff :

```bash
docagent apply --diff examples/sample_patch.diff
```

## Avertissement

**Cet outil ne commit jamais automatiquement. Il propose un patch à relire.**
