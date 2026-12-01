# STEP 30.1.1 - Prepare municipality-to-ORA mapping

import csv
import json
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

COORDINATES_FILE = (
    PROJECT_DIR / "Data" / "coordenadas_municipios.json"
)

OUTPUT_DIR = PROJECT_DIR / "Data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "municipality_ora_mapping.csv"

with open(COORDINATES_FILE, "r", encoding="utf-8") as file:
    coordinates_data = json.load(file)

municipalities = coordinates_data["municipios"]

municipality_ids = [m["id"] for m in municipalities]

if len(municipalities) != 135:
    raise ValueError("Expected 135 municipalities.")

if len(set(municipality_ids)) != 135:
    raise ValueError("Duplicate municipality IDs detected.")

columns = [
    "municipio_id",
    "municipio_nombre",
    "ora_zone",
    "assignment_status"
]

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(columns)

    for municipality in municipalities:
        writer.writerow([
            municipality["id"],
            municipality["nombre"],
            "",
            "pending_verification"
        ])

print("\nORA MUNICIPALITY MAPPING PREPARATION")
print("Municipalities:", len(municipalities))
print("Unique IDs:", len(set(municipality_ids)))
print("Output file:", OUTPUT_FILE)
print("STEP 30.1.1: COMPLETED")


# - Assign Buenos Aires Norte municipalities

import unicodedata

norte_names = """
Alberti
Florentino Ameghino
Arrecifes
Baradero
Bolívar
Bragado
Campana
Capitán Sarmiento
Carlos Casares
Carmen de Areco
Chacabuco
Chivilcoy
Colón
Daireaux
Escobar
Exaltación de la Cruz
General Arenales
General Pinto
General Viamonte
Hipólito Yrigoyen
Junín
Leandro N. Alem
Lincoln
Mercedes
9 de Julio
Pehuajó
Pergamino
Ramallo
Rojas
Salto
San Andrés de Giles
San Antonio de Areco
San Fernando
San Nicolás
San Pedro
Suipacha
Zárate
""".strip().splitlines()


def normalize_name(name):
    name = unicodedata.normalize("NFKD", name)
    name = "".join(
        character for character in name
        if not unicodedata.combining(character)
    )
    return " ".join(name.casefold().split())


norte_normalized = {
    normalize_name(name) for name in norte_names
}

matched = []
unmatched = []

for municipality in municipalities:
    if normalize_name(municipality["nombre"]) in norte_normalized:
        matched.append(municipality)
        
matched_names = {
    normalize_name(m["nombre"]) for m in matched
}

for name in norte_names:
    if normalize_name(name) not in matched_names:
        unmatched.append(name)

print("\nBUENOS AIRES NORTE MATCHING")
print("Names supplied:", len(norte_names))
print("Municipalities matched:", len(matched))
print("Unmatched names:", unmatched)

if len(matched) == 37 and not unmatched:
    print("BUENOS AIRES NORTE MATCHING: PASSED")
else:
    print("BUENOS AIRES NORTE MATCHING: REVIEW REQUIRED")

#  - Validate Buenos Aires Oeste

oeste_names = """
Adolfo Alsina
Carlos Tejedor
General Villegas
Guaminí
Pellegrini
Rivadavia
Salliqueló
Trenque Lauquen
Tres Lomas
""".strip().splitlines()

oeste_normalized = {
    normalize_name(name) for name in oeste_names
}

matched_oeste = [
    municipality
    for municipality in municipalities
    if normalize_name(municipality["nombre"]) in oeste_normalized
]

matched_oeste_names = {
    normalize_name(m["nombre"]) for m in matched_oeste
}

unmatched_oeste = [
    name for name in oeste_names
    if normalize_name(name) not in matched_oeste_names
]

overlap = {
    m["id"] for m in matched
} & {
    m["id"] for m in matched_oeste
}

print("\nBUENOS AIRES OESTE MATCHING")
print("Names supplied:", len(oeste_names))
print("Municipalities matched:", len(matched_oeste))
print("Unmatched names:", unmatched_oeste)
print("Overlapping municipalities with Norte:", len(overlap))

if (
    len(oeste_names) == 9
    and len(matched_oeste) == 9
    and not unmatched_oeste
    and not overlap
):
    print("BUENOS AIRES OESTE MATCHING: PASSED")
else:
    print("BUENOS AIRES OESTE MATCHING: REVIEW REQUIRED")

# - Validate Cuenca del Salado y Depresion de Laprida

salado_names = """
Ayacucho
Azul
Cañuelas
Castelli
Chascomús
Brandsen
Dolores
General Alvear
General Belgrano
General Guido
General La Madrid
General Las Heras
General Lavalle
General Juan Madariaga
General Paz
Adolfo Gonzales Chaves
La Plata
Laprida
Las Flores
Lobos
Magdalena
Maipú
Mar Chiquita
Marcos Paz
Monte
Navarro
Olavarría
Pila
Punta Indio
Rauch
Roque Pérez
Saladillo
San Vicente
Tapalqué
Tordillo
25 de Mayo
""".strip().splitlines()

salado_normalized = {
    normalize_name(name) for name in salado_names
}

matched_salado = [
    municipality
    for municipality in municipalities
    if normalize_name(municipality["nombre"]) in salado_normalized
]

matched_salado_names = {
    normalize_name(m["nombre"]) for m in matched_salado
}

unmatched_salado = [
    name for name in salado_names
    if normalize_name(name) not in matched_salado_names
]

previous_ids = {
    m["id"] for m in matched
} | {
    m["id"] for m in matched_oeste
}

salado_ids = {
    m["id"] for m in matched_salado
}

overlap_salado = previous_ids & salado_ids

print("\nCUENCA DEL SALADO MATCHING")
print("Names supplied:", len(salado_names))
print("Municipalities matched:", len(matched_salado))
print("Unmatched names:", unmatched_salado)
print("Overlapping municipalities:", len(overlap_salado))

if (
    len(salado_names) == 36
    and len(matched_salado) == 36
    and not unmatched_salado
    and not overlap_salado
):
    print("CUENCA DEL SALADO MATCHING: PASSED")
else:
    print("CUENCA DEL SALADO MATCHING: REVIEW REQUIRED")

#  - Investigate General Madariaga naming

print("\nGENERAL MADARIAGA NAME INVESTIGATION")

for municipality in municipalities:
    name = municipality["nombre"]

    if "madariaga" in normalize_name(name):
        print("Municipality ID:", municipality["id"])
        print("Name in coordinates:", name)
        print("Normalized name:", normalize_name(name))

        
# - Buenos Aires Sudoeste matching

sudoeste_names = [
    "Bahía Blanca",
    "Patagones",
    "Coronel Dorrego",
    "Coronel Pringles",
    "Coronel de Marina Leonardo Rosales",
    "Coronel Suárez",
    "Puan",
    "Saavedra",
    "Tornquist",
    "Tres Arroyos",
    "Villarino"
]

sudoeste_normalized = {
    normalize_name(name) for name in sudoeste_names
}

matched_sudoeste = [
    municipality for municipality in municipalities
    if normalize_name(municipality["nombre"]) in sudoeste_normalized
]

matched_sudoeste_names = {
    normalize_name(m["nombre"]) for m in matched_sudoeste
}

unmatched_sudoeste = [
    name for name in sudoeste_names
    if normalize_name(name) not in matched_sudoeste_names
]

sudoeste_ids = {m["id"] for m in matched_sudoeste}

# Check overlaps with the three previously validated regions

overlap_sudoeste = sudoeste_ids & (
    previous_ids | salado_ids
)

print("\nBUENOS AIRES SUDOESTE MATCHING")
print("Names supplied:", len(sudoeste_names))
print("Municipalities matched:", len(matched_sudoeste))
print("Unmatched names:", unmatched_sudoeste)
print("Overlapping municipalities:", len(overlap_sudoeste))

if (
    len(matched_sudoeste) == 11
    and not unmatched_sudoeste
    and not overlap_sudoeste
):
    print("BUENOS AIRES SUDOESTE MATCHING: PASSED")
else:
    print("BUENOS AIRES SUDOESTE MATCHING: REVIEW REQUIRED")



# - Investigate Coronel Rosales naming

print("\nCORONEL ROSALES NAME INVESTIGATION")

for municipality in municipalities:
    name = municipality["nombre"]

    if "rosales" in normalize_name(name):
        print("Municipality ID:", municipality["id"])
        print("Name in coordinates:", name)
        print("Normalized name:", normalize_name(name))


# - Validate Mar y Sierras

mar_sierras_names = [
    "Balcarce",
    "Benito Juárez",
    "General Alvarado",
    "General Pueyrredón",
    "Lobería",
    "Necochea",
    "San Cayetano",
    "Tandil"
]

mar_sierras_normalized = {
    normalize_name(name) for name in mar_sierras_names
}

matched_mar_sierras = [
    municipality for municipality in municipalities
    if normalize_name(municipality["nombre"])
    in mar_sierras_normalized
]

matched_mar_sierras_names = {
    normalize_name(m["nombre"])
    for m in matched_mar_sierras
}

unmatched_mar_sierras = [
    name for name in mar_sierras_names
    if normalize_name(name) not in matched_mar_sierras_names
]

mar_sierras_ids = {
    m["id"] for m in matched_mar_sierras
}

previous_ids = (
    {m["id"] for m in matched}
    | {m["id"] for m in matched_oeste}
    | salado_ids
    | sudoeste_ids
)

overlap_mar_sierras = mar_sierras_ids & previous_ids

print("\nMAR Y SIERRAS MATCHING")
print("Names supplied:", len(mar_sierras_names))
print("Municipalities matched:", len(matched_mar_sierras))
print("Unmatched names:", unmatched_mar_sierras)
print("Overlapping municipalities:", len(overlap_mar_sierras))

if (
    len(mar_sierras_names) == 8
    and len(matched_mar_sierras) == 8
    and not unmatched_mar_sierras
    and not overlap_mar_sierras
):
    print("MAR Y SIERRAS MATCHING: PASSED")
else:
    print("MAR Y SIERRAS MATCHING: REVIEW REQUIRED")


# - Identify unassigned municipalities

all_assigned_ids = (
    {m["id"] for m in matched}
    | {m["id"] for m in matched_oeste}
    | salado_ids
    | sudoeste_ids
    | mar_sierras_ids
)

unassigned_municipalities = [
    municipality
    for municipality in municipalities
    if municipality["id"] not in all_assigned_ids
]

print("\nUNASSIGNED MUNICIPALITY VALIDATION")
print("Total municipalities:", len(municipalities))
print("Assigned municipalities:", len(all_assigned_ids))
print("Unassigned municipalities:", len(unassigned_municipalities))

print("\nUnassigned municipality names:")

for municipality in sorted(
    unassigned_municipalities,
    key=lambda m: m["nombre"]
):
    print(municipality["nombre"])

if (
    len(municipalities) == 135
    and len(all_assigned_ids) == 101
    and len(unassigned_municipalities) == 34
):
    print("\nUNASSIGNED MUNICIPALITY COUNT: PASSED")
else:
    print("\nUNASSIGNED MUNICIPALITY COUNT: REVIEW REQUIRED")


#  - Save municipality regional assignments

region_by_id = {}

regional_groups = [
    ("Buenos Aires Norte", matched),
    ("Buenos Aires Oeste", matched_oeste),
    ("Cuenca del Salado y Depresion de Laprida", matched_salado),
    ("Buenos Aires Sudoeste", matched_sudoeste),
    ("Mar y Sierras", matched_mar_sierras)
]

for region_name, group in regional_groups:
    for municipality in group:
        municipality_id = municipality["id"]

        if municipality_id in region_by_id:
            raise ValueError(
                f"Duplicate regional assignment: {municipality_id}"
            )

        region_by_id[municipality_id] = region_name

if len(region_by_id) != 101:
    raise ValueError("Expected exactly 101 assigned municipalities.")

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(columns)

    for municipality in municipalities:
        municipality_id = municipality["id"]

        if municipality_id in region_by_id:
            region = region_by_id[municipality_id]
            status = "working_assignment"
        else:
            region = ""
            status = "unassigned"

        writer.writerow([
            municipality_id,
            municipality["nombre"],
            region,
            status
        ])

print("\nREGIONAL MAPPING EXPORT")
print("Total municipalities:", len(municipalities))
print("Assigned municipalities:", len(region_by_id))
print("Unassigned municipalities:",
      len(municipalities) - len(region_by_id))
print("Output file:", OUTPUT_FILE)
print("STEP 30.1.8: COMPLETED")


