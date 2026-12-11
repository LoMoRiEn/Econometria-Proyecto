"""Lectura, filtros y construcción de variables de la ENOE 3T 2026 (tabla SDEMT).

Todas las definiciones de variables están aquí y siguen FICHA_ESPECIFICACION.md.
No hay aleatoriedad en el proyecto: no se necesita semilla.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "datos" / "enoe_sdemt_2026t3_columnas.csv.gz"
RESULTADOS = RAIZ / "resultados"

# Llave de hogar. `n_pro_viv` es indispensable: sin ella se funden hogares distintos.
LLAVE_HOGAR = ["cd_a", "cve_ent", "con", "v_sel", "n_pro_viv", "n_hog", "h_mud"]
LLAVE_SIN_NPROVIV = [k for k in LLAVE_HOGAR if k != "n_pro_viv"]

# Códigos usados (SDEMT). Los de c_res y e_con se contrastan con los datos en el cuaderno 01.
PAR_C_JEFE = 101          # jefe(a) del hogar
C_RES_AUSENTE = 2         # ya no reside en el hogar (todas sus variables vienen vacías)
E_CON_UNION, E_CON_CASADO, E_CON_SOLTERO, E_CON_NE = 1, 5, 6, 9
E_CON_SEP_DIV_VIUDO = (2, 3, 4)
ANIOS_ESC_NE = 99
# t_loc_tri: 1 = 100 mil habitantes o más, 2 = 15 mil a 99,999, 3 = 2,500 a 14,999, 4 = menos de 2,500.
# Los pesos ponderados por categoría (48.6, 15.3, 14.8 y 21.3 %) se contrastan en el cuaderno 01.
T_LOC_MENOS_2500 = 4


def cargar() -> pd.DataFrame:
    """Tabla SDEMT con las columnas del proyecto, todas numéricas (vacío = NaN)."""
    return pd.read_csv(DATOS)


def residentes(d: pd.DataFrame) -> pd.DataFrame:
    """Filtros 1 y 2 de la ficha: entrevista completa y persona que reside en el hogar."""
    return d[(d["r_def"] == 0) & (d["c_res"] != C_RES_AUSENTE)].copy()


def agregar_ninos_hogar(r: pd.DataFrame) -> pd.DataFrame:
    """Cuenta niños de 0-5 y de 6-11 años por hogar y asigna el conteo a todos sus miembros.

    `r` debe venir de `residentes()`. El conteo no incluye a quien ya no reside en el hogar.
    """
    r = r.copy()
    r["_n05"] = (r["eda"] < 6).astype(int)
    r["_n611"] = r["eda"].between(6, 11).astype(int)
    g = r.groupby(LLAVE_HOGAR)
    r["n_ninos_0_5"] = g["_n05"].transform("sum")
    r["n_ninos_6_11"] = g["_n611"].transform("sum")
    return r.drop(columns=["_n05", "_n611"])


def comprobar_hogares(r: pd.DataFrame) -> dict:
    """Identidades de la construcción de hogares. Lanza AssertionError si alguna falla.

    `r` debe venir de `agregar_ninos_hogar()`.
    """
    g = r.groupby(LLAVE_HOGAR)
    n_hogares = g.ngroups
    n_jefes = int((r["par_c"] == PAR_C_JEFE).sum())
    jefes_por_hogar = (r["par_c"] == PAR_C_JEFE).groupby([r[k] for k in LLAVE_HOGAR]).sum()
    dup_con = int(r.duplicated(LLAVE_HOGAR + ["n_ren"]).sum())
    dup_sin = int(r.duplicated(LLAVE_SIN_NPROVIV + ["n_ren"]).sum())
    ninos_personas = int((r["eda"] < 6).sum())
    ninos_hogares = int(g["n_ninos_0_5"].first().sum())
    ninos611_personas = int(r["eda"].between(6, 11).sum())
    ninos611_hogares = int(g["n_ninos_6_11"].first().sum())
    out = {
        "n_personas": len(r),
        "n_hogares": n_hogares,
        "n_jefes": n_jefes,
        "hogares_con_exactamente_un_jefe": bool((jefes_por_hogar == 1).all()),
        "filas_duplicadas_llave_con_n_pro_viv": dup_con,
        "filas_duplicadas_llave_SIN_n_pro_viv": dup_sin,
        "ninos_0_5_personas": ninos_personas,
        "ninos_0_5_suma_por_hogar": ninos_hogares,
        "ninos_6_11_personas": ninos611_personas,
        "ninos_6_11_suma_por_hogar": ninos611_hogares,
    }
    assert n_hogares == n_jefes, "El número de hogares no coincide con el de jefes"
    assert out["hogares_con_exactamente_un_jefe"], "Hay hogares sin jefe o con varios"
    assert dup_con == 0, "La llave de hogar no identifica a una persona de forma única"
    assert ninos_personas == ninos_hogares, "La suma de niños por hogar no cuadra"
    assert ninos611_personas == ninos611_hogares, "La suma de niños 6-11 por hogar no cuadra"
    return out


def preparar() -> pd.DataFrame:
    """Lee, filtra residentes, cuenta niños por hogar y corre las comprobaciones de hogares."""
    r = agregar_ninos_hogar(residentes(cargar()))
    comprobar_hogares(r)
    return r


def construir_analisis(r: pd.DataFrame, edad_min: int = 25, edad_max: int = 54) -> pd.DataFrame:
    """Muestra de análisis: personas de edad_min a edad_max, económicamente activas o no.

    Todas las indicadoras se definen con una condición explícita. Los códigos de «no
    especificado» (anios_esc 99, e_con 9) y los vacíos quedan como NaN: no se recodifican.
    """
    a = r[r["eda"].between(edad_min, edad_max) & r["clase1"].isin([1, 2])].copy()
    a["participa"] = (a["clase1"] == 1).astype(float)
    a["mujer"] = (a["sex"] == 2).astype(float)
    a["edad"] = a["eda"].astype(float)
    a["edad2"] = a["eda"] ** 2 / 100.0
    a["escolaridad"] = a["anios_esc"].where(a["anios_esc"] != ANIOS_ESC_NE).astype(float)
    ec = a["e_con"].where(a["e_con"].isin([1, 2, 3, 4, 5, 6]))  # 9 y vacíos -> NaN
    nan = ec.isna()
    a["casado"] = (ec == E_CON_CASADO).astype(float).mask(nan)
    a["union_libre"] = (ec == E_CON_UNION).astype(float).mask(nan)
    a["sep_div_viudo"] = ec.isin(E_CON_SEP_DIV_VIUDO).astype(float).mask(nan)
    # rural = localidad de menos de 2,500 habitantes (t_loc_tri == 4).
    # `ur` NO se usa: su clasificación no coincide con el tamaño de localidad (ver cuaderno 01).
    a["rural"] = (a["t_loc_tri"] == T_LOC_MENOS_2500).astype(float).mask(a["t_loc_tri"].isna())
    a["nino1"] = (a["n_ninos_0_5"] == 1).astype(float)
    a["nino2mas"] = (a["n_ninos_0_5"] >= 2).astype(float)
    a["esc611"] = (a["n_ninos_6_11"] >= 1).astype(float)
    # variables de robustez
    a["ninos_n"] = a["n_ninos_0_5"].clip(upper=3).astype(float)       # cuenta lineal, 3 = «3 o más»
    a["hijos_nv"] = a["n_hij"].where(a["n_hij"] != 99).clip(upper=6)   # sólo mujeres; 6 = «6 o más»
    return a


def faltantes(a: pd.DataFrame, regs: list) -> pd.DataFrame:
    """Cuenta de faltantes por variable y porcentaje sobre la muestra de edad."""
    cols = ["participa"] + regs
    f = a[cols].isna().sum().rename("faltantes").to_frame()
    f["porcentaje"] = (100 * f["faltantes"] / len(a)).round(3)
    return f


def muestra_modelo(a: pd.DataFrame, regs: list) -> pd.DataFrame:
    """Muestra completa en `participa` y `regs`. La misma se usa en logit y probit."""
    m = a.dropna(subset=["participa"] + regs)
    assert (m["fac_tri"] > 0).all(), "Hay factores de expansión no positivos en la muestra"
    return m


def tasa_ponderada(d: pd.DataFrame, por=None) -> pd.DataFrame:
    """Tasa de participación ponderada (PEA / (PEA + PNEA)) y PEA en millones."""
    d = d.assign(_pea=np.where(d["clase1"] == 1, d["fac_tri"], 0.0),
                 _pob=np.where(d["clase1"].isin([1, 2]), d["fac_tri"], 0.0))
    if por is None:
        s = d[["_pea", "_pob"]].sum().to_frame().T
    else:
        s = d.groupby(por)[["_pea", "_pob"]].sum()
    s["tasa_pct"] = 100 * s["_pea"] / s["_pob"]
    s["pea_millones"] = s["_pea"] / 1e6
    return s[["tasa_pct", "pea_millones"]]
