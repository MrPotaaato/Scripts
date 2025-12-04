# Voici un petit script Python qui lit un texte et l’affiche à l’envers. Il propose trois modes: depuis la ligne de commande, depuis un fichier, ou depuis l’entrée utilisateur.
# Exemples:
# 
#     Inverser une chaîne entière: python reverse.py "Bonjour le monde"
#     Inverser chaque ligne séparément: python reverse.py --by-lines "Bonjour\nle\nmonde"
#     Depuis un fichier: python reverse.py --file ./mon_texte.txt
#     Aide: python reverse.py --help

import sys
from typing import Optional

def reverse_text(s: str, by_lines: bool = False) -> str:
    """
    Renvoie le texte inversé.
    - by_lines=False: inverse tous les caractères du texte.
    - by_lines=True: inverse chaque ligne indépendamment (ordre des lignes conservé).
    """
    if by_lines:
        lines = s.splitlines(keepends=True)
        return "".join(line[::-1] for line in lines)
    return s[::-1]

def read_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def main(argv: Optional[list] = None):
    argv = argv if argv is not None else sys.argv[1:]
    usage = (
        "Usage:\n"
        "  python reverse.py \"ton texte ici\"\n"
        "  python reverse.py --file chemin/vers/fichier.txt\n"
        "Options:\n"
        "  --file <path>     Lire le texte depuis un fichier\n"
        "  --by-lines        Inverser chaque ligne séparément (au lieu de tout le texte)\n"
        "  --help            Afficher l’aide\n"
    )

    if not argv or "--help" in argv:
        print(usage)
        return

    by_lines = "--by-lines" in argv
    args = [a for a in argv if a != "--by-lines"]

    text = ""
    if args and args[0] == "--file":
        if len(args) < 2:
            print("Erreur: chemin de fichier manquant.\n")
            print(usage)
            return
        path = args[1]
        try:
            text = read_file(path)
        except FileNotFoundError:
            print(
f"Erreur: fichier introuvable: 
{
path
}
"
)
            return
        except Exception as e:
            print(
f"Erreur de lecture du fichier: 
{
e
}
"
)
            return
    else:
        # Texte direct passé en argument, sinon on demande à l’utilisateur
        text = " ".join(args).strip()
        if not text:
            print("Entre le texte à inverser (Ctrl+D/Ctrl+Z pour terminer) :")
            try:
                text = sys.stdin.read()
            except KeyboardInterrupt:
                return

    result = reverse_text(text, by_lines=by_lines)
    print(result)

if __name__ == "__main__":
    main()
