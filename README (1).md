# Datos

Todos los datos proceden de [Inside Airbnb](https://insideairbnb.com/get-the-data/)
(licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). No se incluyen en el
repositorio por su tamaño.

Descarga estos archivos de la sección **Madrid, Comunidad de Madrid, Spain** y guárdalos en
`data/raw/` con estos nombres:

| Archivo en Inside Airbnb | Guardar como | Contenido |
|---|---|---|
| `listings.csv.gz` | `data/raw/listings.csv.gz` | Anuncios, archivo detallado (~75 columnas) |
| `reviews.csv.gz` | `data/raw/reviews.csv.gz` | Una fila por reseña (solo se usan el anuncio y la fecha) |
| `neighbourhoods.geojson` | `data/raw/neighbourhoods.geojson` | Límites de los 128 barrios |

El análisis de este repositorio usa la recogida del 19–22 de septiembre de 2026. Con otra
fecha, las cifras cambiarán.
