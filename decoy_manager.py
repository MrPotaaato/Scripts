# Voici un script Python prêt à l’emploi pour gérer une bibliothèque d’appeaux (ajout, recherche, inventaire, prêt/retour, export/import JSON). Il gère des catégories, matériaux, tonalités, état, localisation, historique de prêts et tags.
# Conseils rapides:
# 
#     Sauvegarde/charge ta bibliothèque avec: export > appeaux.json et import < appeaux.json
#     Catégories suggérées: vent, bouche, friction, électronique, sifflet; espèces: canard, oie, palombe, chevreuil, renard.
#     Ajoute des champs spécifiques si besoin (fréquence en Hz, portée estimée, météo idéale) en étendant la dataclass Appeau.

#!/usr/bin/env python3
# coding: utf-8

import json
import sys
from dataclasses import dataclass, asdict, field
from typing import List, Optional, Dict
from datetime import datetime

# ----------------------------
# Modèle de données
# ----------------------------

@dataclass
class LoanRecord:
    borrower: str
    date_out: str  # ISO 8601
    date_in: Optional[str] = None
    notes: Optional[str] = None

@dataclass
class Appeau:
    id: str
    name: str
    species_target: str                # ex: canard colvert, oie, chevreuil, palombe...
    category: str                      # ex: vent, bouche, électronique, friction, sifflet
    material: str                      # ex: bois, acrylique, polycarbonate, corne
    tone: str                          # ex: grave, médium, aigu
    brand: Optional[str] = None
    notes: Optional[str] = None
    location: Optional[str] = None     # ex: armoire A, sac 2
    condition: str = "bon"             # ex: neuf, bon, usé, à réparer
    tags: List[str] = field(default_factory=list)
    is_available: bool = True
    loan_history: List[LoanRecord] = field(default_factory=list)

# ----------------------------
# Gestionnaire de bibliothèque
# ----------------------------

class AppeauLibrary:
    def __init__(self):
        self.items: Dict[str, Appeau] = {}

    # CRUD de base
    def add(self, appeau: Appeau) -> None:
        if appeau.id in self.items:
            raise ValueError(
f"Un appeau avec l'ID « 
{
appeau
.
id
}
 » existe déjà."
)
        self.items[appeau.id] = appeau

    def remove(self, appeau_id: str) -> None:
        if appeau_id not in self.items:
            raise KeyError(
f"ID inconnu: 
{
appeau_id
}
"
)
        del self.items[appeau_id]

    def get(self, appeau_id: str) -> Appeau:
        if appeau_id not in self.items:
            raise KeyError(
f"ID inconnu: 
{
appeau_id
}
"
)
        return self.items[appeau_id]

    def list_all(self) -> List[Appeau]:
        return list(self.items.values())

    # Emprunt / retour
    def loan_out(self, appeau_id: str, borrower: str, notes: Optional[str] = None) -> None:
        a = self.get(appeau_id)
        if not a.is_available:
            raise RuntimeError(
f"L'appeau « 
{
appeau_id
}
 » est déjà emprunté."
)
        a.is_available = False
        a.loan_history.append(LoanRecord(borrower=borrower, date_out=now_iso(), notes=notes))

    def loan_back(self, appeau_id: str, notes: Optional[str] = None) -> None:
        a = self.get(appeau_id)
        if a.is_available:
            raise RuntimeError(
f"L'appeau « 
{
appeau_id
}
 » n'est pas emprunté."
)
        a.is_available = True
        # Marquer le dernier prêt comme revenu
        for record in reversed(a.loan_history):
            if record.date_in is None:
                record.date_in = now_iso()
                if notes:
                    record.notes = (record.notes + " | " + notes) if record.notes else notes
                break

    # Mise à jour rapide
    def update_location(self, appeau_id: str, location: str) -> None:
        a = self.get(appeau_id)
        a.location = location

    def update_condition(self, appeau_id: str, condition: str) -> None:
        a = self.get(appeau_id)
        a.condition = condition

    def add_tag(self, appeau_id: str, tag: str) -> None:
        a = self.get(appeau_id)
        if tag not in a.tags:
            a.tags.append(tag)

    def remove_tag(self, appeau_id: str, tag: str) -> None:
        a = self.get(appeau_id)
        a.tags = [t for t in a.tags if t != tag]

    # Recherche / filtrage
    def search(self,
               text: Optional[str] = None,
               species: Optional[str] = None,
               category: Optional[str] = None,
               material: Optional[str] = None,
               tone: Optional[str] = None,
               available: Optional[bool] = None,
               tags: Optional[List[str]] = None) -> List[Appeau]:
        results = []
        for a in self.items.values():
            if text and not contains_any(text, [a.name, a.brand or "", a.notes or "", a.location or ""]):
                continue
            if species and a.species_target.lower() != species.lower():
                continue
            if category and a.category.lower() != category.lower():
                continue
            if material and a.material.lower() != material.lower():
                continue
            if tone and a.tone.lower() != tone.lower():
                continue
            if available is not None and a.is_available != available:
                continue
            if tags and not set(t.lower() for t in tags).issubset(set(t.lower() for t in a.tags)):
                continue
            results.append(a)
        return results

    # Import / export JSON
    def to_json(self) -> str:
        payload = [serialize_appeau(a) for a in self.items.values()]
        return json.dumps(payload, ensure_ascii=False, indent=2)

    def load_json(self, data: str) -> None:
        items = json.loads(data)
        self.items.clear()
        for obj in items:
            appeau = deserialize_appeau(obj)
            self.items[appeau.id] = appeau

# ----------------------------
# Utilitaires
# ----------------------------

def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")

def contains_any(text: str, haystack: List[str]) -> bool:
    t = text.lower()
    return any(t in h.lower() for h in haystack if h)

def serialize_appeau(a: Appeau) -> dict:
    d = asdict(a)
    # dataclasses asdict marche pour LoanRecord aussi
    return d

def deserialize_appeau(d: dict) -> Appeau:
    # Reconstruire les LoanRecord
    history = [LoanRecord(**rec) for rec in d.get("loan_history", [])]
    return Appeau(
        id=d["id"],
        name=d["name"],
        species_target=d["species_target"],
        category=d["category"],
        material=d["material"],
        tone=d["tone"],
        brand=d.get("brand"),
        notes=d.get("notes"),
        location=d.get("location"),
        condition=d.get("condition", "bon"),
        tags=d.get("tags", []),
        is_available=d.get("is_available", True),
        loan_history=history
    )

# ----------------------------
# CLI simple
# ----------------------------

USAGE = """Bibliothèque d'appeaux — commandes:
  add <id> <name> <species> <category> <material> <tone>    Ajoute un appeau
  rm <id>                                                   Supprime un appeau
  list                                                      Liste tous les appeaux
  get <id>                                                  Affiche un appeau
  loan <id> <borrower> [notes]                              Marque comme emprunté
  back <id> [notes]                                         Marque comme revenu
  loc <id> <location>                                       Met à jour la localisation
  cond <id> <condition>                                     Met à jour l'état (neuf/bon/usé/à réparer)
  tag-add <id> <tag>                                        Ajoute un tag
  tag-rm <id> <tag>                                         Supprime un tag
  search [--text TXT] [--species S] [--category C] [--material M]
         [--tone T] [--available yes|no] [--tags t1,t2]     Recherche filtrée
  export                                                    Exporte en JSON vers stdout
  import                                                    Importe depuis stdin (JSON)
  help                                                      Affiche l'aide
Exemples:
  add A001 "Canard Pro" "canard colvert" "bouche" "acrylique" "grave"
  loan A001 "Jean Dupont" "Sortie marais"
  back A001 "Rinçage effectué"
  search --species "canard colvert" --available yes
"""

def main(argv: Optional[List[str]] = None):
    argv = argv if argv is not None else sys.argv[1:]
    lib = AppeauLibrary()

    if not argv or argv[0] == "help":
        print(USAGE)
        return

    cmd = argv[0]

    try:
        if cmd == "add":
            if len(argv) < 7:
                print("Arguments insuffisants.\n", USAGE)
                return
            a = Appeau(
                id=argv[1],
                name=argv[2],
                species_target=argv[3],
                category=argv[4],
                material=argv[5],
                tone=argv[6]
            )
            lib.add(a)
            print(
f"Ajouté: 
{
a
.
id
}
 — 
{
a
.
name
}
"
)

        elif cmd == "rm":
            lib.remove(argv[1])
            print(
f"Supprimé: 
{
argv
[
1
]
}
"
)

        elif cmd == "list":
            items = lib.list_all()
            if not items:
                print("Aucun appeau.")
            for a in items:
                print(
f"- 
{
a
.
id
}
: 
{
a
.
name
}
 [
{
a
.
species_target
}
] (
{
a
.
category
}
, 
{
a
.
material
}
, 
{
a
.
tone
}
) — 
{
'disponible'
if
 a
.
is_available 
else
'emprunté'
}
"
)

        elif cmd == "get":
            a = lib.get(argv[1])
            print(json.dumps(serialize_appeau(a), ensure_ascii=False, indent=2))

        elif cmd == "loan":
            appeau_id = argv[1]
            borrower = argv[2]
            notes = " ".join(argv[3:]) if len(argv) > 3 else None
            lib.loan_out(appeau_id, borrower, notes)
            print(
f"Emprunté: 
{
appeau_id
}
 par 
{
borrower
}
"
)

        elif cmd == "back":
            appeau_id = argv[1]
            notes = " ".join(argv[2:]) if len(argv) > 2 else None
            lib.loan_back(appeau_id, notes)
            print(
f"Retourné: 
{
appeau_id
}
"
)

        elif cmd == "loc":
            appeau_id = argv[1]; location = argv[2]
            lib.update_location(appeau_id, location)
            print(
f"Localisation mise à jour: 
{
appeau_id
}
 -> 
{
location
}
"
)

        elif cmd == "cond":
            appeau_id = argv[1]; condition = argv[2]
            lib.update_condition(appeau_id, condition)
            print(
f"État mis à jour: 
{
appeau_id
}
 -> 
{
condition
}
"
)

        elif cmd == "tag-add":
            appeau_id = argv[1]; tag = argv[2]
            lib.add_tag(appeau_id, tag)
            print(
f"Tag ajouté: 
{
appeau_id
}
 + 
{
tag
}
"
)

        elif cmd == "tag-rm":
            appeau_id = argv[1]; tag = argv[2]
            lib.remove_tag(appeau_id, tag)
            print(
f"Tag supprimé: 
{
appeau_id
}
 - 
{
tag
}
"
)

        elif cmd == "search":
            # Parsing simple des options
            opt = parse_search_options(argv[1:])
            results = lib.search(**opt)
            if not results:
                print("Aucun résultat.")
            for a in results:
                print(
f"- 
{
a
.
id
}
: 
{
a
.
name
}
 [
{
a
.
species_target
}
] — 
{
'disponible'
if
 a
.
is_available 
else
'emprunté'
}
"
)

        elif cmd == "export":
            print(lib.to_json())

        elif cmd == "import":
            data = sys.stdin.read()
            lib.load_json(data)
            print("Import terminé.")

        else:
            print("Commande inconnue.\n", USAGE)

    except (IndexError, KeyError, ValueError, RuntimeError) as e:
        print(
f"Erreur: 
{
e
}
"
)

def parse_search_options(args: List[str]) -> dict:
    opt = {
        "text": None,
        "species": None,
        "category": None,
        "material": None,
        "tone": None,
        "available": None,
        "tags": None
    }
    i = 0
    while i < len(args):
        if args[i] == "--text":
            opt["text"] = args[i+1]; i += 2
        elif args[i] == "--species":
            opt["species"] = args[i+1]; i += 2
        elif args[i] == "--category":
            opt["category"] = args[i+1]; i += 2
        elif args[i] == "--material":
            opt["material"] = args[i+1]; i += 2
        elif args[i] == "--tone":
            opt["tone"] = args[i+1]; i += 2
        elif args[i] == "--available":
            val = args[i+1].lower()
            opt["available"] = True if val in ("yes", "true", "1") else False if val in ("no", "false", "0") else None
            i += 2
        elif args[i] == "--tags":
            opt["tags"] = [t.strip() for t in args[i+1].split(",") if t.strip()]
            i += 2
        else:
            i += 1
    return opt

if __name__ == "__main__":
    main()
