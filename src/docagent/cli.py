"""Point d'entrée CLI de l'agent."""

import click


@click.group()
def cli() -> None:
    """Living Docs Agent : synchronise la documentation avec le code."""
    ...


@cli.command()
@click.option("--repo", "-r", default=".", help="Chemin vers le dépôt Git.")
@click.option(
    "--base", "-b", default="main", help="Branche de référence (défaut: main)."
)
@click.option(
    "--head", "-h", default="HEAD", help="Commit ou branche contenant les modifs."
)
def update(repo: str, base: str, head: str) -> None:
    """Détecte les changements entre deux commits et met à jour la doc."""
    ...


@cli.command()
@click.option("--diff", "-d", required=True, help="Chemin vers un fichier .diff.")
def apply(diff: str) -> None:
    """Lit un diff existant et produit les mises à jour de documentation."""
    ...


def main() -> None:
    cli()
