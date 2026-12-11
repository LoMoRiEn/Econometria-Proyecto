"""Extrae de la tabla SDEMT de la ENOE (3T 2026) sólo las columnas que usa el proyecto.

Este paso es OPCIONAL para quien clona el repositorio: el resultado ya está en
`datos/enoe_sdemt_2026t3_columnas.csv.gz`. Sólo hace falta para regenerarlo desde el
archivo completo de INEGI.

Uso (desde la raíz del repositorio):
    python codigo/extraer_columnas.py [ruta/al/enoe_2026_trim3_csv.zip]

El ZIP se baja a mano desde https://www.inegi.org.mx/programas/enoe/15ymas/ (sección
Microdatos, 2026, trimestre 3, CSV) porque INEGI bloquea las descargas por script.
Por omisión se busca en `datos/crudo/enoe_2026_trim3_csv.zip` (carpeta ignorada por git).
"""
import hashlib
import sys
import zipfile
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ZIP_POR_OMISION = RAIZ / "datos" / "crudo" / "enoe_2026_trim3_csv.zip"
SALIDA = RAIZ / "datos" / "enoe_sdemt_2026t3_columnas.csv.gz"
TABLA = "ENOE_SDEMT326.csv"

COLUMNAS = [
    # llave de hogar y de persona
    "cd_a", "cve_ent", "con", "upm", "v_sel", "n_pro_viv", "n_hog", "h_mud", "n_ren",
    # filtros de universo
    "r_def", "c_res",
    # variables del modelo
    "sex", "eda", "e_con", "anios_esc", "ur", "t_loc_tri", "par_c", "n_hij", "clase1",
    # ponderador del diseño
    "fac_tri",
]


def main(ruta_zip: Path) -> None:
    with zipfile.ZipFile(ruta_zip) as z:
        with z.open(TABLA) as f:
            # dtype=str: los campos vacíos vienen como " " y no deben interpretarse a ciegas
            d = pd.read_csv(f, usecols=COLUMNAS, dtype=str, encoding="latin-1")
    d = d[COLUMNAS]
    for c in COLUMNAS:
        # " " (vacío) y cualquier cosa no numérica quedan como NaN; se cuentan abajo
        d[c] = pd.to_numeric(d[c].str.strip(), errors="coerce")
    print("Filas leídas:", len(d))
    print("Faltantes por columna:")
    print(d.isna().sum().to_string())
    # mtime=0 para que el .gz sea idéntico byte a byte en cada corrida
    d.to_csv(SALIDA, index=False, compression={"method": "gzip", "mtime": 0})
    sha = hashlib.sha256(SALIDA.read_bytes()).hexdigest()
    print(f"Escrito: {SALIDA.relative_to(RAIZ)}  ({SALIDA.stat().st_size/1e6:.1f} MB)")
    print("sha256:", sha)


if __name__ == "__main__":
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else ZIP_POR_OMISION
    if not ruta.exists():
        sys.exit(f"No se encontró {ruta}. Bájalo de INEGI (ver docstring).")
    main(ruta)
