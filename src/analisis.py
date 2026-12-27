"""
Radiografía del Airbnb en Madrid: análisis de los datos de Inside Airbnb.

Lee data/processed/ (generado por preparar_datos.py) y produce:
  - figures/*.png        gráficos para el README y el informe
  - results/cifras.json  todas las cifras citadas

Uso:  python src/analisis.py
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import geopandas as gpd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

RAIZ = Path(__file__).resolve().parents[1]
PROC, RAW = RAIZ / "data" / "processed", RAIZ / "data" / "raw"
FIG, RES = RAIZ / "figures", RAIZ / "results"
FIG.mkdir(exist_ok=True); RES.mkdir(exist_ok=True)

# ---------- estilo ----------
AZUL, NARANJA, VERDE_AGUA, GRIS = "#257de0", "#f47230", "#00b894", "#a0a0a0"
TXT, TXT2, REJ = "#191919", "#555555", "#e6e6e6"
ORDEN_PERFIL = ["Particular (1)", "Pequeño (2-5)", "Mediano (6-20)", "Gran gestor (>20)"]
COL_PERFIL = ["#9cc3f0", "#5b9de6", "#257de0", "#0f4c99"]     # un solo tono, de claro a oscuro
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": TXT2,
    "axes.labelcolor": TXT, "xtick.color": TXT2, "ytick.color": TXT2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": REJ, "grid.linewidth": 0.6,
    "axes.axisbelow": True, "savefig.bbox": "tight", "savefig.dpi": 200,
    "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
})


def guardar(fig, nombre):
    fig.savefig(FIG / f"{nombre}.png")
    plt.close(fig)


def gini(x):
    x = np.sort(np.asarray(x, float))
    n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum()))


def cuota_top(x, frac):
    x = np.sort(np.asarray(x, float))[::-1]
    k = int(np.ceil(frac * len(x)))
    return float(x[:k].sum() / x.sum())


def ic_prop(x, n):
    p = x / n; se = np.sqrt(p * (1 - p) / n)
    return dict(p=p, lo=p - 1.96 * se, hi=p + 1.96 * se, x=int(x), n=int(n))


CIF = {}                                   # todas las cifras
a = pd.read_csv(PROC / "anuncios.csv", parse_dates=["primera_resena"])
a["perfil"] = pd.Categorical(a["perfil"], ORDEN_PERFIL, ordered=True)
CIF["n_anuncios"] = len(a)
CIF["n_anfitriones"] = int(a.host_id.nunique())
CIF["n_activos"] = int(a.activo.sum())
CIF["pct_piso_entero"] = float((a.tipo == "Piso entero").mean())
CIF["pct_piso_entero_activos"] = float((a.loc[a.activo, "tipo"] == "Piso entero").mean())

# =====================================================================
# 1. Evolución: reseñas por año (rastro de actividad)
# =====================================================================
r = pd.read_csv(PROC / "resenas.csv.gz", parse_dates=["date"])
r["anio"] = r.date.dt.year
por_anio = r.groupby("anio").size()
CIF["resenas_total"] = len(r)
CIF["resenas_por_anio"] = {int(k): int(v) for k, v in por_anio.items()}
# 2026 está incompleto: comparamos enero-septiembre (hasta el día 20) con 2025
corte = lambda y: r[(r.date >= f"{y}-01-01") & (r.date <= f"{y}-09-20")].shape[0]
CIF["resenas_ene_sep"] = {2025: corte(2025), 2026: corte(2026)}
CIF["crec_ene_sep_26_vs_25"] = corte(2026) / corte(2025) - 1
CIF["crec_2019_2025"] = por_anio[2025] / por_anio[2019] - 1

# Peso de los anfitriones profesionales (>5 anuncios hoy) en las reseñas de cada año
r = r.merge(a[["id", "profesional"]], left_on="listing_id", right_on="id", how="left")
peso_pro = r[r.anio >= 2015].groupby("anio").profesional.mean()
CIF["pct_resenas_pro"] = {int(k): float(v) for k, v in peso_pro.items()}

fig, ax = plt.subplots(figsize=(7.2, 3.2))
anios = por_anio.loc[2012:].index
vals = por_anio.loc[2012:].values / 1000
cols = [AZUL] * (len(anios) - 1) + ["#9cc3f0"]
ax.bar(anios, vals, color=cols, width=0.75, edgecolor="white")
for x, v in zip(anios, vals):
    if x >= 2019:
        if x != 2020:
            ax.text(x, v + 6, f"{v:.0f}", ha="center", fontsize=7.5, color=TXT)
ax.annotate("Pandemia", (2020, por_anio[2020] / 1000 + 14), xytext=(2020, 108),
            ha="center", fontsize=8, color=TXT2,
            arrowprops=dict(arrowstyle="-", color=TXT2, lw=0.7))
ax.text(2026, por_anio[2026] / 1000 + 30, "hasta\n20 sep", ha="center", fontsize=7, color=TXT2)
ax.set_ylabel("Miles de reseñas")
ax.set_title("Reseñas recibidas cada año por los anuncios actuales")
ax.set_xticks(anios); ax.set_xticklabels([str(x) for x in anios], fontsize=7.5)
ax.grid(axis="x", visible=False)
guardar(fig, "01_evolucion_resenas")

# =====================================================================
# 2. Concentración: quién controla la oferta
# =====================================================================
hosts = a.groupby("host_id").agg(anuncios=("id", "size"),
                                 ingresos=("ingresos_est", "sum"),
                                 perfil=("perfil", "first"),
                                 ubicacion=("ubicacion_anfitrion", "first"))
CIF["gini_anuncios"] = gini(hosts.anuncios)
CIF["top1_anuncios"] = cuota_top(hosts.anuncios, 0.01)
CIF["top10_anuncios"] = cuota_top(hosts.anuncios, 0.10)
CIF["n_top1"] = int(np.ceil(0.01 * len(hosts)))
CIF["pct_anfitriones_mas5"] = float((hosts.anuncios > 5).mean())
CIF["pct_anuncios_mas5"] = float((a.anuncios_anfitrion > 5).mean())
CIF["n_anfitriones_mas20"] = int((hosts.anuncios > 20).sum())
CIF["pct_anuncios_mas20"] = float((a.anuncios_anfitrion > 20).mean())
CIF["max_anuncios"] = int(hosts.anuncios.max())
CIF["pct_anuncios_particulares"] = float((a.anuncios_anfitrion == 1).mean())
CIF["pct_anfitriones_particulares"] = float((hosts.anuncios == 1).mean())
# Ingresos estimados (solo anuncios con precio válido)
hi = hosts[hosts.ingresos > 0]
CIF["gini_ingresos"] = gini(hi.ingresos)
CIF["top10_ingresos"] = cuota_top(hi.ingresos, 0.10)
CIF["top1_ingresos"] = cuota_top(hi.ingresos, 0.01)
# Perfil: cuota de anuncios y de ingresos
tab = a.groupby("perfil", observed=False).agg(anuncios=("id", "size"), ingresos=("ingresos_est", "sum"))
tab["pct_anuncios"] = tab.anuncios / tab.anuncios.sum()
tab["pct_ingresos"] = tab.ingresos / tab.ingresos.sum()
CIF["perfil"] = {k: dict(anuncios=int(v.anuncios), pct_anuncios=float(v.pct_anuncios),
                       pct_ingresos=float(v.pct_ingresos)) for k, v in tab.iterrows()}
CIF["anfitriones_por_perfil"] = {k: int(v) for k, v in hosts.perfil.value_counts().items()}
# Dónde dicen vivir los anfitriones (ponderado por anuncios)
ub = a.ubicacion_anfitrion.fillna("No indicado")
CIF["ubicacion_top"] = {k: float(v) for k, v in ub.value_counts(normalize=True).head(6).items()}
CIF["pct_anuncios_anfitrion_barcelona"] = float(ub.str.contains("Barcelona").mean())

# Los 10 mayores gestores (anonimizados)
top = (a.groupby("host_id")
         .agg(anuncios=("id", "size"),
              pct_piso_entero=("tipo", lambda s: (s == "Piso entero").mean()),
              pct_centro=("distrito", lambda s: (s == "Centro").mean()),
              precio_mediano=("precio", "median"))
         .sort_values("anuncios", ascending=False).head(10))
top.index = [f"Gestor {chr(65 + i)}" for i in range(len(top))]
CIF["top10_gestores"] = top.round(3).to_dict("index")
CIF["pct_anuncios_top10_gestores"] = float(top.anuncios.sum() / len(a))

# Figura: curva de Lorenz de anuncios e ingresos
def lorenz(x):
    x = np.sort(np.asarray(x, float))[::-1]
    return np.r_[0, np.arange(1, len(x) + 1) / len(x) * 100], np.r_[0, np.cumsum(x) / x.sum() * 100]

fig, ax = plt.subplots(figsize=(5.0, 3.8))
for x, col, et in [(hosts.anuncios, AZUL, "Anuncios"), (hi.ingresos, NARANJA, "Ingresos estimados")]:
    px, py = lorenz(x)
    ax.plot(px, py, color=col, lw=2, label=et)
ax.plot([0, 100], [0, 100], color=GRIS, lw=1, ls="--")
ax.text(62, 54, "reparto igualitario", rotation=37, fontsize=7.5, color=TXT2)
pm = CIF["pct_anfitriones_mas5"] * 100; sm = CIF["pct_anuncios_mas5"] * 100
ax.scatter([pm], [sm], color=AZUL, s=30, zorder=3, edgecolor="white")
ax.annotate(f"El {pm:.0f} % de los anfitriones\ntiene el {sm:.0f} % de los anuncios",
            (pm, sm), xytext=(30, 18), fontsize=8, color=TXT,
            arrowprops=dict(arrowstyle="-", color=TXT2, lw=0.7))
ax.set_xlabel("% de anfitriones (de mayor a menor)"); ax.set_ylabel("% acumulado")
ax.set_xlim(0, 100); ax.set_ylim(0, 101)
ax.legend(frameon=False, loc="lower right")
ax.set_title("Pocos anfitriones concentran la oferta")
guardar(fig, "02_concentracion")

# Figura: cuota de anuncios e ingresos por perfil
fig, ax = plt.subplots(figsize=(6.8, 2.2))
for i, (col_, et) in enumerate([("pct_anuncios", "Anfitriones"), ("pct_anuncios", "Anuncios"),
                                ("pct_ingresos", "Ingresos estimados")]):
    if et == "Anfitriones":
        v = hosts.perfil.value_counts(normalize=True).reindex(ORDEN_PERFIL).values * 100
    else:
        v = tab[col_].reindex(ORDEN_PERFIL).values * 100
    izq = 0
    for w, c, p in zip(v, COL_PERFIL, ORDEN_PERFIL):
        ax.barh(i, w, left=izq, color=c, edgecolor="white", linewidth=2, height=0.62,
                label=p if i == 0 else None)
        if w >= 7:
            ax.text(izq + w / 2, i, f"{w:.0f} %", ha="center", va="center", fontsize=8,
                    color="white" if c != COL_PERFIL[0] else TXT)
        izq += w
ax.set_yticks([0, 1, 2]); ax.set_yticklabels(["Anfitriones", "Anuncios", "Ingresos estimados"])
ax.invert_yaxis(); ax.set_xlim(0, 100); ax.set_xlabel("%"); ax.grid(axis="y", visible=False)
ax.legend(ncol=4, frameon=False, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.45, 1.0))
guardar(fig, "03_perfil_cuotas")

# =====================================================================
# 3. Geografía: densidad por barrio
# =====================================================================
geo = gpd.read_file(RAW / "neighbourhoods.geojson").to_crs(25830)     # UTM 30N, metros
geo["km2"] = geo.area / 1e6
cnt = a.groupby("barrio").agg(anuncios=("id", "size"),
                              pct_pro=("profesional", "mean"),
                              pct_entero=("tipo", lambda s: (s == "Piso entero").mean()))
geo = geo.merge(cnt, left_on="neighbourhood", right_index=True, how="left")
geo["anuncios"] = geo.anuncios.fillna(0)
geo["densidad"] = geo.anuncios / geo.km2
g_ord = geo.sort_values("densidad", ascending=False)
CIF["barrios_mas_densos"] = {r_.neighbourhood: dict(anuncios=int(r_.anuncios), km2=round(r_.km2, 2),
                                                  por_km2=round(r_.densidad))
                           for r_ in g_ord.head(5).itertuples()}
CIF["n_barrios"] = int(len(geo))
CIF["n_barrios_sin_anuncios"] = int((geo.anuncios == 0).sum())
vc = a.barrio.value_counts()
CIF["pct_top4_barrios"] = float(vc.iloc[:4].sum() / len(a))
CIF["barrios_mitad"] = int((vc.cumsum() / len(a) < 0.5).sum() + 1)
CIF["pct_distrito_centro"] = float((a.distrito == "Centro").mean())
CIF["km2_centro"] = float(geo.loc[geo.neighbourhood_group == "Centro", "km2"].sum())
CIF["pct_superficie_centro"] = float(CIF["km2_centro"] / geo.km2.sum())

azules = LinearSegmentedColormap.from_list("azules", ["#eef4fc", "#9cc3f0", "#257de0", "#0f4c99", "#082a57"])
fig, ax = plt.subplots(figsize=(6.2, 6.4))
dens = geo.densidad.clip(lower=0.1)
geo.assign(logd=np.log10(dens)).plot(column="logd", cmap=azules, ax=ax, edgecolor="white",
                                     linewidth=0.3, legend=False)
ax.set_axis_off()
sm_ = plt.cm.ScalarMappable(cmap=azules, norm=plt.Normalize(np.log10(dens).min(), np.log10(dens).max()))
cb = fig.colorbar(sm_, ax=ax, shrink=0.5, pad=0.01)
tk = [1, 10, 100, 1000]
cb.set_ticks(np.log10(tk)); cb.set_ticklabels([str(t) for t in tk])
cb.set_label("Anuncios por km² (escala logarítmica)", fontsize=8)
# zoom del centro
cen = geo[geo.neighbourhood_group.isin(["Centro"])]
ax.set_title("Densidad de anuncios por barrio")
guardar(fig, "04_mapa_densidad")

fig, ax = plt.subplots(figsize=(4.6, 4.2))
bb = geo[geo.neighbourhood_group.isin(["Centro", "Chamberí", "Salamanca", "Retiro", "Arganzuela", "Moncloa - Aravaca", "Tetuán", "Chamartín"])].total_bounds
geo.assign(logd=np.log10(dens)).plot(column="logd", cmap=azules, ax=ax, edgecolor="white", linewidth=0.6)
desplaza = {"Cortes": (330, -40), "Sol": (-60, 40), "Palacio": (-120, 0)}   # metros, para que no se pisen
for r_ in geo[geo.neighbourhood_group == "Centro"].itertuples():
    pt = r_.geometry.representative_point()
    dx, dy = desplaza.get(r_.neighbourhood, (0, 0))
    ax.text(pt.x + dx, pt.y + dy, f"{r_.neighbourhood}\n{r_.densidad:,.0f}".replace(",", "."), ha="center",
            va="center", fontsize=6.5, color="white", fontweight="bold")
ax.set_xlim(436800, 443600); ax.set_ylim(4471800, 4477600)
ax.set_axis_off(); ax.set_title("El distrito Centro, de cerca (anuncios por km²)", fontsize=9.5)
guardar(fig, "05_mapa_centro")

# =====================================================================
# 4. Precio: qué explica el precio de una noche (regresión)
# =====================================================================
pe = a[a.precio_valido & (a.tipo == "Piso entero")].copy()
pe = pe.dropna(subset=["capacidad", "dormitorios", "banos", "puntuacion"])
pe["log_precio"] = np.log(pe.precio)
pe["por_meses"] = pe.noches_min >= 30
pe["tramo_sol"] = pd.cut(pe.dist_sol_km, [0, 1, 3, 6, np.inf],
                         labels=["a_menos1", "b_1a3", "c_3a6", "d_mas6"], right=False)
modelo = smf.ols("log_precio ~ capacidad + dormitorios + banos + C(tramo_sol) + puntuacion"
                 " + superanfitrion + C(perfil) + por_meses", data=pe).fit(cov_type="HC3")
CIF["reg_n"] = int(modelo.nobs); CIF["reg_r2"] = float(modelo.rsquared)
efectos = {}
nombres = {"capacidad": "+1 huésped de capacidad", "dormitorios": "+1 dormitorio",
           "banos": "+1 baño", "C(tramo_sol)[T.b_1a3]": "A 1-3 km de Sol (vs <1 km)",
           "C(tramo_sol)[T.c_3a6]": "A 3-6 km de Sol (vs <1 km)",
           "C(tramo_sol)[T.d_mas6]": "A más de 6 km de Sol (vs <1 km)",
           "puntuacion": "+1 punto de valoración (de 5)",
           "superanfitrion[T.True]": "Superanfitrión",
           "C(perfil)[T.Pequeño (2-5)]": "Anfitrión pequeño (vs particular)",
           "C(perfil)[T.Mediano (6-20)]": "Anfitrión mediano (vs particular)",
           "C(perfil)[T.Gran gestor (>20)]": "Gran gestor (vs particular)",
           "por_meses[T.True]": "Alquiler por meses (≥30 noches)"}
ci = modelo.conf_int()
for k, et in nombres.items():
    efectos[et] = dict(pct=float((np.exp(modelo.params[k]) - 1) * 100),
                       lo=float((np.exp(ci.loc[k, 0]) - 1) * 100),
                       hi=float((np.exp(ci.loc[k, 1]) - 1) * 100))
CIF["reg_efectos"] = efectos

fig, ax = plt.subplots(figsize=(6.4, 4.0))
ef = pd.DataFrame(efectos).T.iloc[::-1]
y = np.arange(len(ef))
cols = [NARANJA if v < 0 else AZUL for v in ef.pct]
ax.hlines(y, ef.lo, ef.hi, color=cols, lw=2)
ax.scatter(ef.pct, y, color=cols, s=26, zorder=3, edgecolor="white")
ax.axvline(0, color=TXT2, lw=0.8)
ax.set_yticks(y); ax.set_yticklabels(ef.index, fontsize=8)
ax.set_xlabel("Efecto sobre el precio por noche (%), manteniendo lo demás igual")
ax.grid(axis="y", visible=False)
ax.set_title("Qué encarece un piso entero")
guardar(fig, "06_precio_regresion")

# =====================================================================
# 5. Ingresos estimados (Inside Airbnb: ingresos = precio x noches ocupadas)
# =====================================================================
act = a[a.activo & a.precio_valido & (a.tipo == "Piso entero")]
CIF["ingresos_mediana_piso_activo"] = float(act.ingresos_est.median())
CIF["ingresos_q1_q3_piso_activo"] = [float(act.ingresos_est.quantile(.25)), float(act.ingresos_est.quantile(.75))]
CIF["ocupacion_mediana_piso_activo"] = float(act.ocupacion_est.median())
CIF["ingresos_total_estimado"] = float(a.ingresos_est.sum())
CIF["ingresos_por_perfil_mediana"] = {k: float(v) for k, v in
                                      act.groupby("perfil", observed=False).ingresos_est.median().items()}
CIF["ocupacion_por_perfil_mediana"] = {k: float(v) for k, v in
                                       act.groupby("perfil", observed=False).ocupacion_est.median().items()}

# Descomposición: como I = P x O, ln I = ln P + ln O, y por tanto
#   Var(ln I) = Var(ln P) + Var(ln O) + 2 Cov(ln P, ln O)
# lo que permite repartir las diferencias de ingresos entre precio y ocupación.
dc = act[(act.ocupacion_est > 0) & (act.ingresos_est > 0)]
CIF["comprobacion_I_igual_PxO"] = float((dc.ingresos_est / (dc.precio * dc.ocupacion_est)).median())
lI, lP, lO = np.log(dc.ingresos_est), np.log(dc.precio), np.log(dc.ocupacion_est)
vI, vP, vO, cv2 = lI.var(), lP.var(), lO.var(), 2 * np.cov(lP, lO)[0, 1]
CIF["descomp_varianza"] = dict(n=len(dc), var_lnI=float(vI), pct_precio=float(vP / vI),
                               pct_ocupacion=float(vO / vI), pct_covarianza=float(cv2 / vI),
                               corr_lnP_lnO=float(np.corrcoef(lP, lO)[0, 1]))
CIF["pct_ocupacion_en_tope"] = float((dc.ocupacion_est >= dc.ocupacion_est.max()).mean())
CIF["ocupacion_tope"] = int(dc.ocupacion_est.max())

# Comparaciones entre grupos: el cociente de medias geométricas de los ingresos
# es exactamente el producto de los cocientes de precio y de ocupación.
gm = lambda v: float(np.exp(np.log(v).mean()))
ALMENDRA = ["Centro", "Arganzuela", "Retiro", "Salamanca", "Chamartín", "Tetuán", "Chamberí"]
comp = {}
for nombre, m1, m2 in [("Centro frente a fuera de la M-30", dc.distrito == "Centro",
                        ~dc.distrito.isin(ALMENDRA)),
                       ("Gran gestor frente a particular", dc.perfil == "Gran gestor (>20)",
                        dc.perfil == "Particular (1)")]:
    A, B_ = dc[m1], dc[m2]
    rI, rP, rO = (gm(A.ingresos_est) / gm(B_.ingresos_est), gm(A.precio) / gm(B_.precio),
                  gm(A.ocupacion_est) / gm(B_.ocupacion_est))
    comp[nombre] = dict(n1=len(A), n2=len(B_), ingresos=rI, precio=rP, ocupacion=rO,
                        peso_precio=float(np.log(rP) / np.log(rI)))
CIF["comparaciones_ingresos"] = comp

# Ingresos por distancia a Sol
dc = dc.assign(tramo=pd.cut(dc.dist_sol_km, [0, 1, 3, 6, np.inf],
                            labels=["< 1 km", "1–3 km", "3–6 km", "> 6 km"], right=False))
tr = dc.groupby("tramo", observed=True).agg(n=("id", "size"), ingresos=("ingresos_est", "median"),
                                            precio=("precio", "median"), ocupacion=("ocupacion_est", "median"))
CIF["ingresos_por_tramo"] = {k: {c: float(v[c]) for c in tr.columns} for k, v in tr.iterrows()}

fig, ax = plt.subplots(1, 2, figsize=(7.6, 2.9), gridspec_kw=dict(width_ratios=[1, 1.15]))
xx = np.arange(len(tr))
ax[0].bar(xx, tr.ingresos / 1000, color=AZUL, width=0.6, edgecolor="white")
for i, v in enumerate(tr.ingresos / 1000):
    ax[0].text(i, v + 0.6, f"{v:.1f}".replace(".", ",") + " k€", ha="center", fontsize=8, color=TXT)
ax[0].set_xticks(xx); ax[0].set_xticklabels(tr.index, fontsize=8)
ax[0].set_ylabel("Ingresos anuales (miles de €)"); ax[0].grid(axis="x", visible=False)
ax[0].set_xlabel("Distancia a la Puerta del Sol")
ax[0].set_title("Ingreso mediano de un piso entero", fontsize=10)
# reparto de la varianza de ln(ingresos)
dv = CIF["descomp_varianza"]
partes = [("Ocupación", dv["pct_ocupacion"], NARANJA), ("Precio", dv["pct_precio"], AZUL),
          ("Covarianza", dv["pct_covarianza"], GRIS)]
for i, (et, v, c) in enumerate(partes):
    ax[1].barh(i, v * 100, color=c, height=0.55)
    ax[1].text(max(v * 100, 0) + 2, i, f"{v * 100:.0f} %".replace("-", "−"), va="center",
               ha="left", fontsize=8.5, color=TXT)
ax[1].axvline(0, color=TXT2, lw=0.8)
ax[1].set_yticks(range(3)); ax[1].set_yticklabels([p_[0] for p_ in partes])
ax[1].invert_yaxis(); ax[1].set_xlim(-10, 100); ax[1].grid(axis="y", visible=False)
ax[1].set_xlabel("% de la varianza de ln(ingresos)")
ax[1].set_title("Qué explica las diferencias de ingresos", fontsize=10)
fig.subplots_adjust(wspace=0.45)
guardar(fig, "07_ingresos")

# =====================================================================
# 6. Ley de potencias: ¿sigue el reparto de anuncios una distribución de Pareto?
# =====================================================================
# Modelo: P(X >= x) = (x / x_min)^(1 - alfa) para x >= x_min.
# Estimador de máxima verosimilitud (aproximación discreta de Clauset et al., 2009):
#   alfa = 1 + n / sum(ln(x_i / (x_min - 0,5)))     ;   error típico = (alfa - 1) / sqrt(n)
# x_min se elige minimizando la distancia de Kolmogorov-Smirnov entre datos y modelo.
xh = hosts.anuncios.values.astype(float)

def ajuste_potencia(xmin):
    t = xh[xh >= xmin]; n = len(t)
    al = 1 + n / np.sum(np.log(t / (xmin - 0.5)))
    v = np.unique(t)
    emp = np.array([(t >= u).mean() for u in v])
    mod = ((v - 0.5) / (xmin - 0.5)) ** (1 - al)
    return dict(xmin=int(xmin), alfa=float(al), se=float((al - 1) / np.sqrt(n)), n=int(n),
                ks=float(np.max(np.abs(emp - mod))))

ajustes = [ajuste_potencia(m) for m in range(2, 21)]
mejor = min(ajustes, key=lambda d: d["ks"])
mejor["lo"], mejor["hi"] = mejor["alfa"] - 1.96 * mejor["se"], mejor["alfa"] + 1.96 * mejor["se"]
CIF["potencia"] = mejor
CIF["potencia_xmin2"] = ajustes[0]
# Comprobación: anfitriones con al menos k anuncios, previstos frente a observados
pred = {}
for k in [20, 50, 100, 200, 400]:
    pred[k] = dict(previstos=float(mejor["n"] * ((k - 0.5) / (mejor["xmin"] - 0.5)) ** (1 - mejor["alfa"])),
                   observados=int((xh >= k).sum()))
CIF["potencia_prediccion"] = pred
CIF["potencia_factor_al_duplicar"] = float(2 ** (mejor["alfa"] - 1))

fig, ax = plt.subplots(figsize=(5.2, 3.8))
v = np.unique(xh)
ccdf = np.array([(xh >= u).mean() for u in v])
ax.scatter(v, ccdf * 100, s=14, color=AZUL, zorder=3, edgecolor="white", linewidth=0.4,
           label="Datos (8.704 anfitriones)")
xs = np.logspace(np.log10(mejor["xmin"]), np.log10(xh.max()), 50)
frac_cola = mejor["n"] / len(xh)
ax.plot(xs, frac_cola * ((xs - 0.5) / (mejor["xmin"] - 0.5)) ** (1 - mejor["alfa"]) * 100,
        color=NARANJA, lw=2, label=f"Ley de potencias, α = {mejor['alfa']:.2f}".replace(".", ","))
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("Número de anuncios (x)")
ax.set_ylabel("% de anfitriones con x anuncios o más")
ax.set_yticks([0.01, 0.1, 1, 10, 100]); ax.set_yticklabels(["0,01", "0,1", "1", "10", "100"])
ax.set_xticks([1, 2, 5, 10, 20, 50, 100, 200, 500]); ax.set_xticklabels([1, 2, 5, 10, 20, 50, 100, 200, 500])
ax.legend(frameon=False, fontsize=8, loc="lower left")
ax.set_title("El reparto sigue una ley de potencias")
guardar(fig, "08_ley_potencias")

# =====================================================================
def limpio(o):
    if isinstance(o, dict): return {str(k): limpio(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [limpio(v) for v in o]
    if isinstance(o, np.integer): return int(o)
    if isinstance(o, (np.floating, float)): return round(float(o), 6)
    if isinstance(o, np.bool_): return bool(o)
    return o

(RES / "cifras.json").write_text(json.dumps(limpio(CIF), ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(limpio(CIF), ensure_ascii=False, indent=1))
