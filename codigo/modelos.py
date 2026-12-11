"""Logit y probit ponderados, errores agrupados, AME con método delta y MV a mano.

Todo sigue FICHA_ESPECIFICACION.md, sección 3.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.special import expit
from scipy.stats import norm

REGS_BASE = ["edad", "edad2", "escolaridad", "casado", "union_libre", "sep_div_viudo",
             "rural", "nino1", "nino2mas", "esc611"]
ETIQUETAS = {
    "const": "Constante", "edad": "Edad (años)", "edad2": "Edad² / 100",
    "escolaridad": "Escolaridad (años)", "casado": "Casado(a)", "union_libre": "Unión libre",
    "sep_div_viudo": "Separado(a), divorciado(a) o viudo(a)", "rural": "Localidad de menos de 2,500 habitantes",
    "nino1": "1 niño menor de 6 en el hogar", "nino2mas": "2 o más niños menores de 6",
    "esc611": "Al menos 1 niño de 6 a 11 años", "ninos_n": "Niños menores de 6 (cuenta, tope 3)",
    "hijos_nv": "Hijos nacidos vivos (tope 6)",
}


# ---------------------------------------------------------------- enlaces
@dataclass(frozen=True)
class Enlace:
    nombre: str
    F: callable          # función de distribución
    f: callable          # densidad
    sm_link: callable    # clase de enlace de statsmodels


LOGIT = Enlace("logit", expit, lambda z: expit(z) * (1 - expit(z)), sm.families.links.Logit)
PROBIT = Enlace("probit", norm.cdf, norm.pdf, sm.families.links.Probit)


# ---------------------------------------------------------------- diseño
def matriz_diseno(a: pd.DataFrame, regs: list) -> pd.DataFrame:
    """Constante + regresores + indicadoras de entidad (referencia: la entidad de menor clave)."""
    ent = pd.get_dummies(a["cve_ent"].astype(int), prefix="ent", drop_first=True, dtype=float)
    const = pd.Series(1.0, index=a.index, name="const")
    return pd.concat([const, a[regs].astype(float), ent], axis=1)


@dataclass
class Ajuste:
    enlace: Enlace
    regs: list
    cols: list            # columnas de X (const, regs, ent_*)
    sexos: list           # ["h", "m"] o ["m"]
    X: dict               # sexo -> ndarray
    y: dict
    w: dict               # ponderadores normalizados a media 1 (por muestra)
    upm: dict
    beta: dict            # sexo -> ndarray
    cov: np.ndarray       # covarianza conjunta agrupada por upm, bloques en el orden de `sexos`
    res: object           # resultado de statsmodels
    ll: dict
    ll_nulo: dict
    n: dict

    def p(self):
        return len(self.cols)


def ajustar(a: pd.DataFrame, regs: list, enlace: Enlace, ponderar: bool = True,
            solo_mujeres: bool = False) -> Ajuste:
    """Modelo con todos los regresores interactuados con sexo, estimado en un solo GLM.

    Equivale a estimar un modelo por sexo, y entrega la covarianza conjunta agrupada por `upm`.
    `a` debe venir de `enoe.muestra_modelo` (sin faltantes en y ni regresores).
    """
    if solo_mujeres:
        a = a[a["mujer"] == 1]
    X = matriz_diseno(a, regs)
    cols = list(X.columns)
    sexos = ["m"] if solo_mujeres else ["h", "m"]
    masks = {"h": (a["mujer"] == 0).values, "m": (a["mujer"] == 1).values}
    w_raw = a["fac_tri"].values.astype(float) if ponderar else np.ones(len(a))
    w = w_raw / w_raw.mean()                       # normalizar no cambia ni beta ni el sandwich
    y = a["participa"].values.astype(float)
    upm = a["upm"].values
    bloques = []
    for s in sexos:
        Xs = X.values * masks[s][:, None]
        bloques.append(pd.DataFrame(Xs, index=X.index, columns=[f"{s}:{c}" for c in cols]))
    Xj = pd.concat(bloques, axis=1)
    cl = np.unique(upm, return_inverse=True)[1]
    modelo = sm.GLM(y, Xj, family=sm.families.Binomial(link=enlace.sm_link()), freq_weights=w)
    # statsmodels sólo aporta los coeficientes. Su covarianza agrupada con freq_weights
    # "no está plenamente soportada" (SpecificationWarning), así que la covarianza se
    # calcula con `cov_agrupada` y se compara contra la de statsmodels en el cuaderno 03.
    res = modelo.fit(maxiter=200, tol=1e-12)
    assert res.converged, "El GLM no convergió"
    cov = cov_agrupada(res.params.values, Xj.values, y, w, cl, enlace)
    p = len(cols)
    beta = {s: res.params.values[i * p:(i + 1) * p] for i, s in enumerate(sexos)}
    out = dict(X={}, y={}, w={}, upm={}, ll={}, ll_nulo={}, n={})
    for s in sexos:
        m = masks[s]
        out["X"][s], out["y"][s], out["w"][s], out["upm"][s] = X.values[m], y[m], w[m], upm[m]
        out["n"][s] = int(m.sum())
        pr = np.clip(enlace.F(out["X"][s] @ beta[s]), 1e-15, 1 - 1e-15)
        out["ll"][s] = float(np.sum(out["w"][s] * (out["y"][s] * np.log(pr) + (1 - out["y"][s]) * np.log(1 - pr))))
        p0 = np.average(out["y"][s], weights=out["w"][s])
        out["ll_nulo"][s] = float(np.sum(out["w"][s] * (out["y"][s] * np.log(p0) + (1 - out["y"][s]) * np.log(1 - p0))))
    return Ajuste(enlace=enlace, regs=regs, cols=cols, sexos=sexos, beta=beta,
                  cov=cov, res=res, **out)


def tabla_coeficientes(aj: Ajuste, incluir_entidades: bool = False) -> pd.DataFrame:
    """Coeficientes, errores agrupados, z y p por sexo (formato largo)."""
    p = aj.p()
    filas = []
    for i, s in enumerate(aj.sexos):
        se = np.sqrt(np.diag(aj.cov)[i * p:(i + 1) * p])
        for j, c in enumerate(aj.cols):
            if not incluir_entidades and c.startswith("ent_"):
                continue
            b = aj.beta[s][j]
            z = b / se[j]
            filas.append({"modelo": aj.enlace.nombre, "sexo": "mujer" if s == "m" else "hombre",
                          "variable": c, "coef": b, "ee": se[j], "z": z,
                          "p": 2 * (1 - norm.cdf(abs(z)))})
    return pd.DataFrame(filas)


def pseudo_r2(aj: Ajuste) -> dict:
    return {("mujer" if s == "m" else "hombre"): 1 - aj.ll[s] / aj.ll_nulo[s] for s in aj.sexos}


# ---------------------------------------------------------------- AME
def efectos_estandar(regs: list) -> list:
    """Efectos que se reportan, según los regresores del modelo."""
    ef = []
    if "edad" in regs:
        ef.append({"nombre": "edad", "tipo": "deriv", "terms": [("edad", "uno"), ("edad2", "edad")]})
    for v in ("escolaridad", "ninos_n", "hijos_nv"):
        if v in regs:
            ef.append({"nombre": v, "tipo": "deriv", "terms": [(v, "uno")]})
    grupo_ec = [c for c in ("casado", "union_libre", "sep_div_viudo") if c in regs]
    for c in grupo_ec:
        ef.append({"nombre": c, "tipo": "cat", "grupo": grupo_ec, "col": c})
    if "rural" in regs:
        ef.append({"nombre": "rural", "tipo": "cat", "grupo": ["rural"], "col": "rural"})
    grupo_ni = [c for c in ("nino1", "nino2mas") if c in regs]
    for c in grupo_ni:
        ef.append({"nombre": c, "tipo": "cat", "grupo": grupo_ni, "col": c})
    if "esc611" in regs:
        ef.append({"nombre": "esc611", "tipo": "cat", "grupo": ["esc611"], "col": "esc611"})
    return ef


def ame(beta: np.ndarray, X: np.ndarray, w: np.ndarray, cols: list, enlace: Enlace, efectos: list) -> np.ndarray:
    """AME ponderado de cada efecto. Continuas: derivada. Discretas: cambio desde la referencia."""
    idx = {c: i for i, c in enumerate(cols)}
    xb = X @ beta
    out = []
    for e in efectos:
        if e["tipo"] == "deriv":
            d = np.zeros(len(xb))
            for col, kind in e["terms"]:
                dcol = 2 * X[:, idx["edad"]] / 100.0 if kind == "edad" else 1.0
                d = d + beta[idx[col]] * dcol
            out.append(np.average(enlace.f(xb) * d, weights=w))
        else:
            g = [idx[c] for c in e["grupo"]]
            base = xb - X[:, g] @ beta[g]            # todas las indicadoras del grupo en 0 (referencia)
            cf = base + beta[idx[e["col"]]]          # sólo la categoría e["col"] en 1
            out.append(np.average(enlace.F(cf) - enlace.F(base), weights=w))
    return np.array(out)


def jacobiano(beta, X, w, cols, enlace, efectos, h=1e-6) -> np.ndarray:
    """Jacobiano numérico (diferencias centrales) de los AME respecto de beta."""
    J = np.zeros((len(efectos), len(beta)))
    for j in range(len(beta)):
        bp, bm = beta.copy(), beta.copy()
        bp[j] += h
        bm[j] -= h
        J[:, j] = (ame(bp, X, w, cols, enlace, efectos) - ame(bm, X, w, cols, enlace, efectos)) / (2 * h)
    return J


def tabla_ame(aj: Ajuste, efectos: list = None):
    """AME por sexo con errores por método delta y covarianza conjunta.

    Devuelve (tabla de AME, tabla de diferencias mujer − hombre si hay ambos sexos).
    """
    efectos = efectos or efectos_estandar(aj.regs)
    k, p, S = len(efectos), aj.p(), len(aj.sexos)
    puntos, J = [], np.zeros((k * S, p * S))
    for i, s in enumerate(aj.sexos):
        puntos.append(ame(aj.beta[s], aj.X[s], aj.w[s], aj.cols, aj.enlace, efectos))
        J[i * k:(i + 1) * k, i * p:(i + 1) * p] = jacobiano(aj.beta[s], aj.X[s], aj.w[s], aj.cols, aj.enlace, efectos)
    pt = np.concatenate(puntos)
    V = J @ aj.cov @ J.T
    se = np.sqrt(np.diag(V))
    filas = []
    for i, s in enumerate(aj.sexos):
        for j, e in enumerate(efectos):
            q = i * k + j
            filas.append({"modelo": aj.enlace.nombre, "sexo": "mujer" if s == "m" else "hombre",
                          "efecto": e["nombre"], "ame_pp": 100 * pt[q], "ee_pp": 100 * se[q],
                          "lo_pp": 100 * (pt[q] - 1.96 * se[q]), "hi_pp": 100 * (pt[q] + 1.96 * se[q])})
    tab = pd.DataFrame(filas)
    dif = None
    if S == 2:
        filas = []
        for j, e in enumerate(efectos):
            a = np.zeros(k * S)
            a[k + j], a[j] = 1.0, -1.0                 # mujer (bloque 2) menos hombre (bloque 1)
            d = a @ pt
            s_d = np.sqrt(a @ V @ a)
            filas.append({"modelo": aj.enlace.nombre, "efecto": e["nombre"], "dif_pp": 100 * d,
                          "ee_pp": 100 * s_d, "z": d / s_d, "p": 2 * (1 - norm.cdf(abs(d / s_d))),
                          "lo_pp": 100 * (d - 1.96 * s_d), "hi_pp": 100 * (d + 1.96 * s_d)})
        dif = pd.DataFrame(filas)
    return tab, dif


# ---------------------------------------------------------------- MV a mano (verificación)
def mv_manual(X: np.ndarray, y: np.ndarray, w: np.ndarray, enlace: Enlace, tol: float = 1e-12, maxit: int = 200):
    """Máxima verosimilitud ponderada por scoring de Fisher, sólo con numpy.

    Devuelve (beta, número de iteraciones).
    """
    b = np.zeros(X.shape[1])
    for it in range(maxit):
        p = np.clip(enlace.F(X @ b), 1e-12, 1 - 1e-12)
        f = enlace.f(X @ b)
        score = X.T @ (w * (y - p) * f / (p * (1 - p)))
        info = (X * (w * f ** 2 / (p * (1 - p)))[:, None]).T @ X
        paso = np.linalg.solve(info, score)
        b = b + paso
        if np.max(np.abs(paso)) < tol:
            return b, it + 1
    raise RuntimeError("mv_manual no convergió")


def cov_agrupada(b: np.ndarray, X: np.ndarray, y: np.ndarray, w: np.ndarray, grupos: np.ndarray, enlace: Enlace) -> np.ndarray:
    """Covarianza sandwich agrupada: hessiano observado en el pan, scores por grupo en la carne.

    Incluye la corrección G/(G-1) por número de grupos. Con unos 20 mil grupos vale 1.00005.
    """
    z = X @ b
    p = np.clip(enlace.F(z), 1e-12, 1 - 1e-12)
    f = enlace.f(z)
    s = X * (w * (y - p) * f / (p * (1 - p)))[:, None]
    S = pd.DataFrame(s).groupby(grupos).sum().values
    G = S.shape[0]
    carne = S.T @ S * (G / (G - 1))
    if enlace.nombre == "logit":
        # en el logit la información observada y la esperada son iguales
        peso_info = w * p * (1 - p)
    else:
        # probit: información OBSERVADA (como Stata y statsmodels.Probit), no la esperada.
        # Con q = 2y-1 y lam = q·φ(z)/Φ(q·z), el hessiano es -Σ w·lam·(lam + z)·x x'
        q = 2 * y - 1
        lam = q * f / np.clip(norm.cdf(q * z), 1e-300, None)
        peso_info = w * lam * (lam + z)
    info = (X * peso_info[:, None]).T @ X
    inv = np.linalg.inv(info)
    return inv @ carne @ inv
