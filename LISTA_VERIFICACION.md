# Lista de verificación antes de entregar

Formato de `Clase_15_CodigoAsistidoPorIA/05_Reproducibilidad/lista_de_verificacion.md`.
`[x]` = comprobado, con la evidencia indicada. `[ ]` = pendiente, lo debe marcar el equipo.

---

## 1. El cuaderno corre

- [x] **Reiniciar el kernel y ejecutar todo de principio a fin.** `jupyter nbconvert --to notebook --execute --inplace codigo/proyecto.ipynb`
      ejecuta el cuaderno completo con un kernel nuevo (equivale a *Restart & Run All*). Se probó en un clon del repositorio con un entorno nuevo creado desde `requirements.txt`.
- [x] Ninguna celda depende de una variable definida en una celda que ya no existe: lo prueba la ejecución de principio a fin.
- [x] Las rutas son **relativas**: se calculan desde `Path(__file__)` en `enoe.py`, y el cuaderno corre con `codigo/` como directorio de trabajo.
- [x] Los datos están en el repositorio: `datos/enoe_sdemt_2026t3_columnas.csv.gz` (6.7 MB). El ZIP completo de INEGI no se versiona porque INEGI bloquea las
      descargas por script; `codigo/extraer_columnas.py` regenera el archivo si se tiene el ZIP (paso opcional).

## 2. El ambiente está declarado

- [x] `requirements.txt` incluye las bibliotecas usadas, con versión exacta (`==`).
- [x] La versión de Python está anotada: 3.12.13.
- [x] **Semilla:** no hay aleatoriedad en el proyecto (ni simulación, ni *bootstrap*, ni muestreo), así que no hay semilla que fijar. Se declara en el README.

## 3. Los datos son los que se cree

- [x] `N` reportado = `N` que el modelo usó: el cuaderno comprueba que los seis modelos (A, B y C, logit y probit) usan el mismo número de observaciones, 88,167.
- [x] Los faltantes están contados y reportados, no descartados en silencio: sección 1.4 del cuaderno (escolaridad 230, estado conyugal 14, hijos nacidos vivos 2; 243 mujeres descartadas).
- [x] Los códigos de «no especificado» (99 en escolaridad y en hijos nacidos vivos, 9 en estado conyugal) son faltantes, no valores. Se corrigió un error en una versión intermedia que tomaba 99 como años de escolaridad.
- [x] Las categóricas están codificadas **explícitamente**, nombrando la categoría que vale 1 y la de referencia (ficha, sección 2). No se usa `factorize`, `cat.codes` ni `LabelEncoder`.
      Las indicadoras de entidad usan `pd.get_dummies(..., drop_first=True)`: la referencia es la entidad de menor clave.
- [x] Al comparar modelos, ambos se estimaron sobre **la misma muestra**: las tres especificaciones y logit con probit. Las variantes de robustez (25 a 44 años, con pesos) cambian muestra o ponderación **a propósito**, y así se declara.

## 4. El estimador es el que se quería

- [x] Ninguna indicadora está incluida junto con todas sus categorías y la constante. Rango de la matriz de regresores completo (42 de 42; número de condición 1,583), `resultados/verificaciones.csv`.
- [x] Los errores estándar están al **nivel de agrupamiento** correcto: UPM. Se compararon con los clásicos y los robustos (sección 2.6 del cuaderno).
- [x] Los efectos marginales son **AME**, y el texto dice cuál se reporta y por qué no el MEM (README; sección 2.7 del cuaderno).
- [x] No aplica interpretar `exp(b) − 1`: la dependiente no está en logaritmos.
- [x] No aplica comparar `R²` entre modelos con distinta dependiente. Se reporta el pseudo R² de McFadden y se compara sólo entre las especificaciones A, B y C, que tienen la misma dependiente y la misma muestra.

## 5. Hay al menos una verificación independiente

- [x] El resultado se contrasta contra un **número publicado**: tasa de participación y PEA (total, mujeres, hombres) contra el boletín de INEGI del 25 de noviembre de 2026. Diferencia máxima 0.037.
- [x] El mismo objeto se calcula por **dos vías independientes**: `Logit`/`Probit` contra GLM binomial (coeficientes y errores), y AME de `get_margeff` contra el cálculo con `predict`.
- [x] Se comprueban **identidades**: score igual a cero, tasa predicha igual a la observada en el logit, probabilidades en (0, 1), rango completo, y las identidades de hogares.

## 6. Los signos y las magnitudes tienen sentido

- [x] Los signos esperados se anotaron en la ficha (sección 6) antes de correr el cuaderno final, **pero después de una exploración previa de los datos de mujeres**, y se compararon (sección 2.5 del cuaderno): coinciden 8 de 9. La ficha lo declara (encabezado y sección 8).
- [x] El signo que no coincide (`hijos_nv`, esperado negativo, estimado ligeramente positivo en C) se reporta y se discute en el README, sin cambiar el signo esperado.
- [x] Las magnitudes son plausibles: AME entre −9 y +2 pp, probabilidades ajustadas entre 0.043 y 0.969, ningún valor fuera de rango.
- [x] La ficha declara que la expectativa de que los niños pequeños absorban el efecto de `hijos_nv` vino de una exploración previa de los datos, y no es una predicción hecha antes de verlos (sección 8).

## 7. El uso de IA está documentado

- [x] El README declara **en qué se usó** el asistente: leer materiales, escribir código, depurar y redactar.
- [x] **Toda cita bibliográfica fue verificada contra la fuente real:** hay tres referencias (boletín de INEGI, página de microdatos de INEGI y repositorio del curso), y se abrieron.
- [x] Ningún resultado numérico proviene de un modelo generativo: las cifras salen de `resultados/` y del cuaderno ejecutado.
- [ ] **Cada integrante puede explicar cada línea** del código que entrega. *Lo debe marcar cada integrante después de leer el código; no lo puede marcar el asistente.*

---

## Pendientes antes de entregar

- [ ] Confirmar que la tabla de **contribuciones** del README coincide con lo que cada integrante hizo, y ajustarla si no.
- [ ] Clonar el repositorio propio en otra carpeta y correr `jupyter nbconvert --to notebook --execute --inplace codigo/proyecto.ipynb` (es la misma prueba que harán los profesores).
- [ ] En el correo: nombres y **números de cuenta** de los tres integrantes y la liga https://github.com/alejandro0109005-gif/Econometr-a-Proyecto.
      Asunto: `Proyecto final Econometría I – Rojas, Guzmán, López`.
