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
reseñas que han recibido, para responder a cinco preguntas: cómo ha crecido la actividad, quién
controla la oferta, dónde se concentra, qué determina el precio de una noche y cuánto se gana.

<p align="center">
  <img src="figures/00_mapa_anuncios.png" width="80%" /><br>
  <em>Ubicación de los anuncios de Airbnb en el municipio de Madrid. En rojo, pisos enteros; en
  verde, habitaciones privadas. Fuente: <a href="https://insideairbnb.com/madrid/">Inside Airbnb</a>.</em>
</p>

## Hallazgos principales

1. **El 7 % de los anfitriones gestiona la mitad de los anuncios.** De 8.704 anfitriones,
   609 tienen más de cinco anuncios y suman el 50 % de la oferta. Solo 88 anfitriones (el 1 %)
   reúnen el 27 % de los anuncios, y el mayor de ellos tiene 469. El reparto sigue una ley de
   potencias, como la riqueza o los seguidores en redes sociales.
2. **El dinero está todavía más concentrado que los anuncios.** El 10 % de los anfitriones
   se lleva el 62 % de los ingresos estimados (índice de Gini de 0,72, frente a 0,56 en anuncios).
3. **El 41 % de los anuncios está en el distrito Centro, que ocupa menos del 1 % de la
   superficie de Madrid.** En el barrio de Sol hay unos 2.870 anuncios por km², y la mitad de
   toda la oferta está en 11 de los 128 barrios.
4. **A igualdad de piso, los grandes gestores cobran un 12 % más.** Comparando pisos con la
   misma capacidad, dormitorios, baños, ubicación y valoración, los anfitriones con más de 20
   anuncios piden un 11,8 % más por noche que los particulares (IC 95 %: 9–14 %).
5. **Lo que decide cuánto gana un piso es la ocupación, no el precio.** Las noches ocupadas
   explican el 82 % de las diferencias de ingresos entre pisos, y el precio solo el 23 %. Los
   grandes gestores cobran un 9 % más por noche, pero llenan un 13 % menos de noches y acaban
   ingresando un 5 % menos por piso.

## Contenido

| | |
|---|---|
| [1. Crecimiento](#1-crecimiento) | Actividad año a año, a partir de 1,5 millones de reseñas |
| [2. Concentración](#2-quién-controla-la-oferta) | Quién tiene los anuncios y quién se lleva los ingresos |
| [3. Geografía](#3-dónde-están) | Mapa de densidad por barrio |
| [4. Precio](#4-qué-determina-el-precio) | Regresión: cuánto pesa cada característica |
| [5. Ingresos](#5-cuánto-se-gana) | Ingresos estimados y descomposición en precio × ocupación |
| [6. Ley de potencias](#6-sigue-el-reparto-una-ley-de-potencias) | Ajuste de una distribución de Pareto al número de anuncios por anfitrión |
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

![Ingresos](figures/07_ingresos.png)

Según las estimaciones de Inside Airbnb, un piso entero activo ingresa una mediana de
**26.240 € al año** (la mitad central, entre 11.087 € y 43.044 €), con unas 162 noches
ocupadas. Cerca de Sol se gana casi el doble que en la periferia: 32.775 € de mediana a menos
de 1 km, frente a 18.220 € a más de 6 km.

**De dónde salen los ingresos.** Inside Airbnb estima los ingresos anuales como el precio por
noche por las noches ocupadas, $I = P \times O$. Al tomar logaritmos, el producto se convierte en
una suma, $\ln I = \ln P + \ln O$, y la varianza se puede repartir entre los dos factores:

$$\mathrm{Var}(\ln I) = \mathrm{Var}(\ln P) + \mathrm{Var}(\ln O) + 2\ \mathrm{Cov}(\ln P, \ln O)$$

En los 11.261 pisos enteros activos con ocupación estimada, la **ocupación explica el 82 %** de
la varianza de los ingresos, el **precio el 23 %**, y la covarianza resta un 5 %. El precio y
la ocupación casi no están relacionados (correlación de −0,06): lo que separa a un piso que
gana mucho de uno que gana poco no es lo que cobra por noche, sino cuántas noches llena.

**Comparaciones entre grupos.** La misma identidad se cumple para las medias geométricas, así
que el cociente de ingresos entre dos grupos es exactamente el producto de los cocientes de
precio y de ocupación:

| Comparación | Ingresos | = Precio | × Ocupación |
|---|---:|---:|---:|
| Centro frente a distritos fuera de la M-30 | ×1,68 | ×1,48 | ×1,13 |
| Gran gestor frente a particular | ×0,95 | ×1,09 | ×0,87 |

- Un piso del distrito Centro ingresa un 68 % más que uno de fuera de la M-30, y tres cuartas
  partes de esa ventaja (el 76 %, medido en logaritmos) se deben al precio.
- Los grandes gestores cobran un 9 % más por noche, pero llenan un 13 % menos de noches, así
  que acaban ingresando un 5 % menos por piso. Su negocio está en el volumen, no en exprimir
  cada piso.

> Los ingresos y la ocupación son estimaciones de Inside Airbnb a partir de las reseñas y el
> precio publicado, no datos reales de facturación. La ocupación estimada tiene un máximo de
> 255 noches, que alcanza el 30 % de los pisos, así que las diferencias en la parte alta están
> infravaloradas.

### 6. ¿Sigue el reparto una ley de potencias?

![Ley de potencias](figures/08_ley_potencias.png)

Muchos fenómenos muy desiguales, como la riqueza, el tamaño de las ciudades o los seguidores en
redes sociales, siguen una **ley de potencias**: la proporción de casos con un valor de al menos
$x$ cae como una potencia de $x$,

$$P(X \geq x) = \left(\frac{x}{x_{\min}}\right)^{-(\alpha-1)}, \qquad x \geq x_{\min}.$$

En una gráfica con los dos ejes en escala logarítmica, esta relación es una línea recta de
pendiente $-(\alpha-1)$. El exponente se estima por máxima verosimilitud, con la aproximación
discreta de [Clauset, Shalizi y Newman (2009)](https://arxiv.org/abs/0706.1062):

$$\hat\alpha = 1 + n\left[\sum_{i=1}^{n} \ln\frac{x_i}{x_{\min} - \tfrac{1}{2}}\right]^{-1},
\qquad \mathrm{EE}(\hat\alpha) = \frac{\hat\alpha - 1}{\sqrt{n}},$$

y el umbral $x_{\min}$ se elige como el que minimiza la distancia de Kolmogorov-Smirnov entre
los datos y el modelo.

**Resultado.** A partir de $x_{\min} = 5$ anuncios (782 anfitriones), el número de anuncios por
anfitrión sigue una ley de potencias con **α = 2,27** (IC 95 %: 2,18–2,36). La distancia de
Kolmogorov-Smirnov es de solo 0,011: los datos se separan del modelo como mucho 1,1 puntos
porcentuales. El modelo predice bien incluso a los mayores gestores:

| Anfitriones con al menos… | 20 anuncios | 50 | 100 | 200 | 400 |
|---|---:|---:|---:|---:|---:|
| Previstos por el modelo | 122 | 38 | 16 | 6 | 3 |
| Observados | 129 | 34 | 12 | 5 | 3 |

**Qué significa.**
- Cada vez que se duplica el número de anuncios, la proporción de anfitriones que llega a esa
  cifra se divide por $2^{\alpha-1}$, es decir, por unos 2,4.
- Con $2 < \alpha < 3$, la media existe pero la varianza teórica es infinita. Por eso la media
  de anuncios por anfitrión (2,65) describe mal a casi todos: la mediana es 1, y unos pocos
  gestores enormes tiran de la media hacia arriba.
- La concentración del apartado 2 no es una anomalía de unos pocos casos: es la forma natural
  de un mercado que sigue esta ley.

> El ajuste es muy bueno, pero no se ha comparado formalmente con otras distribuciones de cola
> larga (como la lognormal), así que la ley de potencias debe leerse como una buena
> descripción de los datos, no como una ley demostrada.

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
