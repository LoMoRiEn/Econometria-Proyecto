# Lista de verificación antes de entregar

Formato de `Clase_15_CodigoAsistidoPorIA/05_Reproducibilidad/lista_de_verificacion.md`.
`[x]` = comprobado, con la evidencia indicada. `[ ]` = pendiente, lo debe marcar el equipo.

---

## 1. El cuaderno corre

- [x] **Reiniciar el kernel y ejecutar todo de principio a fin.** `python codigo/ejecutar_cuadernos.py` ejecuta los tres cuadernos en orden con un kernel nuevo cada uno
      (3 min 14 s). Se probó en una copia del repositorio sin `.venv` ni `resultados/`, con un entorno nuevo creado desde `requirements.txt`.
- [x] Ninguna celda depende de una variable definida en una celda que ya no existe: lo prueba la ejecución de principio a fin del punto anterior.
- [x] Las rutas son **relativas**: se calculan desde `Path(__file__)` en `enoe.py` y los cuadernos corren con `codigo/` como directorio de trabajo.
- [x] Los datos están en el repositorio: `datos/enoe_sdemt_2026t3_columnas.csv.gz` (6.7 MB). El ZIP completo de INEGI no se versiona porque INEGI bloquea las descargas por script;
      `codigo/extraer_columnas.py` regenera el archivo si se tiene el ZIP (paso opcional).

## 2. El ambiente está declarado

- [x] `requirements.txt` incluye las bibliotecas usadas, con versión exacta (`==`).
- [x] La versión de Python está anotada: 3.12.13 (en `requirements.txt` y en el README).
- [x] **Semilla:** no hay aleatoriedad en el proyecto (ni simulación, ni *bootstrap*, ni muestreo), así que no hay semilla que fijar. Se declara en el README.

## 3. Los datos son los que se cree

- [x] `N` reportado = `N` que el modelo usó: el código afirma que logit y probit usan la misma muestra y que la suma de los N por sexo es igual al número de filas de la muestra (165,958).
- [x] Los faltantes están contados y reportados, no descartados en silencio: `resultados/muestra_faltantes.csv` (escolaridad 488, estado conyugal 24; 509 observaciones descartadas).
- [x] Las categóricas están codificadas **explícitamente**, nombrando la categoría que vale 1 y la de referencia (`FICHA_ESPECIFICACION.md`, sección 2). No se usa `factorize`, `cat.codes` ni `LabelEncoder`.
      Las indicadoras de entidad usan `pd.get_dummies(..., drop_first=True)`: la referencia es la entidad de menor clave.
- [x] Al comparar modelos, ambos se estimaron sobre **la misma muestra**: logit y probit, y, para el modelo con `n_hij`, el modelo principal se re-estima en esa misma submuestra (88,167 mujeres).
      Las variantes de 25 a 44 años y la ponderada contra la no ponderada comparan muestras o ponderadores distintos **a propósito**, y así se declara.

## 4. El estimador es el que se quería

- [x] Ninguna indicadora está incluida junto con todas sus categorías y la constante. El rango de la matriz de regresores es completo (42 de 42; número de condición 1,595), `resultados/verificaciones.csv`.
- [x] Los errores estándar están al **nivel de agrupamiento** correcto: UPM (unidad primaria de muestreo). Se compararon con los clásicos y los robustos (`resultados/ee_clasico_robusto_agrupado.csv`).
- [x] Los efectos marginales son **AME ponderados** y el texto dice cuál se reporta y por qué no el MEM (README, «Modelo y estimador»; `resultados/ame_vs_mem.csv`).
- [x] No aplica interpretar `exp(b) − 1`: la dependiente no está en logaritmos.
- [x] No aplica comparar `R²` entre modelos con distinta dependiente: se reporta el pseudo R² de McFadden, pero no se compara entre variables dependientes distintas.

## 5. Hay al menos una verificación independiente

- [x] El resultado se contrasta contra un **número publicado**: tasa de participación y PEA (total, mujeres, hombres) contra el boletín de INEGI del 25 nov 2026. Diferencia máxima 0.037.
- [x] El mismo objeto se calcula por **dos vías independientes**: coeficientes por MV a mano contra `statsmodels`; errores estándar propios contra `statsmodels`; AME propio contra `get_margeff` y contra `predict`.
- [x] Se comprueban **identidades**: score ponderado igual a cero, tasa predicha igual a la observada en el logit, probabilidades en (0, 1), hogares igual a jefes, suma de niños por hogar.

## 6. Los signos y las magnitudes tienen sentido

- [x] **Antes de estimar** se anotaron los signos esperados (`FICHA_ESPECIFICACION.md`, sección 6) y se compararon (`resultados/signos_esperados_vs_estimados.csv`): 15 de 16 coinciden.
      La covariable `urbano` se cambió por `rural` después de ver una primera corrida; el motivo (validez de la definición) está en la ficha, sección 8.
- [x] Las magnitudes son plausibles: AME entre −26 y +10 pp, probabilidades ajustadas entre 0.063 y 0.996, ningún valor fuera de rango.
- [x] Los resultados que contradicen lo esperado se dicen y se explican (o se reconoce que no se explican): `esc611` en hombres (+1.0 pp en vez de cero); `n_hij` sin asociación; razón logit/probit de 2.0 en hombres.

## 7. El uso de IA está documentado

- [x] El README declara **en qué se usó** el asistente: leer materiales, escribir código, depurar y redactar.
- [x] **Toda cita bibliográfica fue verificada contra la fuente real:** sólo hay tres referencias (boletín de INEGI, página de microdatos de INEGI y repositorio del curso) y se abrieron.
- [x] Ningún resultado numérico proviene de un modelo generativo: las cifras salen de `resultados/` y de los cuadernos ejecutados.
- [ ] **Cada integrante puede explicar cada línea** del código que entrega. *Lo debe marcar cada integrante después de leer el código; no lo puede marcar el asistente.*

---

## Pendientes antes de entregar

- [ ] Confirmar que la tabla de **contribuciones** del README coincide con lo que cada integrante hizo, y ajustarla si no.
- [x] El repositorio https://github.com/alejandro0109005-gif/Econometr-a-Proyecto es público y existe (sólo tiene un `README.md` inicial).
- [ ] Clonar el repositorio propio en otra carpeta y correr `python codigo/ejecutar_cuadernos.py` (es la misma prueba que harán los profesores).
- [ ] En el correo: nombres y **números de cuenta** de los tres integrantes y la liga al repositorio. Asunto: `Proyecto final Econometría I – Rojas, Guzmán, López`.
