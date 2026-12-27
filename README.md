# Radiografía del Airbnb en Madrid

**¿Quién controla los pisos turísticos de Madrid, dónde están y qué determina su precio?**
Un análisis de los 23.109 anuncios de Airbnb publicados en la ciudad en septiembre de 2026,
con datos abiertos de [Inside Airbnb](https://insideairbnb.com/madrid/).

## Introducción

El alquiler turístico es uno de los temas más debatidos en Madrid por su relación con el precio
de la vivienda y con la vida en los barrios del centro. En ese debate se repiten varias ideas:
que dormir en el centro es mucho más caro, que Airbnb ya no consiste en compartir tu casa o que
buena parte de los pisos está en manos de unos pocos anfitriones con muchos anuncios.

Este proyecto comprueba esas ideas con datos. Analiza todos los anuncios de Airbnb publicados en
el municipio de Madrid entre el 19 y el 22 de septiembre de 2026, junto con los 1,5 millones de
reseñas que han recibido, para responder a cuatro preguntas: cómo ha crecido la actividad, quién
controla la oferta, dónde se concentra y qué determina el precio de una noche.

<p align="center">
  <img src="figures/00_mapa_anuncios.png" width="80%" /><br>
  <em>Ubicación de los anuncios de Airbnb en el municipio de Madrid. En rojo, pisos enteros; en
  verde, habitaciones privadas. Fuente: <a href="https://insideairbnb.com/madrid/">Inside Airbnb</a>.</em>
</p>

## Hallazgos principales

1. **El 7 % de los anfitriones gestiona la mitad de los anuncios.** De 8.704 anfitriones,
   609 tienen más de cinco anuncios y suman el 50 % de la oferta. Solo 88 anfitriones (el 1 %)
   reúnen el 27 % de los anuncios, y el mayor de ellos tiene 469.
2. **El dinero está todavía más concentrado que los anuncios.** El 10 % de los anfitriones
   se lleva el 62 % de los ingresos estimados (índice de Gini de 0,72, frente a 0,56 en anuncios).
3. **El 41 % de los anuncios está en el distrito Centro, que ocupa menos del 1 % de la
   superficie de Madrid.** En el barrio de Sol hay unos 2.870 anuncios por km², y la mitad de
   toda la oferta está en 11 de los 128 barrios.
4. **A igualdad de piso, los grandes gestores cobran un 12 % más.** Comparando pisos con la
   misma capacidad, dormitorios, baños, ubicación y valoración, los anfitriones con más de 20
   anuncios piden un 11,8 % más por noche que los particulares (IC 95 %: 9–14 %).
5. **Menos de la mitad de los anuncios declara un número de registro.** El 42 % muestra un
   número de licencia, el 47 % no declara nada y el 10 % se declara exento. Los grandes
   gestores declaran número más a menudo (55 %) que los particulares (36 %).

## Contenido

| | |
|---|---|
| [1. Crecimiento](#1-crecimiento) | Actividad año a año, a partir de 1,5 millones de reseñas |
| [2. Concentración](#2-quién-controla-la-oferta) | Quién tiene los anuncios y quién se lleva los ingresos |
| [3. Geografía](#3-dónde-están) | Mapa de densidad por barrio |
| [4. Precio](#4-qué-determina-el-precio) | Regresión: cuánto pesa cada característica |
| [5. Ingresos](#5-cuánto-se-gana) | Ingresos y ocupación estimados |
| [6. Licencias](#6-licencias-declaradas) | Qué declaran los anuncios |
| [Metodología](#metodología-y-limitaciones) | Limpieza, decisiones y limitaciones |

---

### 1. Crecimiento

![Reseñas por año](figures/01_evolucion_resenas.png)

Los anuncios actuales acumulan 1,52 millones de reseñas. Entre el 1 de enero y el 20 de
septiembre de 2026 recibieron 321.895, un **42 % más** que en el mismo periodo de 2025.
La caída de 2020 refleja la pandemia; desde 2022 la actividad no ha dejado de crecer.

El peso de los anfitriones profesionales (más de cinco anuncios) también aumenta: reciben el
31 % de las reseñas de 2015 y el 51 % de las de 2026.

> Solo se dispone de las reseñas de los anuncios que siguen publicados, así que los años
> antiguos están infrarrepresentados: el gráfico muestra la actividad de la oferta actual, no
> el tamaño total de Airbnb en cada año.

### 2. Quién controla la oferta

![Cuotas por perfil](figures/03_perfil_cuotas.png)

| Perfil | Anfitriones | Anuncios | % de anuncios | % de ingresos estimados |
|---|---:|---:|---:|---:|
| Particular (1 anuncio) | 6.119 | 6.119 | 26 % | 21 % |
| Pequeño (2–5) | 1.976 | 5.429 | 23 % | 26 % |
| Mediano (6–20) | 487 | 4.620 | 20 % | 24 % |
| Gran gestor (más de 20) | 122 | 6.941 | 30 % | 29 % |

El 70 % de los anfitriones son particulares con un único anuncio, pero solo tienen el 26 % de
la oferta. En el otro extremo, 122 grandes gestores controlan el 30 %. Los diez mayores suman
el 11 % de todos los anuncios de Madrid.

### 3. Dónde están

<p float="left">
  <img src="figures/04_mapa_densidad.png" width="54%" />
  <img src="figures/05_mapa_centro.png" width="42%" />
</p>

Los seis barrios del distrito Centro (5,2 km², el 0,9 % de la superficie municipal) concentran
el 41 % de los anuncios. Sol (2.869 anuncios por km²), Embajadores (2.338) y Universidad
(2.022) son los barrios más densos.

### 4. Qué determina el precio

![Regresión del precio](figures/06_precio_regresion.png)

Regresión lineal del logaritmo del precio de los pisos enteros (n = 12.014, R² = 0,41, errores
robustos HC3). Cada punto es el efecto sobre el precio de una característica, manteniendo
fijas las demás:

- **Ubicación:** a más de 6 km de Sol, un piso cuesta un 31 % menos que uno equivalente a
  menos de 1 km; entre 3 y 6 km, un 25 % menos.
- **Tamaño:** cada baño adicional suma un 17 %; cada dormitorio, un 10 %; cada plaza, un 7 %.
- **Calidad:** cada punto de valoración (sobre 5) suma un 9 %, y ser superanfitrión, un 5 %.
- **Quién lo gestiona:** los grandes gestores cobran un 11,8 % más que los particulares por
  un piso equivalente. Sin controlar las características, la diferencia es menor (182 € frente
  a 173 € de mediana, un 5 %): sus pisos están algo más lejos de Sol, tienen peor valoración
  (4,55 frente a 4,73) y se alquilan más por meses, y eso esconde parte de la prima.
- **Alquiler por meses** (30 noches o más): un 38 % más barato por noche.

### 5. Cuánto se gana

Según las estimaciones de Inside Airbnb, un piso entero activo ingresa una mediana de
**26.240 € al año** (la mitad central, entre 11.087 € y 43.044 €), con unas 162 noches
ocupadas. La ocupación estimada de los grandes gestores es menor (132 noches) que la de los
anfitriones pequeños (182).

> Los ingresos y la ocupación son estimaciones de Inside Airbnb a partir de las reseñas y el
> precio publicado, no datos reales de facturación.

### 6. Licencias declaradas

![Licencias por perfil](figures/07_licencias_perfil.png)

| Lo que declara el anuncio | % de anuncios |
|---|---:|
| Un número de registro (nacional o regional) | 42,3 % |
| Que está exento | 9,5 % |
| Nada | 47,2 % |
| Un número formado solo por ceros | 0,2 % |
| Otro texto | 0,7 % |

Entre los anuncios activos, el 51 % declara un número de registro. No declarar una licencia
en Airbnb no implica que el piso sea ilegal: aquí solo se analiza lo que publica cada anuncio.

---

## Metodología y limitaciones

- **Datos:** archivo detallado de anuncios (`listings.csv.gz`, recogido entre el 19 y el 22 de
  septiembre de 2026), reseñas (`reviews.csv.gz`) y límites de los barrios
  (`neighbourhoods.geojson`), todos de Inside Airbnb.
- **Precio:** 4.324 anuncios no publican precio, casi todos con el calendario cerrado o sin
  actividad reciente. Del resto se descartan solo los 20 precios de menos de 15 €; los precios
  altos se conservan todos, incluidos los 164 de más de 1.000 €. Quedan 18.765 anuncios con
  precio. Como el análisis usa medianas y el logaritmo del precio, los valores extremos apenas
  influyen en los resultados.
- **Anuncio activo:** al menos una reseña en los últimos 12 meses (16.115 anuncios).
- **Perfil del anfitrión:** según su número de anuncios en Madrid
  (`calculated_host_listings_count`).
- **Limitaciones:**
  - Es una foto de un día y solo de Airbnb.
  - El precio es el anunciado, no el que se paga.
  - Un anfitrión con muchos anuncios suele ser una empresa que gestiona pisos de varios
    propietarios: «muchos anuncios» no equivale a «muchos pisos en propiedad».
  - Las ubicaciones están desplazadas unos cientos de metros por Airbnb.
  - La regresión describe asociaciones, no efectos causales.

## Cómo reproducirlo

```bash
pip install -r requirements.txt
# Descarga los archivos de Madrid en data/raw/ (ver data/README.md)
python src/preparar_datos.py     # limpia y crea data/processed/
python src/analisis.py           # genera figures/ y results/cifras.json
```

Todas las cifras de este README están en [`results/cifras.json`](results/cifras.json).

## Estructura

```
├── data/
│   ├── raw/          ← archivos originales de Inside Airbnb (no se suben)
│   └── processed/    ← datos limpios (se generan)
├── src/
│   ├── preparar_datos.py
│   └── analisis.py
├── figures/          ← gráficos
└── results/          ← cifras en JSON
```

## Créditos

Datos de [Inside Airbnb](https://insideairbnb.com), publicados con licencia
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). El código de este repositorio se
publica con licencia MIT.
