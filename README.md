# ¿Hijos o niños pequeños? Participación laboral de las mujeres en México

**Econometría I, Facultad de Ciencias, UNAM. Semestre 2027-I**

**Equipo:** Rojas Irineo Alejandro, Guzmán Alvarez Michelle, López Morales Ricardo Enrique

## Pregunta

Entre las mujeres de 25 a 54 años en México, ¿qué se relaciona más con la probabilidad de participar en el mercado
laboral (trabajar o buscar trabajo): el número de hijos que han tenido o el número de niños pequeños que viven en su hogar?

El trabajo es **descriptivo**: mide relaciones entre variables, no el efecto causal de tener hijos.

## Datos

| | |
|---|---|
| Fuente | Encuesta Nacional de Ocupación y Empleo (ENOE) del Instituto Nacional de Estadística y Geografía (INEGI), tercer trimestre de 2026, tabla sociodemográfica. https://www.inegi.org.mx/programas/enoe/15ymas/ |
| Archivo | `datos/enoe_sdemt_2026t3_columnas.csv.gz` (sólo las columnas que se usan) |
| Unidad de observación | Mujer de 25 a 54 años |
| Periodo | Tercer trimestre de 2026 (julio a septiembre) |
| N | 88,410 mujeres; se quitan 243 con datos faltantes (230 en escolaridad, 14 en estado conyugal y 2 en hijos; algunas mujeres tienen más de uno). Quedan **88,167** |

| Variable | Qué es | Unidades |
|---|---|---|
| `participa` | 1 si trabaja o busca trabajo; 0 si no (variable que se explica) | 0 o 1 |
| `hijos_nv` | hijos nacidos vivos: todos los que ha tenido, de cualquier edad, vivan o no con ella | número de hijos |
| `ninos_0_5`, `ninos_6_11` | niños menores de 6 años y de 6 a 11 años que viven en su hogar (hijos, nietos, sobrinos) | número de niños |
| `edad`, `edad2` | edad y edad al cuadrado entre 100 | años; años² / 100 |
| `escolaridad` | años de escolaridad | años |
| `casada`, `union_libre`, `sep_div_viuda` | estado conyugal; se compara contra soltera | 0 o 1 |
| `rural` | 1 si vive en una localidad de menos de 2,500 habitantes | 0 o 1 |

Los niños de cada hogar se cuentan con todas las personas que viven en él. Se comprueba que cada uno de los 125,044 hogares
tenga exactamente un jefe o jefa, lo que confirma que los hogares quedaron bien identificados.

## Modelo

Logit y probit de `participa` sobre todas las variables de la tabla, estimados con `statsmodels` por máxima verosimilitud.

$$P(\text{participa}_i = 1 \mid x_i) = F(x_i'\beta), \qquad x_i'\beta = \beta_0 + \beta_1\,\text{hijos\_nv}_i + \beta_2\,\text{ninos\_0\_5}_i + \beta_3\,\text{ninos\_6\_11}_i + \beta_4\,\text{edad}_i + \beta_5\,\text{edad2}_i + \beta_6\,\text{escolaridad}_i + \beta_7\,\text{casada}_i + \beta_8\,\text{union\_libre}_i + \beta_9\,\text{sep\_div\_viuda}_i + \beta_{10}\,\text{rural}_i$$

donde $F$ es la función logística en el logit, $F(z) = e^z/(1+e^z)$, y la función de distribución normal estándar en el
probit, $F(z) = \Phi(z)$. El efecto marginal de una variable continua es $\partial P/\partial x_j = f(x_i'\beta)\,\beta_j$,
con $f$ la derivada de $F$; en una variable 0/1 es el cambio en $P$ al pasar de 0 a 1.

- **Por qué logit y probit y no mínimos cuadrados:** la variable que se explica sólo vale 0 o 1. La alternativa obvia
  es una regresión lineal por mínimos cuadrados (modelo lineal de probabilidad). La estimamos también: sus efectos son
  parecidos, pero predice 240 «probabilidades» fuera del rango de 0 a 1 (la más alta, 1.08). Logit y probit siempre
  quedan entre 0 y 1 (aquí, entre 0.07 y 0.94).
- **Errores estándar agrupados por unidad primaria de muestreo** (las zonas que sortea la encuesta): las mujeres de una
  misma zona se parecen entre sí. Con el agrupamiento los errores son hasta 29 % mayores que los clásicos (en `rural`).
- **Colinealidad:** el factor de inflación de la varianza de las variables de hijos y niños está entre 1.18 y 1.84, así
  que pueden ir juntas en el modelo; sólo `edad` y `edad2` salen altos (109 y 108), lo cual es esperable porque una se
  calcula a partir de la otra (sección 2.1 del cuaderno).
- **Lo que se reporta:** el **efecto marginal promedio**, es decir, cuánto cambia la probabilidad de participar, en puntos
  porcentuales, si una variable sube una unidad, promediado sobre todas las mujeres. No se usa el efecto en la media,
  que se calcula para una mujer imaginaria con el promedio de todo y aquí sale entre 11.5 % y 11.6 % más grande. Se usa el término técnico «efecto marginal», pero en este
  trabajo describe una relación, no un efecto causal.
- **Pruebas de hipótesis** (pruebas de Wald, con `t_test` y `f_test`): si un hijo nacido vivo y un niño pequeño pesan
  igual, si un niño menor de 6 y uno de 6 a 11 pesan igual, y si las tres variables de hijos son conjuntamente cero.

## Identificación

**Supuesto que haría falta para una lectura causal:** entre mujeres con la misma edad, tipo de localidad y número de
hijos nacidos vivos, el número de niños pequeños del hogar no está relacionado con ninguna otra cosa que también afecte
su participación. Además, no habría que controlar por variables que sean consecuencia de vivir con niños pequeños.

**Por qué no se cumple: el DAG** (figura 4 y sección 2.11 del cuaderno, con la notación de las notas del curso).
Las rutas entre los niños pequeños y la participación son:

- **por las características previas** (edad, rural): **cerrada**, porque el modelo controla por ellas (la entidad se
  cierra en la variante con efectos fijos);
- **por los hijos nacidos vivos**: **cerrada**, porque también están en el modelo;
- **por variables no observadas** (planes laborales, preferencias sobre tener hijos, ingreso de la pareja): **abierta**,
  porque no están en los datos. Aquí entra también la decisión al revés: quien planea trabajar puede tener menos hijos; en
  un DAG eso se representa con esa causa común previa y no con una flecha de regreso;
- **por la estructura del hogar** (los niños del hogar incluyen nietos y sobrinos, y un hogar extendido cambia cuántos
  niños hay y quién ayuda a cuidarlos): **abierta**, porque tampoco está en el modelo;
- **por el estado conyugal y la escolaridad**: no es una ruta trasera sino una ruta indirecta (niños → estado conyugal o
  escolaridad → participa). Si son en parte consecuencia de vivir con niños pequeños, controlar por ellos tiene dos
  costos: quita la parte de la relación que pasa por ellos y, como también dependen de variables no observadas
  (niños → C ← U), son un **colisionador**: controlar por ellos abre la ruta niños → C ← U → participa, que no es causal
  (notas, sección 1.9.1). El sesgo puede ir en cualquier dirección. Por eso se prueba sin ellos (sin estado conyugal:
  −7.05 puntos; sin escolaridad: −5.71).

Como quedan rutas traseras abiertas, la relación no se puede leer como causal.

**Los hijos nacidos vivos no se pueden interpretar.** Según el DAG, para ellos los niños del hogar son un **mediador**
(hijos → niños → participa): sin los niños en el modelo, el coeficiente de los hijos incluye esa ruta y es negativo; con
ellos queda sólo lo que no pasa por los niños. Un cambio de signo es esperable aunque no haya sesgo, porque se miden dos
cosas distintas. Los niños también pueden ser un **colisionador** (hijos → niños ← no observados): controlar por ellos
puede abrir una ruta no causal, aunque con estos datos no se puede separar de la mediación. El estado conyugal y la
escolaridad pueden ser consecuencia de tener hijos (hijos → estado conyugal o escolaridad → participa), así que controlar
por ellos también quita parte de la relación. Por eso su coeficiente cambia de signo según lo que se controle.

**Evidencia que sí se ofrece:** la relación con los niños pequeños es estable. Un niño menor de 6 años se asocia con
−5.61 puntos en el modelo principal, −5.56 al comparar sólo mujeres de la misma entidad (efectos fijos de entidad), −6.49
con mujeres de 25 a 44 años, −7.05 sin estado conyugal, −5.71 sin escolaridad y −5.90 con mínimos cuadrados: siempre
negativo y de tamaño parecido. Eso indica que el resultado no se debe a la forma del modelo, a diferencias entre entidades
ni a cómo se trate el estado conyugal o la escolaridad, pero no resuelve el problema de las variables no observadas.
Por eso el trabajo es descriptivo y el texto habla de «relación», no de «efecto de tener hijos».

## Resultados

Diferencia asociada en la probabilidad de participar (efecto marginal promedio del logit), en puntos porcentuales, con su
intervalo de confianza al 95 %:

| Variable | Logit | Probit |
|---|---|---|
| Un niño menor de 6 años más en el hogar | **−5.61** (−6.20 a −5.02) | −5.60 |
| Un niño de 6 a 11 años más en el hogar | **−2.72** (−3.21 a −2.24) | −2.71 |
| Un hijo nacido vivo más | **+0.30** (+0.02 a +0.59) | +0.31 |
| Un año más de escolaridad | +2.17 (+2.08 a +2.26) | +2.16 |
| Vivir en localidad rural | −8.74 (−9.84 a −7.65) | −8.83 |

1. **Los niños pequeños del hogar son lo que se relaciona de forma clara con participar.** Cada niño menor de 6 años se
   asocia con 5.6 puntos porcentuales menos de probabilidad de participar (intervalo de 5.0 a 6.2). La probabilidad
   predicha es 64.8 % para mujeres sin niños pequeños, 59.1 % con uno, 53.2 % con dos y 47.2 % con tres (figura 2; el caso de
   tres es una extrapolación, porque sólo 393 mujeres viven con tres o más). Un niño de 6 a 11 años pesa la mitad (−2.7),
   y la prueba de que pesan igual se rechaza (p-value menor que 0.001). El resultado se mantiene en todas las variantes,
   entre −5.6 y −7.0 puntos.
2. **La relación de los hijos nacidos vivos no es estable.** Solos, cada hijo se asocia con 0.78 puntos menos (−1.05 a
   −0.52). Con los niños del hogar en el modelo, el coeficiente pasa a +0.30 (figura 3); sin estado conyugal, a −1.46; sin
   escolaridad, a −1.84. Su signo depende de qué variables se incluyan, y el DAG explica por qué (sección «Identificación»).
   Aun en la comparación más favorable para los hijos (sin los niños del hogar en el modelo y midiendo por desviación
   estándar), un niño menor de 6 años pesa unas tres veces más: −3.1 contra −1.1 puntos.
   Con estos datos no se puede decir cuánto se relaciona el número de hijos nacidos vivos con la participación. Esperábamos
   un signo negativo en el modelo principal, así que tampoco coincide con lo esperado.
3. **Logit y probit dan lo mismo; mínimos cuadrados, casi lo mismo.** En las variables del cuadro, los efectos de logit y
   probit difieren a lo más en 0.08 puntos porcentuales y sus probabilidades predichas son casi idénticas. Los de mínimos cuadrados difieren hasta 0.69 puntos (en `rural`); para los niños pequeños da −5.90 (intervalo de −6.52 a −5.27), pero predice probabilidades
   imposibles (sección «Modelo»). Los coeficientes de logit y probit sí difieren entre sí, porque las dos curvas tienen
   distinta escala.

![Figura 1](resultados/fig1_participacion.png)
![Figura 2](resultados/fig2_probabilidad_predicha.png)
![Figura 3](resultados/fig3_efecto_hijos.png)
![Figura 4](resultados/fig4_dag.png)

- **Figura 1:** tasa de participación según hijos nacidos vivos y según niños pequeños, sin tomar en cuenta otras variables.
- **Figura 2:** probabilidad predicha por el modelo para mujeres con 0, 1, 2 o 3 niños menores de 6 en el hogar, con el resto
  de sus características como las observadas.
- **Figura 3:** cambio asociado a un hijo nacido vivo más en el modelo sin y con los niños del hogar, con su intervalo
  de confianza al 95 %: el coeficiente cambia de signo.
- **Figura 4:** DAG del problema. Las flechas sólidas salen de variables observadas y las punteadas, de variables no
  observadas (U y la estructura del hogar). Las características previas (edad, rural) sólo pueden ser causas; el estado
  conyugal y la escolaridad se dibujan aparte como posibles consecuencias de tener hijos.

## Verificación

El cuaderno hace tres comprobaciones y se detiene con un error si alguna falla:

1. **Contra las cifras del INEGI.** La tasa de participación calculada con los datos coincide con la publicada en el boletín
   del 25 de noviembre de 2026: 59.03 % contra 59.0 % en total, 45.93 % contra 45.9 % en mujeres y 73.91 % contra 73.9 %
   en hombres. La diferencia máxima es 0.03 puntos, dentro del redondeo.
2. **Efecto marginal calculado a mano.** El efecto de `rural` y de los niños pequeños se calculó con nuestras propias
   fórmulas y coincide con el de `statsmodels` (diferencia menor que 0.000000000001).
3. **Propiedad del logit.** El promedio de las probabilidades predichas es igual a la proporción de mujeres que participan
   (63.095 % en ambos casos).

## Cómo reproducir

```bash
git clone https://github.com/LoMoRiEn/Econometria-Proyecto
cd Econometr-a-Proyecto
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace codigo/proyecto.ipynb
```

O abrir `codigo/proyecto.ipynb` en Jupyter y elegir *Kernel → Restart & Run All*. Tarda alrededor de un minuto y escribe en
`resultados/`:

- `fig1_participacion.png`, `fig2_probabilidad_predicha.png`, `fig3_efecto_hijos.png` y `fig4_dag.png`: las cuatro figuras;
- `coeficientes_modelos.csv`: coeficientes y errores estándar de mínimos cuadrados, logit y probit (cuadro 3);
- `efectos_marginales.csv`: efectos marginales promedio de logit y probit (cuadro 2, la tabla de «Resultados»);
- `estabilidad.csv`: efectos de las variables de hijos en el modelo principal, con mujeres de 25 a 44 años, con
  efectos fijos de entidad, sin estado conyugal y sin escolaridad;
- `verificaciones.csv`: resumen de las tres verificaciones.

Los archivos `.csv` son tablas que se abren con Excel. Python 3.12, versiones
exactas en `requirements.txt`. También se probó con Python 3.13 en Windows, con las mismas versiones de las
librerías, y da los mismos resultados. No hay procesos aleatorios, así que no se necesita semilla.

`codigo/extraer_columnas.py` es opcional: regenera el archivo de `datos/` a partir del archivo completo del INEGI, que se
descarga a mano de la página de la encuesta.

## Uso de inteligencia artificial

**Decisiones del equipo.** El equipo eligió el tema (participación laboral y comparación de logit y probit), la encuesta
(ENOE del INEGI) y el trimestre, y decidió enfocar el trabajo sólo en mujeres comparando hijos nacidos vivos con niños
pequeños del hogar. También definió el nivel del análisis: usar sólo las herramientas vistas en el curso, explicar cada
variable y cada resultado, y evitar siglas. Cuando una versión era demasiado compleja o poco clara, el equipo pidió
simplificarla.

**En qué se usó el asistente (Kiro).** Se usó para depuración del código y solución de errores en el mismo, así como para verificaciones en caso de que el equipo hubiera omitido algún punto importante, además se utilizó para escribir el código del DAG. De igual manera, el equipo redactó una primera versión de los textos explicativos del proyecto, dicha primera versión fue dada a la herramienta con el fin de obtener una redacción más profesional y académica, sin cambiar el contenido real de los textos.

**Verificación.** Ningún número viene del asistente: todas las cifras salen de ejecutar el cuaderno, y el propio cuaderno
compara sus resultados contra las cifras publicadas por el INEGI y contra cálculos hechos a mano. Las referencias se
abrieron y se verificaron. Cada integrante revisó el código y puede explicar cada parte.

Lista de verificación de reproducibilidad: [`LISTA_VERIFICACION.md`](LISTA_VERIFICACION.md).

## Contribuciones

| Integrante | Qué hizo |
|---|---|
| Rojas Irineo Alejandro | Datos (parte 1 del cuaderno): lectura, conteo de niños por hogar, muestra y descripción. Secciones «Datos» y «Limitaciones». |
| Guzmán Alvarez Michelle | Estimación (parte 2): logit y probit, pruebas de hipótesis, efectos marginales y figuras. Secciones «Modelo» y «Resultados». |
| López Morales Ricardo Enrique | Verificación (parte 3), reproducibilidad y entrega. Secciones «Identificación», «Verificación» y «Cómo reproducir». |
| Los tres | La ficha de especificación, la revisión del trabajo de los demás y poder explicar cada parte. |

## Limitaciones

- Es descriptivo: no mide el efecto causal de los hijos.
- Los modelos no usan el factor de expansión: los resultados describen a las mujeres de la muestra, no a todas las del país.
- Los hijos nacidos vivos incluyen hijos adultos o que no viven con la mujer.
- El resultado de los hijos nacidos vivos no es estable: cambia de signo según se controle o no por los niños del hogar,
  el estado conyugal o la escolaridad. El de los niños pequeños es estable.
- Los niños del hogar pueden no ser hijos de la mujer (nietos, sobrinos): 1,110 mujeres sin hijos nacidos vivos
  viven con niños menores de 6, y 18,913 (21 %) comparten hogar con otra mujer de la muestra. El modelo no controla por el
  tipo de hogar. Además, 72 trabajadoras domésticas que viven en el hogar reciben los niños del empleador.
- El estado conyugal y la escolaridad pueden ser consecuencia de tener hijos; el modelo principal controla por ellos, lo que
  quita parte de la relación y además puede abrir una ruta no causal a través de variables no observadas. Por eso el
  −5.61 puede estar sesgado en cualquier dirección; sin estado conyugal el resultado es −7.05.
- Participar no distingue entre trabajos de tiempo completo, parcial o informales.

## Referencias

- INEGI (2026). *Encuesta Nacional de Ocupación y Empleo, población de 15 años y más de edad. Tercer trimestre de 2026*.
  Boletín de prensa, 25 de noviembre de 2026. https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/enoe/enoe2026_11.pdf
- INEGI (2026). *ENOE, microdatos del tercer trimestre de 2026*. https://www.inegi.org.mx/programas/enoe/15ymas/
- Materiales del curso Econometría I 2026. https://github.com/benjov/Econometria-I-2026
