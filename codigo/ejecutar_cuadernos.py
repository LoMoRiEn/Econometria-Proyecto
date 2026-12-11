"""Ejecuta los tres cuadernos de principio a fin, en orden, y guarda las salidas en el .ipynb.

Equivale a «Restart & Run All» en cada cuaderno. Uso, desde la raíz del repositorio:

    python codigo/ejecutar_cuadernos.py

Cada cuaderno se ejecuta con `codigo/` como directorio de trabajo (así encuentra `enoe.py`
y `modelos.py`). Si alguna verificación falla, el cuaderno 03 lanza un error y este script se detiene.
Los cuadros y figuras quedan en `resultados/`.
"""
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient

CODIGO = Path(__file__).resolve().parent
CUADERNOS = [
    "01_datos_y_construccion.ipynb",
    "02_estimacion.ipynb",
    "03_verificacion.ipynb",
]


def main() -> None:
    for nombre in CUADERNOS:
        t0 = time.time()
        nb = nbformat.read(CODIGO / nombre, as_version=4)
        NotebookClient(nb, timeout=3600, kernel_name="python3",
                       resources={"metadata": {"path": str(CODIGO)}}).execute()
        nbformat.write(nb, CODIGO / nombre)
        print(f"OK  {nombre}  ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    sys.exit(main())
