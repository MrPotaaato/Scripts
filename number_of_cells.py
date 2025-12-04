# Voici un script Python qui estime le nombre de particules (cellules/agents biologiques) présentes en suspension dans l’air après un éternuement, via un modèle simplifié. Il prend en compte des hypothèses paramétrables: volume d’air considéré, volume de gouttelettes émises, taille moyenne des gouttelettes, fraction de gouttelettes contenant des cellules, dépôt/évaporation, et temps écoulé.
# Le modèle n’est qu’une approximation pédagogique. Ajuste les paramètres selon des sources scientifiques si tu en as.
# Notes:
# 
#     Le volume total de gouttelettes et le diamètre moyen varient fortement selon les études et les individus.
#     La “fraction de gouttelettes infectées” et le “nombre moyen de cellules par goutte” sont des estimations simplifiées.
#     La demi-vie modélise ventilation, filtration, sédimentation continue; adapte-la à ton environnement (fenêtre ouverte, VMC, purificateur HEPA, etc.).

import math
from dataclasses import dataclass

@dataclass
class SneezeParams:
    # Volume d'air (m³) dans lequel on fait l'estimation (ex: une pièce ou un volume local autour de la personne)
    air_volume_m3: float = 30.0  # pièce ~12 m² x 2.5 m
    # Volume total de gouttelettes émis par un éternuement (mL -> converti en m³)
    droplet_volume_ml: float = 0.5  # ordre de grandeur (0.1 à quelques mL)
    # Diamètre moyen des gouttelettes (micromètres)
    droplet_diameter_um: float = 50.0
    # Fraction de gouttelettes contenant au moins une cellule (bactéries/virus portés par cellules épithéliales, etc.)
    fraction_infected_droplets: float = 0.2
    # Nombre moyen de cellules/particules biologiques par gouttelette "infectée"
    mean_cells_per_infected_droplet: float = 1.5
    # Fraction des gouttelettes qui restent en suspension après dépôt initial (gravité, impact surfaces)
    fraction_remaining_after_deposition: float = 0.4
    # Modèle d’évaporation: fraction résiduelle (nombre de particules restant en aérien après évaporation/assèchement)
    evaporation_residual_fraction: float = 0.7
    # Temps écoulé après l’éternuement (minutes)
    minutes_after_sneeze: float = 10.0
    # Décroissance/extraction (ventilation, dépôt continu): demi-vie en minutes des particules en suspension
    half_life_minutes: float = 20.0

def volume_sphere(diameter_m: float) -> float:
    r = diameter_m / 2.0
    return (4.0/3.0) * math.pi * (r ** 3)

def estimate_cells_in_air(params: SneezeParams) -> dict:
    # Conversions
    droplet_volume_m3 = params.droplet_volume_ml / 1_000_000.0  # mL -> m³
    diameter_m = params.droplet_diameter_um * 1e-6

    # 1) Estimer le nombre total de gouttelettes
    # Hypothèse: tout le volume de gouttelettes est réparti en gouttes de taille moyenne
    mean_droplet_vol_m3 = volume_sphere(diameter_m)
    total_droplets = droplet_volume_m3 / mean_droplet_vol_m3 if mean_droplet_vol_m3 > 0 else 0

    # 2) Gouttelettes "infectées" (portant cellules/agents)
    infected_droplets = total_droplets * params.fraction_infected_droplets

    # 3) Nombre total de cellules/particules biologiques initialement émises
    initial_cells = infected_droplets * params.mean_cells_per_infected_droplet

    # 4) Après dépôt initial (une partie tombe sédimente/impact surfaces)
    after_deposition_cells = initial_cells * params.fraction_remaining_after_deposition

    # 5) Après évaporation/assèchement (certaines restent sous forme de noyaux de gouttelettes)
    airborne_cells_initial = after_deposition_cells * params.evaporation_residual_fraction

    # 6) Décroissance dans l’air avec une demi-vie (ventilation, filtration, dépôt continu)
    if params.half_life_minutes > 0:
        decay_factor = 0.5 ** (params.minutes_after_sneeze / params.half_life_minutes)
    else:
        decay_factor = 1.0
    airborne_cells_now = airborne_cells_initial * decay_factor

    # 7) Concentration par m³
    concentration_per_m3 = airborne_cells_now / params.air_volume_m3 if params.air_volume_m3 > 0 else float('inf')

    return {
        "total_droplets_estimate": total_droplets,
        "infected_droplets_estimate": infected_droplets,
        "initial_cells_estimate": initial_cells,
        "airborne_cells_initial": airborne_cells_initial,
        "airborne_cells_now": airborne_cells_now,
        "concentration_cells_per_m3": concentration_per_m3,
        "assumptions": params
    }

def pretty_print(result: dict):
    print("Estimation des cellules/particules en suspension après un éternuement")
    print("— Hypothèses principales —")
    a = result["assumptions"]
    print(
f"Volume d'air: 
{
a
.
air_volume_m3
:
.2f
}
 m³"
)
    print(
f"Volume de gouttelettes: 
{
a
.
droplet_volume_ml
:
.3f
}
 mL"
)
    print(
f"Diamètre moyen gouttelettes: 
{
a
.
droplet_diameter_um
:
.1f
}
 µm"
)
    print(
f"Fraction de gouttes infectées: 
{
a
.
fraction_infected_droplets
:
.2f
}
"
)
    print(
f"Cellules/goutte infectée (moyenne): 
{
a
.
mean_cells_per_infected_droplet
:
.2f
}
"
)
    print(
f"Fraction restante après dépôt initial: 
{
a
.
fraction_remaining_after_deposition
:
.2f
}
"
)
    print(
f"Fraction résiduelle après évaporation: 
{
a
.
evaporation_residual_fraction
:
.2f
}
"
)
    print(
f"Temps écoulé: 
{
a
.
minutes_after_sneeze
:
.1f
}
 min"
)
    print(
f"Demi-vie en air: 
{
a
.
half_life_minutes
:
.1f
}
 min"
)
    print("\n— Résultats —")
    print(
f"Gouttelettes totales (est.): 
{
result
[
'total_droplets_estimate'
]
:
.2e
}
"
)
    print(
f"Gouttelettes infectées (est.): 
{
result
[
'infected_droplets_estimate'
]
:
.2e
}
"
)
    print(
f"Cellules/particules initiales (est.): 
{
result
[
'initial_cells_estimate'
]
:
.2e
}
"
)
    print(
f"En suspension au départ (après dépôt+évap.): 
{
result
[
'airborne_cells_initial'
]
:
.2e
}
"
)
    print(
f"En suspension maintenant: 
{
result
[
'airborne_cells_now'
]
:
.2e
}
"
)
    print(
f"Concentration (par m³): 
{
result
[
'concentration_cells_per_m3'
]
:
.2e
}
 cellules/m³"
)

def main():
    # Ajuste les paramètres selon le contexte réel
    params = SneezeParams(
        air_volume_m3=30.0,
        droplet_volume_ml=0.5,
        droplet_diameter_um=50.0,
        fraction_infected_droplets=0.2,
        mean_cells_per_infected_droplet=1.5,
        fraction_remaining_after_deposition=0.4,
        evaporation_residual_fraction=0.7,
        minutes_after_sneeze=10.0,
        half_life_minutes=20.0
    )
    result = estimate_cells_in_air(params)
    pretty_print(result)

if __name__ == "__main__":
    main()
