"""Datos de la ENOE 3T 2026 (tabla SDEMT): lectura, filtros y variables del proyecto.

El proyecto estudia a las mujeres de 25 a 54 años. Este módulo sólo prepara los datos;
los modelos están en el cuaderno 02. Las definiciones siguen FICHA_ESPECIFICACION.md.

No hay aleatoriedad en el proyecto, así que no se necesita semilla.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "datos" / "enoe_sdemt_2026t3_columnas.csv.gz"
RESULTADOS = RAIZ / "resultados"      # aquí se guardan las figuras y los cuadros principales

# ---------------------------------------------------------------------------
# Códigos de la tabla SDEMT. El diccionario de INEGI no se pudo abrir desde el
# entorno de trabajo, así que cada código se contrasta con los datos en el
# cuaderno 01 (sección 1).
# ---------------------------------------------------------------------------
C_RES_AUSENTE = 2          # ya no reside en el hogar: todas sus variables vienen vacías
PAR_C_JEFE = 101           # jefe(a) del hogar
E_CON_UNION, E_CON_CASADA, E_CON_SOLTERA = 1, 5, 6     # referencia: soltera
E_CON_SEP_DIV_VIUDA = (2, 3, 4)                        # e_con = 9 es «no especificado»
N_HIJ_NO_ESPECIFICADO = 99
ANIOS_ESC_NO_ESPECIFICADO = 99     # se trata como faltante, no como 99 años de estudio
T_LOC_MENOS_2500 = 4       # t_loc_tri: 1 = 100 mil o más, 2 = 15 mil a 99,999, 3 = 2,500 a 14,999, 4 = menos de 2,500

# Un hogar se identifica con estas siete columnas. `n_pro_viv` (número de vivienda) es
# indispensable: sin ella se mezclan hogares distintos (se comprueba en el cuaderno 01).
LLAVE_HOGAR = ["cd_a", "cve_ent", "con", "v_sel", "n_pro_viv", "n_hog", "h_mud"]

# Variables del modelo
CONTROLES = ["edad", "edad2", "escolaridad", "casada", "union_libre", "sep_div_viuda", "rural"]
HIJOS = ["hijos_nv", "ninos_0_5", "ninos_6_11"]


def cargar() -> pd.DataFrame:
    """Lee el extracto de la SDEMT. Todas las columnas son numéricas; un vacío es NaN."""
    return pd.read_csv(DATOS)


def residentes(d: pd.DataFrame) -> pd.DataFrame:
    """Entrevista completa (`r_def == 0`) y persona que sigue viviendo en el hogar."""
    return d[(d["r_def"] == 0) & (d["c_res"] != C_RES_AUSENTE)].copy()


def agregar_ninos_hogar(r: pd.DataFrame) -> pd.DataFrame:
    """Cuenta los niños del hogar y le asigna el conteo a todos sus miembros.

    `ninos_0_5`: residentes del hogar con menos de 6 años.
    `ninos_6_11`: residentes del hogar de 6 a 11 años.
    Se cuenta con TODOS los residentes (hombres y mujeres, de cualquier edad), antes de
    filtrar a las mujeres de 25 a 54 años. Un niño puede ser un hijo, un nieto o un sobrino:
    la variable mide niños en el hogar, no hijos de la mujer.
    """
    r = r.copy()
    r["_0_5"] = (r["eda"] < 6).astype(int)
    r["_6_11"] = r["eda"].between(6, 11).astype(int)
    # groupby(...).transform("sum") suma dentro de cada hogar y repite el total en TODAS las filas
    # de ese hogar. Así cada persona recibe el número de niños de su propio hogar.
    por_hogar = r.groupby(LLAVE_HOGAR)
    r["ninos_0_5"] = por_hogar["_0_5"].transform("sum")
    r["ninos_6_11"] = por_hogar["_6_11"].transform("sum")
    return r.drop(columns=["_0_5", "_6_11"])


def comprobar_hogares(r: pd.DataFrame) -> dict:
    """Identidades de la construcción de hogares. Falla (AssertionError) si alguna no se cumple.

    1. Hay exactamente un jefe por hogar, así que hogares = jefes.
    2. La llave de hogar más el renglón identifica una sola persona.
    3. La suma de niños por hogar es igual al número de niños en la tabla.
    """
    por_hogar = r.groupby(LLAVE_HOGAR)
    n_hogares = por_hogar.ngroups
    jefes = (r["par_c"] == PAR_C_JEFE).groupby([r[k] for k in LLAVE_HOGAR]).sum()
    llave_sin_nproviv = [k for k in LLAVE_HOGAR if k != "n_pro_viv"]
    out = {
        "n_personas": len(r),
        "n_hogares": n_hogares,
        "n_jefes": int((r["par_c"] == PAR_C_JEFE).sum()),
        "un_jefe_por_hogar": bool((jefes == 1).all()),
        "duplicados_con_llave_completa": int(r.duplicated(LLAVE_HOGAR + ["n_ren"]).sum()),
        "duplicados_si_se_omite_n_pro_viv": int(r.duplicated(llave_sin_nproviv + ["n_ren"]).sum()),
        "ninos_0_5_en_tabla": int((r["eda"] < 6).sum()),
        "ninos_0_5_suma_por_hogar": int(por_hogar["ninos_0_5"].first().sum()),
        "ninos_6_11_en_tabla": int(r["eda"].between(6, 11).sum()),
        "ninos_6_11_suma_por_hogar": int(por_hogar["ninos_6_11"].first().sum()),
    }
    assert out["n_hogares"] == out["n_jefes"], "hogares y jefes no coinciden"
    assert out["un_jefe_por_hogar"], "hay hogares sin jefe o con varios"
    assert out["duplicados_con_llave_completa"] == 0, "la llave de hogar no es única"
    assert out["ninos_0_5_en_tabla"] == out["ninos_0_5_suma_por_hogar"], "no cuadran los niños de 0 a 5"
    assert out["ninos_6_11_en_tabla"] == out["ninos_6_11_suma_por_hogar"], "no cuadran los niños de 6 a 11"
    return out


def preparar() -> pd.DataFrame:
    """Lee, filtra residentes, cuenta niños por hogar y corre las comprobaciones."""
    r = agregar_ninos_hogar(residentes(cargar()))
    comprobar_hogares(r)
    return r


def construir_muestra(r: pd.DataFrame, edad_min: int = 25, edad_max: int = 54) -> pd.DataFrame:
    """Mujeres de `edad_min` a `edad_max` años, económicamente activas o no.

    Cada indicadora se define con una condición explícita. Los códigos de «no
    especificado» y los vacíos quedan como NaN: no se recodifican como valores reales.
    """
    a = r[(r["sex"] == 2) & r["eda"].between(edad_min, edad_max) & r["clase1"].isin([1, 2])].copy()

    # Dependiente: 1 si está en la población económicamente activa (ocupada o buscando trabajo)
    a["participa"] = (a["clase1"] == 1).astype(float)

    # Controles
    a["edad"] = a["eda"].astype(float)
    a["edad2"] = a["eda"] ** 2 / 100.0          # dividido entre 100 para que el coeficiente no sea diminuto
    a["escolaridad"] = a["anios_esc"].where(a["anios_esc"] != ANIOS_ESC_NO_ESPECIFICADO).astype(float)
    ec = a["e_con"].where(a["e_con"].isin([1, 2, 3, 4, 5, 6]))     # 9 y vacíos -> NaN
    a["casada"] = (ec == E_CON_CASADA).astype(float).mask(ec.isna())
    a["union_libre"] = (ec == E_CON_UNION).astype(float).mask(ec.isna())
    a["sep_div_viuda"] = ec.isin(E_CON_SEP_DIV_VIUDA).astype(float).mask(ec.isna())
    a["rural"] = (a["t_loc_tri"] == T_LOC_MENOS_2500).astype(float)

    # Variables de interés
    a["hijos_nv"] = a["n_hij"].where(a["n_hij"] != N_HIJ_NO_ESPECIFICADO).astype(float)   # hijos nacidos vivos
    a["hay_nino"] = (a["ninos_0_5"] >= 1).astype(float)     # sólo para una prueba de robustez
    a["ninos_0_5"] = a["ninos_0_5"].astype(float)
    a["ninos_6_11"] = a["ninos_6_11"].astype(float)
    return a


def muestra_modelo(a: pd.DataFrame) -> pd.DataFrame:
    """Muestra común a todos los modelos: sin faltantes en ninguna variable.

    Se usa la MISMA muestra para los tres modelos y para logit y probit; si no, las
    diferencias entre modelos podrían venir de observaciones distintas.
    """
    return a.dropna(subset=["participa"] + CONTROLES + HIJOS)


def tasa_ponderada(d: pd.DataFrame, por=None) -> pd.DataFrame:
    """Tasa de participación (PEA / (PEA + PNEA)) y PEA en millones, con el factor de expansión."""
    d = d.assign(_pea=np.where(d["clase1"] == 1, d["fac_tri"], 0.0),
                 _pob=np.where(d["clase1"].isin([1, 2]), d["fac_tri"], 0.0))
    s = d[["_pea", "_pob"]].sum().to_frame().T if por is None else d.groupby(por)[["_pea", "_pob"]].sum()
    s["tasa_pct"] = 100 * s["_pea"] / s["_pob"]
    s["pea_millones"] = s["_pea"] / 1e6
    return s[["tasa_pct", "pea_millones"]]
