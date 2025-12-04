# Voici un script Python simple qui génère des blagues aléatoires. Il inclut quelques catégories, évite les répétitions immédiates, et permet d’ajouter facilement vos propres blagues.
# Astuce:
# 
#     Change la graine seed dans JokeGenerator(seed=123) pour des résultats reproductibles.
#     Ajoute tes propres catégories et blagues via add_joke ou en modifiant le dictionnaire initial.

import random
from typing import Dict, List, Optional

class JokeGenerator:
    def __init__(self, jokes: Optional[Dict[str, List[str]]] = None, seed: Optional[int] = None):
        if seed is not None:
            random.seed(seed)

        # Blagues par catégories (personnalise librement)
        self.jokes: Dict[str, List[str]] = jokes or {
            "courtes": [
                "Pourquoi les développeurs aiment le café ? Parce que ça booste le Java.",
                "J’ai essayé d’attraper du brouillard… Mist.",
                "Que dit une imprimante à une autre ? Tu as un beau toner.",
                "Pourquoi les maths détestent la forêt ? Trop de logs.",
            ],
            "dev": [
                "Il y a 10 types de personnes : celles qui comprennent le binaire et les autres.",
                "Mon code marche, donc je ne touche plus à rien. Jusqu’à demain.",
                "Debugger, c’est comme être un détective dans un roman où tu es aussi le coupable.",
                "Le plus dur, c’est de nommer les variables. Et vider le cache. Et les fuseaux horaires.",
            ],
            "dad_jokes": [
                "Je connais une blague sur les ascenseurs… elle a ses hauts et ses bas.",
                "Pourquoi la tomate est rouge ? Parce qu’elle a vu la sauce.",
                "Le futur, c’est maintenant… sauf pour mon réveil.",
                "Je voulais te raconter une blague sur la construction… mais je travaille encore dessus.",
            ],
        }

        # Mémoire pour éviter les répétitions immédiates
        self._last_joke_by_category: Dict[str, Optional[str]] = {cat: None for cat in self.jokes}

    def add_joke(self, category: str, joke: str) -> None:
        """Ajoute une blague à une catégorie (crée la catégorie si elle n'existe pas)."""
        self.jokes.setdefault(category, [])
        self.jokes[category].append(joke)
        if category not in self._last_joke_by_category:
            self._last_joke_by_category[category] = None

    def get_categories(self) -> List[str]:
        """Retourne la liste des catégories disponibles."""
        return list(self.jokes.keys())

    def random_joke(self, category: Optional[str] = None) -> str:
        """Retourne une blague aléatoire. Si category est None, choisit une catégorie au hasard."""
        if not self.jokes:
            return "Pas de blagues disponibles. Ajoute-en avec add_joke()."

        if category is None:
            category = random.choice(self.get_categories())
        elif category not in self.jokes or not self.jokes[category]:
            return f"Aucune blague dans la catégorie « {category} ». Catégories: {', '.join(self.get_categories())}"

        jokes_list = self.jokes[category]

        # Évite la répétition immédiate
        if len(jokes_list) > 1 and self._last_joke_by_category.get(category) in jokes_list:
            candidates = [j for j in jokes_list if j != self._last_joke_by_category[category]]
            chosen = random.choice(candidates)
        else:
            chosen = random.choice(jokes_list)

        self._last_joke_by_category[category] = chosen
        return chosen

def main():
    gen = JokeGenerator(seed=None)  # Mets un entier pour obtenir des résultats reproductibles
    print("Bienvenue dans le générateur de blagues !")
    print("Catégories disponibles:", ", ".join(gen.get_categories()))
    print("Tape une catégorie pour une blague ciblée, ou appuie sur Entrée pour une blague aléatoire.")
    print("Tape 'add' pour ajouter une blague, 'quit' pour quitter.")

    while True:
        user_input = input("> ").strip().lower()
        if user_input in ("quit", "exit", "q"):
            print("À bientôt !")
            break
        elif user_input == "add":
            cat = input("Catégorie: ").strip()
            joke = input("Blague: ").strip()
            if joke:
                gen.add_joke(cat, joke)
                print(f"Blague ajoutée dans « {cat} ».")
            else:
                print("Blague vide, annulé.")
        elif user_input == "":
            print(gen.random_joke())
        else:
            print(gen.random_joke(category=user_input))

if __name__ == "__main__":
    main()
