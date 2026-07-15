"""Orchestrateur du pipeline : diff → extraction → mapping → LLM → patch."""


def run_pipeline(repo_path: str, base: str, head: str) -> str:
    """Exécute le pipeline complet et retourne le patch de documentation généré.

    Étapes :
        1. Calculer le diff Git entre *base* et *head*.
        2. Analyser le diff (trigger) pour extraire les fonctions modifiées.
        3. Extraire les AST avant / après des fonctions concernées.
        4. Localiser les fichiers de documentation correspondants (doc_mapping).
        5. Interroger le LLM pour produire un patch de documentation.
        6. Générer un fichier .diff lisible par l'utilisateur.

    Retourne le contenu du patch de documentation.
    """
    ...
