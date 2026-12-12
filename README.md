# ¿Hijos o niños pequeños? Participación laboral de las mujeres en México

**Econometría I — Facultad de Ciencias, UNAM · Semestre 2027-I**

**Equipo:** Rojas Irineo Alejandro, Guzmán Alvarez Michelle, López Morales Ricardo Enrique

Archivos del proyecto: [`FICHA_ESPECIFICACION.md`](FICHA_ESPECIFICACION.md) (la primera versión se escribió antes de estimar; la actual se reescribió para el enfoque en mujeres, ver su sección 8),
[`LISTA_VERIFICACION.md`](LISTA_VERIFICACION.md) (lista de reproducibilidad recorrida), `codigo/` y `resultados/`.

---

## Pregunta empírica

> Entre las mujeres de 25 a 54 años en México, en el tercer trimestre de 2026: ¿se asocia más con participar en
> el mercado laboral (estar ocupada o buscar empleo) el **número de hijos nacidos vivos** o la **presencia de niños
> pequeños en el hogar**? ¿En cuántos puntos porcentuales cambia la probabilidad de participar con cada una?
> Pregunta secundaria de estimación: ¿cambian los efectos marginales promedio (AME) si el modelo es logit o probit?

El trabajo es **descriptivo**: mide asociaciones condicionales, no el efecto causal de tener hijos.

## Datos

| | |
|---|---|
| Fuente | INEGI, Encuesta Nacional de Ocupación y Empleo (ENOE), población de 15 años y más, microdatos del 3.er trimestre de 2026, tabla `SDEMT` (https://www.inegi.org.mx/programas/enoe/15ymas/) |
| Archivo | `datos/enoe_sdemt_2026t3_columnas.csv.gz`: sólo las 21 columnas que se usan de la tabla completa. SHA-256: `a465d6c4cac5888b62fbd9a04360d2966e2ac80c5ba01bf5833cb936e9047620` |
| Unidad de observación | Mujer residente de un hogar |
| N | 412,008 filas en la tabla; 88,410 mujeres de 25 a 54 años, activas o no; **88,167 en los modelos** (20,572 UPM). Se descartan 243 por faltantes: escolaridad 230, estado conyugal 14, hijos nacidos vivos 2, con traslape (sección 1.4 del cuaderno) |
| Periodo | julio a septiembre de 2026 |

INEGI bloquea las descargas por script, así que el archivo completo no se versiona. `codigo/extraer_columnas.py`
regenera el archivo de `datos/` a partir del ZIP de INEGI (paso opcional, ver «Cómo reproducir»).

| Variable | Definición | Unidades |
|---|---|---|
| `participa` (dependiente) | 1 si `clase1 == 1` (población económicamente activa); 0 si `clase1 == 2` | 0/1 |
| `edad`, `edad2` | `eda`; `eda² / 100` | años |
| `escolaridad` | `anios_esc` (99, «no especificado», es faltante) | años de estudio |
| `casada`, `union_libre`, `sep_div_viuda` | `e_con` = 5; 1; 2, 3 o 4. Referencia: soltera | 0/1 |
| `rural` | 1 si `t_loc_tri == 4` (localidad de menos de 2,500 habitantes) | 0/1 |
| entidad | efectos fijos (31 indicadoras) | |
| `hijos_nv` | hijos nacidos vivos (`n_hij`; 99 es faltante) | número |
| `ninos_0_5`, `ninos_6_11` | residentes del hogar con menos de 6 años y de 6 a 11 años | número |

**Qué miden las variables de hijos.** `hijos_nv` cuenta todos los hijos que la mujer ha tenido, de cualquier edad,
vivan o no con ella. `ninos_0_5` y `ninos_6_11` cuentan los niños que viven en su hogar, con todos los residentes
(hombres y mujeres, de cualquier edad): pueden ser hijos, nietos o sobrinos. La llave de hogar incluye `n_pro_viv`
(número de vivienda); sin ella hay 15,720 personas con la misma llave y el mismo renglón. El código exige que haya un
jefe por hogar (125,044 hogares = 125,044 jefes) y que la suma de niños por hogar sea igual al número de niños en la
tabla (24,618 de 0 a 5 años; 36,019 de 6 a 11).

**Códigos verificados contra los datos.** El diccionario de INEGI no se pudo abrir desde el entorno de trabajo, así
que los códigos se contrastaron en la parte 1 del cuaderno: `c_res == 2` son las personas que ya no residen (sus variables
vienen vacías); `e_con == 6` tiene la edad media más baja (29.0) y la 4 la más alta (70.1); `n_hij` sólo existe para
mujeres. `ur` no se usa porque no coincide con el tamaño de localidad (7,419 personas de localidades de menos de
2,500 habitantes tienen `ur == 1`).

## Modelo y estimador

Logit y probit de `participa` sobre los regresores, con tres especificaciones y **la misma muestra**:

| | Variables de hijos |
|---|---|
| A | `hijos_nv` |
| B | `ninos_0_5` y `ninos_6_11` |
| C (principal) | las tres |

Controles en las tres: `edad`, `edad2`, `escolaridad`, estado conyugal, `rural` y efectos fijos de entidad.

- **Estimador:** máxima verosimilitud con `statsmodels` (`Logit` y `Probit`), sin factor de expansión.
  Los resultados describen a las mujeres de **esta muestra**, no a todas las de México (ver «Limitaciones»).
- **Por qué logit/probit y no un modelo lineal de probabilidad:** la dependiente es binaria y la probabilidad
  ajustada llega a 0.97; el modelo lineal puede salirse de [0, 1] y es heterocedástico por construcción.
- **Errores estándar agrupados por `upm`** (unidad primaria de muestreo, 20,572 grupos): es el nivel al que se
  selecciona la muestra y dentro del cual hay correlación entre mujeres. El error agrupado fue entre 1.01 y 1.22
  veces el clásico, y la diferencia se concentra en los regresores que varían entre conglomerados (`rural` 1.22,
  `escolaridad` 1.08; `hijos_nv` 1.02, `ninos_0_5` 1.04; sección 2.6 del cuaderno).
- **Efecto marginal: AME**, en puntos porcentuales, calculado con `get_margeff(at="overall", dummy=True)`.
  No se usa el MEM: evalúa en una mujer promedio que no existe (0.29 niños menores de 6, 0.16 rural). En esta
  muestra el MEM difirió del AME en 12.5 % en todas las variables continuas y de conteo (sección 2.7 del cuaderno);
  es el mismo factor en todas porque en un modelo de índice único cambia sólo la densidad. Para `hijos_nv`,
  `ninos_0_5`, `ninos_6_11` y `escolaridad` el AME es la derivada promediada; para `rural`, el cambio de 0 a 1.
  No se reporta el AME de `edad` (entra con su cuadrado) ni el de las indicadoras de estado conyugal (excluyentes,
  con referencia que `get_margeff` no fija); sus coeficientes están en `resultados/coeficientes.csv`.
- **Cuenta lineal:** los conteos entran como número, es decir, se supone el mismo efecto por cada hijo o niño
  adicional. La variante con un indicador de «algún niño menor de 6» muestra qué pasa sin ese supuesto.

## Estrategia de identificación

**El trabajo es descriptivo y no identifica un efecto causal.** Lo que se estima es la diferencia en la probabilidad
de participar entre mujeres de la misma edad, escolaridad, estado conyugal, tipo de localidad y entidad, que sólo
difieren en sus hijos o en los niños de su hogar. Una lectura causal («tener un hijo reduce la participación»)
requeriría que, condicional en esas variables, los hijos fueran independientes de las preferencias laborales no
observadas. No se sostiene:

- **Decisión conjunta:** quienes planean trabajar pueden posponer o adelantar los hijos. El sesgo va en una
  dirección desconocida.
- **Variables omitidas:** ingreso de la pareja y del hogar, acceso a guarderías, redes familiares y tipo de empleo
  disponible no están en el modelo.
- **Medición:** `ninos_0_5` y `ninos_6_11` son niños del hogar, no hijos de la mujer; `hijos_nv` incluye hijos
  adultos o que viven en otro lugar. No se mide quién más puede cuidar a los niños.
- **Una sola sección transversal:** sin variación en el tiempo para controlar heterogeneidad no observada.

Evidencia que se ofrece y su alcance: el resultado es estable entre logit y probit y entre variantes (ver
«Robustez»). Eso muestra que no depende de la forma del modelo, pero no identifica un efecto causal. Por eso el texto
habla de «asociación» y «diferencia de probabilidad».

**Signos esperados.** Se anotaron antes de correr el cuaderno final, pero después de una exploración previa de los datos de mujeres (`FICHA_ESPECIFICACION.md`, secciones 6 y 8), así que no son predicciones a ciegas. Se
comparan en la sección 2.5 del cuaderno: **coinciden 8 de 9**. El que falla es `hijos_nv`: se
esperaba negativo y sale ligeramente positivo en la especificación C (ver «Resultados»). El signo esperado no se cambió.

## Resultados principales

AME del logit, en puntos porcentuales de probabilidad, con IC al 95 % entre paréntesis (`resultados/ame.csv`).
Las tres especificaciones usan las mismas 88,167 mujeres.

| Variable | A: sólo hijos | B: sólo niños en el hogar | C: principal |
|---|---|---|---|
| Hijos nacidos vivos (por hijo) | −0.77 (−1.03, −0.51) | | **+0.29 (0.00, +0.57)** |
| Niños menores de 6 en el hogar (por niño) | | −5.42 (−5.99, −4.86) | **−5.56 (−6.14, −4.98)** |
| Niños de 6 a 11 en el hogar (por niño) | | −2.50 (−2.96, −2.04) | **−2.66 (−3.14, −2.17)** |
| Escolaridad (por año) | +2.15 (+2.06, +2.24) | +2.11 (+2.03, +2.19) | +2.14 (+2.05, +2.22) |
| Localidad de menos de 2,500 habitantes | −9.02 (−10.08, −7.96) | −8.78 (−9.84, −7.73) | −8.81 (−9.87, −7.76) |

**1. La presencia de niños pequeños en el hogar se asocia fuertemente con una menor participación.**
Por cada niño menor de 6 años en el hogar, la probabilidad de participar es **5.6 puntos porcentuales menor
(−6.1 a −5.0)**, entre mujeres de la misma edad, escolaridad, estado conyugal, localidad y entidad, y con el mismo
número de hijos nacidos vivos. La probabilidad media predicha baja de 64.8 % sin niños pequeños a 59.2 % con uno,
53.3 % con dos y 47.3 % con tres (sección 2.8 del cuaderno, figura 4). Cada niño de 6 a 11 años se
asocia con 2.7 pp menos (−3.1 a −2.2), menos de la mitad que un niño menor de 6. Es una diferencia entre grupos
comparables en lo observado, no lo que le pasaría a una mujer concreta si tuviera un hijo.

**2. El número de hijos nacidos vivos casi no importa una vez que se controla por los niños del hogar.**
Solo, cada hijo se asocia con 0.8 pp menos de participación (−1.0 a −0.5). Al agregar los niños que viven en el
hogar, ese efecto desaparece y el signo se invierte: **+0.3 pp por hijo (0.0 a +0.6)**, en el límite de la
significancia (el coeficiente tiene z = 1.98). Esto **no es el signo esperado**, y es sensible a la variante:
+0.6 pp (+0.2 a +1.0) en mujeres de 25 a 44 años, +0.2 (−0.1 a +0.5) con un indicador de «algún niño menor de 6» y
+0.5 con factor de expansión. Lo que se puede afirmar es que **no es negativo** y que, a lo más, es de unas décimas de
punto por hijo, mucho menor que el de los niños pequeños. Una posible explicación es que dos mujeres con los mismos
niños en el hogar pero distinto número de hijos difieren en que las de más hijos los tienen mayores, que pueden
ayudar con el cuidado o aportar ingreso. Esa explicación no se probó.

**3. Logit y probit dan los mismos AME.**
La mayor diferencia entre ambos es **0.07 pp** (localidad rural), que equivale a 0.14 errores estándar. En
`ninos_0_5` es 0.01 pp (sección 2.4 del cuaderno). Los **coeficientes** sí cambian por la escala: el logit
es 1.66 veces el probit (mediana de los coeficientes significativos; rango 1.64 a 1.73), en línea con la razón de
desviaciones estándar de las dos distribuciones (π/√3 = 1.81). Los AME se pueden comparar entre modelos y los
coeficientes no.

Otros resultados, con la misma salvedad descriptiva. Controlando por todo lo anterior, estar casada se asocia con
una probabilidad menor de participar que ser soltera (coeficiente logit −1.19, z = −50.8), y unión libre también
(−0.88). Cada año de escolaridad se asocia con +2.1 pp (+2.0 a +2.2). El máximo de la participación según edad,
por el término cuadrático, se alcanza a los 40.3 años.

![Participación descriptiva](resultados/fig1_participacion_descriptiva.png)
![AME de la especificación C, logit y probit](resultados/fig2_ame_logit_probit.png)
![AME de cada variable según la especificación](resultados/fig3_ame_por_especificacion.png)
![Probabilidad predicha](resultados/fig4_prediccion_por_ninos.png)

**Cómo leer las figuras.**

- **Figura 1.** Tasa de participación de la muestra según el número de hijos nacidos vivos (izquierda) y de niños menores de 6 años en el hogar (derecha). Son comparaciones simples, sin controles: la participación baja con ambas medidas.
- **Figura 2.** Cada punto es un AME (el cambio en la probabilidad de participar, en puntos porcentuales) y la línea es su intervalo de confianza al 95 %. Si la línea cruza el 0, el efecto no se distingue de cero. Los círculos son el logit y los cuadrados el probit: casi se empalman, que es la respuesta a la pregunta secundaria.
- **Figura 3.** Muestra qué pasa con cada variable según lo que incluye el modelo (gris: sólo hijos nacidos vivos; verde: sólo niños del hogar; azul: las tres). Lo importante es la fila de arriba: el efecto negativo de los hijos nacidos vivos cuando va solo (gris) desaparece cuando se agregan los niños del hogar (azul).
- **Figura 4.** Probabilidad media predicha de participar si todas las mujeres de la muestra tuvieran 0, 1, 2 o 3 niños menores de 6 años en el hogar, dejando el resto como está.

### Robustez (`resultados/robustez.csv`)

AME del logit C, en puntos porcentuales:

| Variante | Hijos nacidos vivos | Niños menores de 6 | Niños de 6 a 11 |
|---|---|---|---|
| Principal (25 a 54 años) | +0.29 (0.00, +0.57) | −5.56 (−6.14, −4.98) | −2.66 (−3.14, −2.17) |
| 25 a 44 años (N = 59,943) | +0.59 (+0.20, +0.97) | −6.47 (−7.11, −5.83) | −2.95 (−3.51, −2.38) |
| Indicador «algún niño menor de 6» | +0.20 (−0.08, +0.48) | −7.04 (−7.82, −6.26) (indicador) | −2.59 (−3.08, −2.11) |
| Con factor de expansión (sólo punto) | +0.48 | −5.22 | −3.11 |

La conclusión sobre los niños pequeños es estable (entre −5.2 y −6.5 pp por niño). La de hijos nacidos vivos
depende de la variante.

## Verificación

Se hicieron tres tipos de verificación (parte 3 del cuaderno). Todas pasan y el cuaderno se detiene con un error
si alguna no pasa (`resultados/verificaciones.csv`).

**V1. Número publicado.** La tasa de participación y la PEA calculadas con los microdatos coinciden con el boletín de
INEGI del 25 de noviembre de 2026 (tolerancia: el redondeo de la cifra publicada, ±0.05):

| | Tasa calculada | Tasa publicada | PEA calculada (millones) | PEA publicada (millones) |
|---|---|---|---|---|
| Total | 59.032 | 59.0 | 61.963 | 62.0 |
| Mujeres | 45.929 | 45.9 | 25.633 | 25.6 |
| Hombres | 73.910 | 73.9 | 36.329 | 36.3 |

Con la edad topada en 97 la PEA total sale 61.94 y queda fuera del redondeo; con «98 y más» incluido, como lo hace
INEGI, sale 61.96.

**V2. Dos implementaciones que coinciden** (secciones V2a y V2b del cuaderno):
- `Logit`/`Probit` contra un GLM binomial de `statsmodels` (dos rutinas de estimación distintas): coeficientes con
  diferencia máxima **2.8e−14** y errores agrupados con diferencia relativa de **2.4e−12**.
- AME de `get_margeff` contra el cálculo directo con `predict` sobre datos modificados:
  diferencia máxima **2.0e−12** (derivada numérica, variables continuas y de conteo) y **8.6e−16** (cambio de 0 a 1 en
  `rural`). Es el mismo objeto matemático calculado por dos caminos de código, así que la diferencia es de
  redondeo de la máquina.

**V3. Identidades:** score igual a cero en todos los regresores (máx. 8.8e−15); en el logit, tasa predicha igual a la
observada (1.1e−16); probabilidades ajustadas entre 0.043 y 0.969; matriz de regresores de rango completo (42 de 42,
número de condición 1,583); y las identidades de hogares (arriba).

## Cómo reproducir

```bash
git clone https://github.com/alejandro0109005-gif/Econometr-a-Proyecto.git
cd Econometr-a-Proyecto
python -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace codigo/proyecto.ipynb
```

Ese comando ejecuta `codigo/proyecto.ipynb` de principio a fin (equivale a abrirlo en Jupyter y elegir *Kernel → Restart & Run All*) y escribe las figuras y los cuadros principales en `resultados/`. El cuaderno tiene tres partes:

1. **Datos y descriptivos:** contrasta los códigos, cuenta los niños por hogar, verifica contra el boletín de INEGI (V1), arma la muestra y los descriptivos.
2. **Estimación:** logit y probit, AME, comparación logit/probit, signos, errores estándar, AME contra MEM, probabilidad predicha y robustez.
3. **Verificación:** V2 y V3.

El módulo `codigo/enoe.py` tiene la lectura, los filtros y la construcción de variables.

**Qué hay en `resultados/`:** las cuatro figuras (`fig1` a `fig4`) y cuatro cuadros (`coeficientes.csv`, `ame.csv`, `robustez.csv` y `verificaciones.csv`). Los demás cuadros se ven en el cuaderno ejecutado. Los `.csv` son tablas de texto que se abren con Excel.

**Paso opcional:** `python codigo/extraer_columnas.py` regenera `datos/enoe_sdemt_2026t3_columnas.csv.gz` desde el ZIP
completo de INEGI, que debe bajarse a mano de https://www.inegi.org.mx/programas/enoe/15ymas/ (Microdatos, 2026,
trimestre 3, CSV) y guardarse como `datos/crudo/enoe_2026_trim3_csv.zip`. No hace falta para reproducir los resultados.

**Entorno:** Python 3.12.13, versiones exactas en `requirements.txt`. **Semilla:** no hay aleatoriedad en el proyecto,
así que no se necesita. **Tiempo de ejecución:** entre 1 y 2 minutos.

## Declaración del uso de inteligencia artificial

Se usó un asistente de IA (Kiro) para: buscar y leer la guía, la rúbrica y los materiales del curso (incluidos los
cuadernos `Clase_05` y `Clase_15`, que se tomaron como modelo de estilo y de verificación) y el boletín de INEGI;
escribir el código (`codigo/*.py` y el cuaderno); depurarlo (detectó, por ejemplo, que la llave de hogar sin
`n_pro_viv` junta hogares distintos, que `ur` no coincide con el tamaño de localidad y que una versión intermedia no
excluía el código 99 de escolaridad); y redactar la ficha y este README.

- **Ningún número sale de un modelo generativo.** Todas las cifras de este documento se leyeron de las salidas del
  código en `resultados/` y del cuaderno ejecutado.
- **Referencias:** sólo hay documentos de INEGI y materiales del repositorio del curso, y el asistente los abrió y
  leyó. No se cita bibliografía académica.
- **Decisiones del equipo:** reducir el alcance a mujeres, usar el estilo de código del profesor y no usar factores
  de expansión en los modelos.
- **Decisiones econométricas** (logit y probit, AME y no MEM, errores agrupados por UPM, las tres especificaciones,
  la estrategia descriptiva): las propuso el asistente y deben ser entendidas y defendidas por el equipo. Cada
  integrante debe poder explicar cada línea del código y de la interpretación.

Lista de verificación de `05_Reproducibilidad/lista_de_verificacion.md`: **recorrida y adjunta** en
[`LISTA_VERIFICACION.md`](LISTA_VERIFICACION.md).

## Contribuciones

| Integrante | Qué hizo |
|---|---|
| Rojas Irineo Alejandro | **Datos.** `extraer_columnas.py`, `enoe.py` y la parte 1 del cuaderno: contraste de los códigos con los datos, conteo de niños por hogar y sus identidades, verificación V1 contra el boletín de INEGI y descriptivos. Escribe «Datos» y «Limitaciones». |
| Guzmán Alvarez Michelle | **Estimación e interpretación.** Parte 2 del cuaderno: logit y probit, AME, comparación logit/probit, AME contra MEM, probabilidad predicha y robustez. Escribe «Modelo y estimador» y «Resultados principales». |
| López Morales Ricardo Enrique | **Identificación, verificación y reproducibilidad.** Parte 3 del cuaderno (verificaciones V2 y V3), `requirements.txt`, prueba de copia limpia, lista de verificación y entrega. Escribe «Estrategia de identificación», «Verificación» y «Cómo reproducir». |
| Los tres | Redactar la ficha (incluidos los signos esperados), revisar el código de los otros dos y poder explicar cada línea del proyecto. |

**Cómo leer esta tabla.** El código y el primer borrador de los textos se generaron con asistencia de IA (ver la
declaración). Lo que se asigna es la **responsabilidad de revisar, ejecutar, entender y defender** cada parte, y de
corregir el texto de las secciones indicadas. La tabla debe coincidir con lo que cada integrante realmente hizo; si el
reparto cambia, se corrige aquí antes de entregar.

## Limitaciones

- Descriptivo: sin identificación causal (ver arriba). Una sola sección transversal.
- **Sin factor de expansión en los modelos.** Los resultados describen a las mujeres de la muestra, no a la población
  de mujeres de México. La variante con pesos da AME de signo y orden de magnitud parecidos para los niños pequeños
  (−5.2 pp frente a −5.6), pero no se calcularon intervalos con pesos.
- `hijos_nv` incluye hijos adultos y los que no viven con la mujer, así que no mide la carga de cuidado.
- Los niños del hogar pueden no ser hijos de la mujer.
- Los conteos entran con efecto lineal; el indicador «algún niño menor de 6» da −7.0 pp, mayor que el efecto por niño.
- Los códigos de `c_res` y `e_con` y la clasificación de `t_loc_tri` se contrastaron con los datos, no con el
  diccionario de INEGI.
- Participar es estar ocupada o buscar empleo: no distingue horas, tipo de empleo ni informalidad.

## Referencias

Todas abiertas y leídas.

- INEGI (2026). *Encuesta Nacional de Ocupación y Empleo (ENOE), población de 15 años y más de edad. Cifras durante
  el tercer trimestre de 2026*. Boletín de prensa, 25 de noviembre de 2026.
  https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/enoe/enoe2026_11.pdf
- INEGI (2026). *ENOE, población de 15 años y más de edad: microdatos, 3.er trimestre de 2026*.
  https://www.inegi.org.mx/programas/enoe/15ymas/
- Benjov (2026). *Econometria-I-2026* (repositorio del curso): `Clase_05_EleccionBinaria`,
  `Clase_15_CodigoAsistidoPorIA/01`, `/04` y `/05`, `Proyecto_Final`. https://github.com/benjov/Econometria-I-2026
