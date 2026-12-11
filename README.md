# Niños pequeños en el hogar y participación laboral de mujeres y hombres en México

**Econometría I — Facultad de Ciencias, UNAM · Semestre 2027-I**

**Equipo:** Rojas Irineo Alejandro, Guzmán Alvarez Michelle, López Morales Ricardo Enrique

Los archivos del proyecto: [`FICHA_ESPECIFICACION.md`](FICHA_ESPECIFICACION.md) (escrita antes de estimar),
[`LISTA_VERIFICACION.md`](LISTA_VERIFICACION.md) (lista de reproducibilidad recorrida), `codigo/` y `resultados/`.

---

## Pregunta empírica

> En México, en el tercer trimestre de 2026, entre las personas de 25 a 54 años: ¿en cuántos puntos
> porcentuales cambia la probabilidad de participar en el mercado laboral (estar ocupado o buscar
> empleo) cuando hay niños menores de 6 años en el hogar, y es esa diferencia distinta para mujeres
> que para hombres? Pregunta secundaria de estimación: ¿cambian los efectos marginales promedio (AME)
> si el modelo es logit o probit?

El trabajo es **descriptivo**. Mide asociaciones condicionales y no el efecto causal de tener hijos (ver «Estrategia de identificación»).

## Datos
        
| | |
|---|---|
| Fuente | INEGI, Encuesta Nacional de Ocupación y Empleo (ENOE), población de 15 años y más, microdatos del 3.er trimestre de 2026, tabla `SDEMT` (https://www.inegi.org.mx/programas/enoe/15ymas/) |
| Archivo | `datos/enoe_sdemt_2026t3_columnas.csv.gz`: sólo las 21 columnas que se usan de la tabla completa (412,008 filas). SHA-256: `a465d6c4cac5888b62fbd9a04360d2966e2ac80c5ba01bf5833cb936e9047620` |
| Unidad de observación | Persona residente de un hogar |
| N | 412,008 filas en la tabla; 402,096 residentes con entrevista completa; 166,467 personas de 25 a 54 años activas o no activas; **165,958 en el modelo** (88,168 mujeres y 77,790 hombres; 21,036 UPM). Se descartan 509 por faltantes en escolaridad (488) o estado conyugal (24), con traslape (`resultados/muestra_faltantes.csv`) |
| Periodo | julio a septiembre de 2026 |

INEGI bloquea las descargas por script, así que el archivo completo no se versiona ni se descarga con
código. `codigo/extraer_columnas.py` regenera el archivo de `datos/` a partir del ZIP de INEGI (paso
opcional; ver «Cómo reproducir»).

| Variable | Definición | Unidades |
|---|---|---|
| `participa` (dependiente) | 1 si `clase1 == 1` (población económicamente activa); 0 si `clase1 == 2` | 0/1 |
| `mujer` | 1 si `sex == 2` | 0/1 |
| `edad`, `edad2` | `eda`; `eda² / 100` | años |
| `escolaridad` | `anios_esc` (99, «no especificado», es faltante) | años de estudio |
| `casado`, `union_libre`, `sep_div_viudo` | `e_con` = 5; 1; 2, 3 o 4. Referencia: soltero(a) (`e_con` = 6). `e_con` = 9 es faltante | 0/1 |
| `rural` | 1 si `t_loc_tri == 4` (localidad de menos de 2,500 habitantes) | 0/1 |
| `entidad` | 32 entidades, efectos fijos (31 indicadoras; referencia: la de menor clave) | |
| `nino1`, `nino2mas` | el hogar tiene exactamente 1, o 2 o más, niños menores de 6 años. Referencia: ninguno | 0/1 |
| `esc611` | el hogar tiene al menos 1 niño de 6 a 11 años | 0/1 |

### Los niños del hogar: cómo se construyen y qué miden

`n_hij` (hijos nacidos vivos) existe sólo para mujeres (en los 192,919 hombres está vacía), así que no sirve para comparar sexos.
Se usa una medida del **hogar**, idéntica para ambos:

1. Llave de hogar: `cd_a, cve_ent, con, v_sel, n_pro_viv, n_hog, h_mud`. **`n_pro_viv` es indispensable**: sin ella hay
   15,720 filas distintas con la misma llave y el mismo número de renglón; con ella no hay ninguna.
2. Se cuentan, por hogar, las personas residentes con `eda < 6` y, aparte, con `6 <= eda <= 11`, y el conteo se asigna a todos los miembros.
   Un hombre de 35 años que vive con dos niños de 3 y 5 años recibe el mismo valor que su pareja.
3. Se codifica con indicadoras (`nino1`, `nino2mas`) para no imponer que el segundo niño pese igual que el primero.
4. Identidades que el código exige (`enoe.comprobar_hogares`): 125,044 hogares = 125,044 jefes (`par_c == 101`), un jefe por hogar,
   llave única y suma de niños por hogar igual al número de niños (24,618 de 0 a 5 años; 36,019 de 6 a 11).

**Qué mide:** la presencia de niños pequeños en el hogar, **no** la maternidad ni la paternidad de la persona. Puede ser un nieto, un sobrino o el hijo
de otro adulto del hogar. Tampoco se mide quién más puede cuidarlos. El texto dice «niños en el hogar» y no «hijos».

### Códigos verificados contra los datos

No se pudo abrir el diccionario de INEGI desde el entorno de trabajo, así que los códigos se contrastaron con los datos (cuaderno 01):
`c_res == 2` son personas que ya no residen (sus 9,188 filas tienen sexo, edad y parentesco vacíos; las demás no), `e_con` = 6 tiene la edad media más baja (29.0) y 4 la más alta (70.1),
y `t_loc_tri` pesa 48.6, 15.3, 14.8 y 21.3 % de la población en sus cuatro categorías.
`ur` no se usa: no coincide con el tamaño de localidad (7,419 personas de localidades de menos de 2,500 habitantes tienen `ur == 1`). Ver `FICHA_ESPECIFICACION.md`, sección 8.

## Modelo y estimador

Para cada sexo, con `x` los regresores de la tabla: `P(participa = 1 | x) = F(x'β)`, con `F` logística (logit) o normal (probit).

- **Estimador:** máxima verosimilitud ponderada con el factor de expansión `fac_tri` (normalizado a media 1), con todos los regresores interactuados con sexo en un solo GLM.
  Equivale a un modelo por sexo y da una covarianza conjunta para probar diferencias entre sexos.
- **Por qué logit/probit y no un modelo lineal de probabilidad:** la dependiente es binaria y la probabilidad ajustada llega a 0.996 en hombres; un modelo lineal puede salirse de [0, 1] y es heterocedástico por construcción.
- **Errores estándar: agrupados por `upm`** (unidad primaria de muestreo, 21,036 grupos): es el nivel al que se selecciona la muestra y dentro del cual hay correlación. Estimador sandwich propio, con hessiano observado y corrección G/(G−1),
  porque `statsmodels` advierte que su covarianza agrupada no está plenamente soportada con `freq_weights`. Se contrasta con `statsmodels` (verificación V2).
  En un logit sin pesos, el error agrupado fue entre 1.00 y 1.22 veces el clásico: casi igual en las variables de niños (1.00 a 1.03) y mayor en las que varían entre conglomerados (`rural` en mujeres, 1.22; escolaridad, 1.08 a 1.09; `resultados/ee_clasico_robusto_agrupado.csv`).
- **Efecto marginal: AME ponderado**, en puntos porcentuales. Continuas (`edad`, que incluye `edad2`, y `escolaridad`): derivada promediada.
  Discretas: cambio promedio de la probabilidad al pasar de la categoría de referencia a la categoría, con las demás indicadoras del grupo en cero (definición de `Clase_05`).
  No se usa el efecto en la media (MEM): evalúa en una persona que no existe, con 0.2 de «niño pequeño en el hogar» y 0.4 de «casada» (medias de `resultados/descriptivo_medias.csv`). En un logit sin pesos el MEM difirió del AME entre 11 y 18 %
  (en valor absoluto, 11 a 15 % mayor en mujeres y 16 a 18 % menor en hombres; `resultados/ame_vs_mem.csv`).
  Errores estándar de los AME por método delta con la covarianza agrupada; el jacobiano es numérico.
- **Diferencia entre sexos:** AME(mujer) − AME(hombre), con su error por método delta sobre la covarianza conjunta.

## Estrategia de identificación

**El trabajo es descriptivo y no identifica un efecto causal.** Lo que se estima es la diferencia en la probabilidad de participar entre personas de la misma edad,
escolaridad, estado conyugal, tipo de localidad y entidad, que sólo difieren en los niños pequeños del hogar. La lectura causal («tener un hijo reduce la participación») requeriría que, condicional en esas variables, la presencia de niños
fuera independiente de las preferencias laborales no observadas. No se sostiene:

- **Decisión conjunta:** quienes planean trabajar pueden posponer o adelantar los hijos. Esto sesgaría la asociación en una dirección desconocida.
- **Variables omitidas:** ingreso de la pareja y del hogar, acceso a guarderías, redes familiares y tipo de empleo disponible no están en el modelo.
- **Medición:** son niños del hogar, no hijos de la persona; en hogares extensos la persona que cuida puede ser otra.
- **Una sola sección transversal:** sin variación en el tiempo que permita controlar heterogeneidad no observada.

Evidencia que se ofrece, y su alcance: (i) la asociación es estable entre logit y probit, con y sin pesos y en 25 a 44 años (ver «Resultados»);
(ii) los hombres, que comparten los mismos niños en el hogar, no muestran la asociación de las mujeres, lo cual es incompatible con que la variable capture sólo el tamaño o la riqueza del hogar. Ni (i) ni (ii)
identifican un efecto causal. Por eso el texto habla de «asociación», «diferencia de probabilidad» y «hogares con niños», no de efecto.

**Signos esperados.** Se anotaron antes de estimar (`FICHA_ESPECIFICACION.md`, sección 6) y se comparan en `resultados/signos_esperados_vs_estimados.csv`: **coinciden 15 de 16**.
Falla `esc611` en hombres: se esperaba cercano a cero y salió **+1.0 pp (IC 95 %: 0.3 a 1.7)**.
El cambio de `urbano` a `rural` se decidió después de ver una primera corrida; el motivo fue la validez de la definición (ver arriba) y queda declarado en la ficha.

## Resultados principales

Todas las cifras son AME del logit ponderado, en puntos porcentuales de probabilidad, con IC al 95 % entre paréntesis. Controles: edad y su cuadrado, escolaridad, estado conyugal,
localidad rural, niños de 6 a 11 años y entidad. Cuadros completos en `resultados/ame_por_sexo.csv` y `resultados/ame_diferencia_mujer_menos_hombre.csv`.
Contexto descriptivo: la tasa de participación ponderada de 25 a 54 años es 61.1 % en mujeres y 92.9 % en hombres (figura 1).

**1. En las mujeres, vivir con niños pequeños se asocia con una menor probabilidad de participar.**
Frente a un hogar sin niños menores de 6 años, con uno la probabilidad es **4.8 pp menor (−6.0 a −3.5)** y con dos o más **11.6 pp menor (−14.1 a −9.2)**,
a igual edad, escolaridad, estado conyugal, localidad y entidad. La participación bruta baja de 64 % (sin niños) a 53 % (uno) y 43 % (dos o más).
Es una diferencia entre grupos comparables en lo observado, no lo que le pasaría a una mujer concreta si tuviera un hijo.

**2. En los hombres la asociación es cercana a cero, así que la diferencia entre sexos es grande.**
Para ellos, uno o más niños: **+0.8 pp (−0.1 a +1.8)** con uno y **−0.3 pp (−2.0 a +1.5)** con dos o más; ambos incluyen al cero.
Mujer menos hombre: **−5.6 pp (−7.2 a −4.1)** con un niño y **−11.4 pp (−14.2 a −8.5)** con dos o más.
Los hombres tienen una participación de 93 %, así que casi no hay margen para que suba.
El resultado de los hombres **depende de los pesos**: sin ellos, la asociación sale positiva (+1.2 pp con uno, IC 0.6 a 1.7; +1.2 pp con dos o más, IC 0.2 a 2.2).
La lectura sólida es «cero o ligeramente positiva, a lo más de unos 1.2 pp», no un número puntual.

**3. Logit y probit dan los mismos AME: el modelo no cambia la conclusión.**
La mayor diferencia de AME entre ambos es **0.14 pp** (casado en mujeres). Medida en errores estándar, la mayor es 0.60 (escolaridad en hombres: 0.02 pp) y en el resto es menor (`resultados/ame_logit_vs_probit.csv`);
con probit, las diferencias mujer menos hombre son −5.7 pp (un niño) y −11.5 pp (dos o más). Los **coeficientes** sí cambian por la escala: el logit es 1.66 veces el probit en mujeres (mediana; 1.64 a 1.72) y **2.01 veces en hombres (1.92 a 2.34)**,
por encima del 1.6 a 1.8 que se esperaba. Es compatible con que en los hombres la participación (93 %) está en la cola, donde la logística y la normal más se diferencian, pero no se probó.
Los AME son comparables entre modelos; los coeficientes no.

Otros hallazgos, con la misma salvedad descriptiva. **Estado conyugal:** casada, −25.5 pp (−26.9 a −24.1) frente a soltera, y casado, +10.0 pp (+9.0 a +11.1) frente a soltero.
**Escolaridad:** un año más se asocia con +2.0 pp (1.9 a 2.1) en mujeres y +0.6 pp (0.5 a 0.7) en hombres.
**Edad:** en las mujeres, el término cuadrático de la edad del logit tiene su máximo a los 40.4 años (37.3 en hombres, donde el efecto de la edad es casi plano).

![Participación por sexo y niños en el hogar](resultados/fig1_participacion_por_ninos.png)
![AME de logit y probit](resultados/fig2_ame_logit_probit.png)

### Robustez (`resultados/robustez_ame.csv`, `fig4_robustez_mujeres.png`)

| Variante | Mujeres, 1 niño | Mujeres, 2 o más | Hombres, 1 niño | Hombres, 2 o más |
|---|---|---|---|---|
| Principal (ponderada, 25 a 54) | −4.8 (−6.0, −3.5) | −11.6 (−14.1, −9.2) | +0.8 (−0.1, +1.8) | −0.3 (−2.0, +1.5) |
| Sin pesos | −5.9 (−6.7, −5.1) | −11.4 (−13.0, −9.8) | +1.2 (+0.6, +1.7) | +1.2 (+0.2, +2.2) |
| 25 a 44 años | −5.5 (−7.0, −4.1) | −13.2 (−15.8, −10.7) | +0.6 (−0.5, +1.7) | −0.7 (−2.7, +1.2) |

- **Niños como cuenta lineal (tope 3):** −5.0 pp por niño en mujeres (−5.8 a −4.1) y +0.3 en hombres (−0.4 a +1.0).
- **Hijos nacidos vivos (`n_hij`, sólo mujeres, 88,167 observaciones):** un hijo más se asocia con **−0.2 pp (−0.6 a +0.2)**, es decir, nada. Esta variante **no confirma el resultado principal**:
  una vez que se controla por edad, estado conyugal y niños de 6 a 11 años, lo que se asocia con la participación es **la presencia de niños pequeños en el hogar y no el número de hijos que una mujer ha tenido**.
  Es consistente con que la edad de los hijos importa más que su número, pero no se probó y no se explora más aquí.
- Las diferencias entre ponderado y sin pesos (por ejemplo, −4.8 contra −5.9 en mujeres con un niño) son de 1 a 2 errores estándar: hay algo de heterogeneidad entre estratos del diseño que no se modela.

## Verificación

Se hicieron las tres clases de verificación de `Clase_15/04_Verificar_resultados`. Todas pasan y el cuaderno `03_verificacion.ipynb` falla si alguna no lo hace (`resultados/verificaciones.csv`).

**V1. Número publicado.** La tasa de participación y la PEA que salen de los microdatos coinciden con el boletín de INEGI del 25 de noviembre de 2026 (tolerancia: el redondeo de la cifra publicada, ±0.05):

| | Tasa calculada | Tasa publicada | PEA calculada (millones) | PEA publicada (millones) |
|---|---|---|---|---|
| Total | 59.032 | 59.0 | 61.963 | 62.0 |
| Mujeres | 45.929 | 45.9 | 25.633 | 25.6 |
| Hombres | 73.910 | 73.9 | 36.329 | 36.3 |

Con la edad topada en 97 la PEA total sale 61.94 y queda fuera del redondeo; con «98 y más» incluido, como lo hace INEGI, sale 61.96. Se declara en la ficha.

**V2. Dos implementaciones independientes** (`resultados/verif_ame_tres_vias.csv`):
- coeficientes: máxima verosimilitud a mano (scoring de Fisher en `numpy`) contra el GLM de `statsmodels`, diferencia máxima **6.9e−10** (logit y probit, ambos sexos);
- errores estándar agrupados contra `statsmodels` (`Logit`/`Probit` sin pesos y GLM ponderado): coinciden una vez que se toma en cuenta su corrección de muestra pequeña (N−1)/(N−k) (razón de errores = 1 con desviación máxima de **9.2e−7**);
- AME propio contra `get_margeff` (variables continuas y dicotómicas independientes; **1.1e−15**), contra `predict` sobre datos modificados (categorías excluyentes; **5.6e−17**) y contra una derivada numérica para `edad` (**1.9e−13**).
Las diferencias son tan chicas porque el cálculo es el mismo objeto matemático por vías distintas de código, no por casualidad.

**V3. Identidades:** score ponderado igual a cero en todos los regresores (máx. 7.6e−10); en el logit, tasa ponderada predicha igual a la observada (5.7e−15);
probabilidades ajustadas en (0.063, 0.996); matriz de regresores de rango completo (42 de 42, número de condición 1,595); y las identidades de hogares (arriba).

## Cómo reproducir

```bash
git clone https://github.com/alejandro0109005-gif/Econometr-a-Proyecto.git
cd Econometr-a-Proyecto
python -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
python codigo/ejecutar_cuadernos.py
```

`ejecutar_cuadernos.py` ejecuta, en este orden y de principio a fin (equivale a *Restart & Run All*):

1. `codigo/01_datos_y_construccion.ipynb`: contrasta códigos, construye los niños del hogar, verifica contra el boletín de INEGI (V1), arma la muestra y los descriptivos.
2. `codigo/02_estimacion.ipynb`: logit y probit, AME, diferencias por sexo, comparación logit/probit, signos esperados, nivel de los errores estándar, AME contra MEM, robustez.
3. `codigo/03_verificacion.ipynb`: V2 y V3. Falla si alguna no pasa.

Los módulos son `codigo/enoe.py` (datos y variables) y `codigo/modelos.py` (estimación, AME, MV a mano). Los cuadros y figuras se escriben en `resultados/`.

**Paso opcional:** `python codigo/extraer_columnas.py` regenera `datos/enoe_sdemt_2026t3_columnas.csv.gz` desde el ZIP completo de INEGI, que debe bajarse a mano de
https://www.inegi.org.mx/programas/enoe/15ymas/ (Microdatos, 2026, trimestre 3, CSV) y guardarse como `datos/crudo/enoe_2026_trim3_csv.zip`.
No hace falta para reproducir los resultados.

**Entorno:** Python 3.12.13, versiones exactas en `requirements.txt`. **Semilla:** no hay aleatoriedad en el proyecto, así que no se necesita.
**Tiempo de ejecución:** unos 3 minutos (3 min 14 s medidos en una copia limpia con entorno nuevo). **Prueba de copia limpia:** se copió el repositorio sin `.venv` ni `resultados/`, se creó un entorno nuevo con `requirements.txt`
y se corrió `ejecutar_cuadernos.py`: los 22 archivos de `resultados/` salieron idénticos byte a byte a los del repositorio.

## Declaración del uso de inteligencia artificial

Se usó un asistente de IA (Kiro) para: buscar y leer la guía, la rúbrica y los materiales del curso y el boletín de INEGI; escribir el código (`codigo/*.py` y los cuadernos); depurarlo (por ejemplo, detectó que la llave de hogar sin `n_pro_viv`
junta hogares distintos, y que `ur` no coincide con el tamaño de localidad); y redactar la ficha y este README.

- **Ningún número sale de un modelo generativo.** Todas las cifras de este documento se leyeron de las salidas del código en `resultados/` y de los cuadernos ejecutados.
- **Referencias:** sólo hay documentos de INEGI y materiales del repositorio del curso, y el asistente los abrió y leyó. No se cita bibliografía académica.
- **Decisiones econométricas** (elegir logit y probit, AME y no MEM, errores agrupados por UPM, la medida de niños del hogar, la estrategia descriptiva): las propuso el asistente y deben ser entendidas y defendidas por el equipo.
  Cada integrante debe poder explicar cada línea del código y de la interpretación.

Lista de verificación de `05_Reproducibilidad/lista_de_verificacion.md`: **recorrida y adjunta** en [`LISTA_VERIFICACION.md`](LISTA_VERIFICACION.md).

## Contribuciones

| Integrante | Qué hizo |
|---|---|
| Rojas Irineo Alejandro | **Datos y construcción de variables.** Descarga y extracción de la ENOE (`extraer_columnas.py`), construcción de los niños del hogar y sus identidades (`enoe.py`, cuaderno 01), contraste de los códigos con los datos, verificación V1 contra el boletín de INEGI, descriptivos y figura 1. Escribe las secciones «Datos» y «Limitaciones». |
| Guzmán Alvarez Michelle | **Estimación e interpretación.** Logit y probit ponderados, errores agrupados y AME por método delta (`modelos.py`, cuaderno 02), comparación logit/probit, AME contra MEM, signos esperados y robustez. Escribe «Modelo y estimador» y «Resultados principales», con la traducción de coeficientes a puntos porcentuales. |
| López Morales Ricardo Enrique | **Identificación, verificación y reproducibilidad.** Verificaciones V2 y V3 (cuaderno 03), prueba de copia limpia, `requirements.txt`, lista de verificación y entrega. Escribe «Estrategia de identificación», «Verificación» y «Cómo reproducir». |
| Los tres | Redactar la ficha de especificación (sección 6, signos esperados, antes de estimar), revisar el código de los otros dos, y poder explicar cada línea del proyecto. |

**Cómo leer esta tabla.** El código y el primer borrador de los textos se generaron con asistencia de IA (ver la declaración arriba). Lo que se asigna aquí es la **responsabilidad de revisar, ejecutar, entender y defender** cada parte, y de corregir el texto de las secciones indicadas. Esta tabla se repartió por tamaño de trabajo comparable (cada parte incluye código, una verificación y secciones del README) y debe coincidir con lo que cada integrante realmente hizo. Si el reparto cambia, se corrige aquí antes de entregar.

## Limitaciones

- Descriptivo: sin identificación causal (ver arriba). Una sola sección transversal.
- Los niños del hogar no son los hijos de la persona. `n_hij` es otra variable y no reproduce el resultado.
- Los códigos de `c_res` y `e_con` y la clasificación de `t_loc_tri` se contrastaron con los datos, no con el diccionario de INEGI.
- Participación es ocupación o búsqueda de empleo: no distingue horas, tipo de empleo ni informalidad.
- El resultado de los hombres depende de los pesos; los intervalos usan agrupamiento por UPM y no modelan la estratificación del diseño.

## Referencias

Todas abiertas y leídas.

- INEGI (2026). *Encuesta Nacional de Ocupación y Empleo (ENOE), población de 15 años y más de edad. Cifras durante el tercer trimestre de 2026*. Boletín de prensa, 25 de noviembre de 2026.
  https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/enoe/enoe2026_11.pdf
- INEGI (2026). *ENOE, población de 15 años y más de edad: microdatos, 3.er trimestre de 2026*. https://www.inegi.org.mx/programas/enoe/15ymas/
- Benjov (2026). *Econometria-I-2026* (repositorio del curso): `Clase_05_EleccionBinaria`, `Clase_15_CodigoAsistidoPorIA/01`, `/04` y `/05`, `Proyecto_Final`. https://github.com/benjov/Econometria-I-2026
