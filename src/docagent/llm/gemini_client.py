"""Client de l'API Google Gemini."""


class GeminiClient:
    """Encapsule l'appel à l'API Gemini pour la génération de patches de doc.

    Utilise google-generativeai pour envoyer un prompt contenant le diff,
    l'AST et le contexte de documentation, et reçoit un patch textuel en retour.
    """

    def __init__(self, api_key: str, model: str = "gemini-2.0-flash") -> None:
        """Initialise le client avec la clé API et le modèle choisi."""
        ...

    def generate_doc_patch(self, prompt: str) -> str:
        """Envoie le prompt à Gemini et retourne le patch de documentation.

        Le patch retourné est un diff unifié applicable aux fichiers .md.
        """
        ...
