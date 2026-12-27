"""
Prepara los datos de Inside Airbnb (Madrid) para el análisis.

Lee los archivos originales de data/raw/ y genera data/processed/anuncios.csv,
con las columnas que se usan en el análisis y las variables derivadas.

Uso:  python src/preparar_datos.py
"""
from pathlib import Path
import re
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RAW, PROC = RAIZ / "data" / "raw", RAIZ / "data" / "processed"
PROC.mkdir(parents=True, exist_ok=True)

SOL = (40.41689, -3.70348)          # Puerta del Sol, km 0


def distancia_km(lat, lon, lat0, lon0):
    """Distancia en línea recta (fórmula del semiverseno)."""
    lat, lon, lat0, lon0 = map(np.radians, (lat, lon, lat0, lon0))
    a = (np.sin((lat - lat0) / 2) ** 2
         + np.cos(lat) * np.cos(lat0) * np.sin((lon - lon0) / 2) ** 2)
    return 2 * 6371.0 * np.arcsin(np.sqrt(a))


def banos(texto):
    """'1.5 baths' -> 1.5 ; 'Half-bath' -> 0.5 ; vacío -> NaN."""
    if not isinstance(texto, str):
        return np.nan
    if "half" in texto.lower():
        return 0.5
    m = re.search(r"[\d.]+", texto)
    return float(m.group()) if m else np.nan


def tipo_licencia(texto):
    """Clasifica el campo de licencia que declara el anfitrión.

    Busca números de registro nacionales (ES + 4 letras + dígitos) y
    regionales de la Comunidad de Madrid (VT-xxxx, AM-xxxx...). Un número formado solo
    por ceros se considera de relleno.
    """
    if not isinstance(texto, str) or not texto.strip():
        return "Sin licencia declarada"
    t = texto.lower()
    nacionales = re.findall(r"es[a-z]{4}([0-9a-z]{10,})", t)
    # regionales: VT (vivienda turística), AM (apartamento), HM/HS (hostales)...
    regionales = re.findall(r"\b(?:vt|am|hm|hs|ht|tr)-?(\d+)", t)
    validos = ([n for n in nacionales if re.search(r"[1-9]", n)]
               + [n for n in regionales if int(n) > 0])
    if validos:
        return "Con número de registro"
    if nacionales or regionales:
        return "Número de relleno (ceros)"
    if "exempt" in t:
        return "Declarado exento"
    return "Otro texto"


def main():
    d = pd.read_csv(RAW / "listings.csv.gz", low_memory=False)

    a = pd.DataFrame({
        "id": d["id"],
        "host_id": d["host_id"],
        "distrito": d["neighbourhood_group_cleansed"],
        "barrio": d["neighbourhood_cleansed"],
        "lat": d["latitude"],
        "lon": d["longitude"],
        "tipo_propiedad": d["property_type"],
        "capacidad": d["accommodates"],
        "dormitorios": d["bedrooms"],
        "banos": d["bathrooms_text"].map(banos),
        "precio": d["price"].str.replace(r"[$,]", "", regex=True).astype(float),
        "noches_min": d["minimum_nights"],
        "disponibilidad_365": d["availability_365"],
        "resenas_total": d["number_of_reviews"],
        "resenas_12m": d["number_of_reviews_ltm"],
        "puntuacion": d["review_scores_rating"],
        "superanfitrion": d["host_is_superhost"].eq("t"),
        "anios_anfitrion": d["hosts_time_as_host_years"],
        "ubicacion_anfitrion": d["host_location"],
        "anuncios_anfitrion": d["calculated_host_listings_count"],
        "ocupacion_est": d["estimated_occupancy_l365d"],
        "ingresos_est": d["estimated_revenue_l365d"],
        "licencia_texto": d["license"],
        "primera_resena": pd.to_datetime(d["first_review"]),
    })

    # Tipo de alojamiento agrupado
    a["tipo"] = d["room_type"].map({"Entire home/apt": "Piso entero",
                                    "Private room": "Habitación privada",
                                    "Shared room": "Otros", "Hotel room": "Otros"})
    # Anuncio activo: al menos una reseña en los últimos 12 meses
    a["activo"] = a["resenas_12m"] >= 1
    # Perfil del anfitrión según su número de anuncios
    a["perfil"] = pd.cut(a["anuncios_anfitrion"], [0, 1, 5, 20, np.inf],
                         labels=["Particular (1)", "Pequeño (2-5)",
                                 "Mediano (6-20)", "Gran gestor (>20)"])
    a["profesional"] = a["anuncios_anfitrion"] > 5
    a["dist_sol_km"] = distancia_km(a["lat"], a["lon"], *SOL)
    a["licencia"] = a["licencia_texto"].map(tipo_licencia)

    # Precio válido (misma regla que en el trabajo de clase):
    # - se descartan los precios de menos de 15 euros;
    # - por encima de 1000 euros solo se conservan los pisos enteros activos;
    #   las habitaciones y los anuncios sin uso a esos precios son de relleno.
    relleno = (a["precio"] > 1000) & ((a["tipo"] != "Piso entero") | ~a["activo"])
    a["precio_valido"] = a["precio"].notna() & (a["precio"] >= 15) & ~relleno
    # Los ingresos estimados por Inside Airbnb son precio x noches ocupadas,
    # así que solo se usan cuando el precio es válido.
    a.loc[~a["precio_valido"], "ingresos_est"] = np.nan

    a.to_csv(PROC / "anuncios.csv", index=False)

    # Reseñas: solo el anuncio y la fecha (el texto no se usa)
    r = pd.read_csv(RAW / "reviews.csv.gz", usecols=["listing_id", "date"])
    r.to_csv(PROC / "resenas.csv.gz", index=False)

    print(f"Anuncios: {len(a)}  |  con precio válido: {a['precio_valido'].sum()}")
    print(f"Reseñas: {len(r)}  ({r['date'].min()} a {r['date'].max()})")


if __name__ == "__main__":
    main()
