"""Configuration de l'agent — chargement des variables d'environnement."""

import os
from dotenv import load_dotenv


def load_config() -> dict:
    """Charge et valide la configuration depuis .env.

    Retourne un dictionnaire avec au moins la clé 'GEMINI_API_KEY'.
    Lève SystemExit si la clé est absente.
    """
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print(
            "Clé API Gemini manquante : copiez .env.example vers .env et "
            "renseignez GEMINI_API_KEY"
        )
        raise SystemExit(1)

    return {"GEMINI_API_KEY": api_key}
