"""Analyse d'un diff Git pour identifier les fonctions modifiées."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class DiffEntry:
    """Représente une fonction modifiée détectée dans le diff.

    Attributs :
        file_path : chemin relatif du fichier source.
        function_name : nom de la fonction modifiée.
        old_signature : signature avant modification (None si nouvelle fonction).
        new_signature : signature après modification.
        old_body_start : ligne de début du corps dans l'ancienne version.
        new_body_start : ligne de début du corps dans la nouvelle version.
    """

    file_path: str
    function_name: str
    old_signature: Optional[str] = None
    new_signature: str = ""
    old_body_start: Optional[int] = None
    new_body_start: Optional[int] = None


def parse_diff(diff_text: str) -> list[DiffEntry]:
    """Analyse un diff textuel et retourne la liste des fonctions modifiées.

    Pour chaque hunk du diff, détecte les changements de signature et/ou
    de corps de fonction à l'aide d'heuristiques simples (indentation,
    mots-clés ‘static’, type de retour, etc.).
    """
    ...
