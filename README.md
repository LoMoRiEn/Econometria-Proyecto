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
| Muestra | 88,410 mujeres; se quitan 243 con datos faltantes (escolaridad, estado conyugal o hijos). Quedan **88,167** |

| Variable | Qué es |
|---|---|
| `participa` | 1 si trabaja o busca trabajo; 0 si no (variable que se explica) |
| `hijos_nv` | hijos nacidos vivos: todos los que ha tenido, de cualquier edad, vivan o no con ella |
| `ninos_0_5`, `ninos_6_11` | niños menores de 6 años y de 6 a 11 años que viven en su hogar (hijos, nietos, sobrinos) |
| `edad`, `edad2` | edad y edad al cuadrado entre 100 |
| `escolaridad` | años de escolaridad |
| `casada`, `union_libre`, `sep_div_viuda` | estado conyugal; se compara contra soltera |
| `rural` | 1 si vive en una localidad de menos de 2,500 habitantes |

Los niños de cada hogar se cuentan con todas las personas que viven en él. Se comprueba que cada uno de los 125,044 hogares
tenga exactamente un jefe o jefa, lo que confirma que los hogares quedaron bien identificados.

## Modelo

Logit y probit de `participa` sobre todas las variables de la tabla, estimados con `statsmodels`.

- **Por qué logit y probit y no mínimos cuadrados:** la variable que se explica sólo vale 0 o 1. La alternativa obvia
  es una regresión lineal por mínimos cuadrados (modelo lineal de probabilidad). La estimamos también: sus efectos son
  parecidos, pero predice 240 «probabilidades» fuera del rango de 0 a 1 (la más alta, 1.08). Logit y probit siempre
  quedan entre 0 y 1 (aquí, entre 0.07 y 0.94).
- **Errores estándar agrupados por unidad primaria de muestreo** (las zonas que sortea la encuesta): las mujeres de una
  misma zona se parecen entre sí. Con el agrupamiento los errores son entre 1 % y 29 % mayores que los clásicos.
- **Lo que se reporta:** el **efecto marginal promedio**, es decir, cuánto cambia la probabilidad de participar, en puntos
  porcentuales, si una variable sube una unidad, promediado sobre todas las mujeres. No se usa el efecto en la media
  (el de una mujer imaginaria con el promedio de todo), que aquí difiere 11.6 % del promedio.
- **Pruebas de hipótesis:** si un hijo nacido vivo y un niño pequeño pesan igual, si un niño menor de 6 y uno de 6 a 11
  pesan igual, y si las tres variables de hijos son conjuntamente cero.

## Identificación

**Supuesto que haría falta para una lectura causal:** entre mujeres con la misma edad, escolaridad, estado conyugal y
tipo de localidad, el número de hijos y de niños del hogar no está relacionado con ninguna otra cosa que también afecte
su participación.

**Por qué no se cumple: el DAG** (figura 4 y sección 2.11 del cuaderno, con la notación de las notas del curso).
Las rutas traseras entre los niños pequeños y la participación son:

- **por los controles observados** (edad, escolaridad, estado conyugal, rural, entidad): **cerradas**, porque el modelo
  controla por ellos;
- **por los hijos nacidos vivos**: **cerrada**, porque también están en el modelo;
- **por variables no observadas** (planes laborales, ingreso de la pareja, ayuda para cuidar): **abierta**, porque no
  están en los datos. Aquí entra también la decisión al revés: quien planea trabajar puede tener menos hijos; en un DAG
  eso se representa con esa causa común previa y no con una flecha de regreso.

Como queda una ruta trasera abierta, la relación no se puede leer como causal. El DAG también muestra una **ruta
indirecta**, hijos → niños pequeños → participa, que explica por qué el efecto de los hijos nacidos vivos cambia al agregar
los niños del hogar. La variable más discutible es el **estado conyugal**: puede ser causa común (influye en tener hijos y
en trabajar) o, en parte, consecuencia de tener hijos; en ese caso no debería controlarse.

**Evidencia que sí se ofrece:** la relación con los niños pequeños se mantiene al cambiar el modelo y la muestra. Un niño
menor de 6 años se asocia con −5.61 puntos en el modelo principal, −5.56 al comparar sólo mujeres de la misma entidad
(efectos fijos de entidad), −6.49 con mujeres de 25 a 44 años, −7.05 sin estado conyugal y −5.90 con mínimos
cuadrados. Eso descarta que el resultado venga de la forma del modelo, de diferencias entre entidades o de cómo se trate
el estado conyugal, pero no descarta las variables no observadas.
Por eso el trabajo es descriptivo y el texto habla de «relación», no de «efecto de tener hijos».

## Resultados

Efectos marginales promedio del logit, en puntos porcentuales, con su intervalo de confianza al 95 %:

| Variable | Logit | Probit |
|---|---|---|
| Un niño menor de 6 años más en el hogar | **−5.61** (−6.20 a −5.02) | −5.60 |
| Un niño de 6 a 11 años más en el hogar | **−2.72** (−3.21 a −2.24) | −2.71 |
| Un hijo nacido vivo más | **+0.30** (+0.02 a +0.59) | +0.31 |
| Un año más de escolaridad | +2.17 (+2.08 a +2.26) | +2.16 |
| Vivir en localidad rural | −8.74 (−9.84 a −7.65) | −8.83 |

1. **Los niños pequeños del hogar son lo que más se relaciona con participar.** Cada niño menor de 6 años se asocia con
   5.6 puntos porcentuales menos de probabilidad de participar. La probabilidad predicha baja de 64.8 % sin niños pequeños
   a 59.1 % con uno, 53.2 % con dos y 47.2 % con tres (figura 2). Un niño de 6 a 11 años pesa la mitad (−2.7), y la prueba
   de que pesan igual se rechaza (p-value menor que 0.001).
2. **Los hijos nacidos vivos casi no importan cuando se toman en cuenta los niños del hogar.** Solos, cada hijo se asocia
   con 0.78 puntos menos (−1.05 a −0.52). Al agregar los niños del hogar, el efecto pasa a +0.30, pequeño y de signo
   contrario (figura 3). La prueba de que un hijo nacido vivo pesa lo mismo que un niño pequeño se rechaza (p-value menor que
   0.001). Esperábamos un signo negativo, así que esta parte no coincide con lo esperado. Una posible explicación, que no
   probamos, es que con los mismos niños pequeños en casa, tener más hijos significa tener hijos mayores, que pueden ayudar
   en el cuidado. **Este resultado depende del estado conyugal:** si se quita del modelo, cada hijo nacido vivo se asocia con
   1.46 puntos menos. Por eso se lee como una comparación entre mujeres con el mismo estado conyugal. El de los niños
   pequeños, en cambio, no depende de eso (−7.05 sin estado conyugal).
3. **Logit, probit y mínimos cuadrados dan casi lo mismo.** Los efectos difieren a lo más en 0.08 puntos porcentuales y las probabilidades predichas
   son casi idénticas. Los coeficientes sí difieren, porque las dos curvas tienen distinta escala. Mínimos cuadrados da −5.90 para los niños
   pequeños, pero predice probabilidades imposibles (sección «Modelo»).

![Figura 1](resultados/fig1_participacion.png)
![Figura 2](resultados/fig2_probabilidad_predicha.png)
![Figura 3](resultados/fig3_efecto_hijos.png)
![Figura 4](resultados/fig4_dag.png)

- **Figura 1:** tasa de participación según hijos nacidos vivos y según niños pequeños, sin tomar en cuenta otras variables.
- **Figura 2:** probabilidad promedio de participar si todas las mujeres tuvieran 0, 1, 2 o 3 niños menores de 6 en el hogar.
- **Figura 3:** efecto de un hijo nacido vivo más en el modelo sin y con los niños del hogar.
- **Figura 4:** DAG del problema. Las flechas sólidas salen de variables observadas y las punteadas, de variables no observadas.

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
git clone https://github.com/alejandro0109005-gif/Econometr-a-Proyecto.git
cd Econometr-a-Proyecto
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace codigo/proyecto.ipynb
```

O abrir `codigo/proyecto.ipynb` en Jupyter y elegir *Kernel → Restart & Run All*. Tarda menos de un minuto y escribe en
`resultados/`:

- `fig1_participacion.png`, `fig2_probabilidad_predicha.png`, `fig3_efecto_hijos.png` y `fig4_dag.png`: las cuatro figuras;
- `coeficientes_modelos.csv`: coeficientes y errores estándar de mínimos cuadrados, logit y probit (cuadro 3);
- `efectos_marginales.csv`: efectos marginales promedio de logit y probit (cuadro 2, la tabla de «Resultados»);
- `estabilidad.csv`: efectos de las variables de hijos en el modelo principal, con mujeres de 25 a 44 años, con
  efectos fijos de entidad y sin estado conyugal;
- `verificaciones.csv`: resumen de las tres verificaciones.

Los archivos `.csv` son tablas que se abren con Excel. Python 3.12, versiones
exactas en `requirements.txt`. No hay procesos aleatorios, así que no se necesita semilla.

`codigo/extraer_columnas.py` es opcional: regenera el archivo de `datos/` a partir del archivo completo del INEGI, que se
descarga a mano de la página de la encuesta.

## Uso de inteligencia artificial

**Decisiones del equipo.** El equipo eligió el tema (participación laboral y comparación de logit y probit), la encuesta
(ENOE del INEGI) y el trimestre, y decidió enfocar el trabajo sólo en mujeres comparando hijos nacidos vivos con niños
pequeños del hogar. También definió el nivel del análisis: usar sólo las herramientas vistas en el curso, explicar cada
variable y cada resultado, y evitar siglas. Cuando una versión era demasiado compleja o poco clara, el equipo pidió
simplificarla.

**En qué se usó el asistente (Kiro).** Para escribir y depurar el código del cuaderno siguiendo esas decisiones, revisar
la documentación de las variables de la encuesta, redactar los textos explicativos y los documentos del repositorio, y
proponer las comprobaciones de verificación.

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
- Los niños del hogar pueden no ser hijos de la mujer.
- Participar no distingue entre trabajos de tiempo completo, parcial o informales.

## Referencias

- INEGI (2026). *Encuesta Nacional de Ocupación y Empleo, población de 15 años y más de edad. Tercer trimestre de 2026*.
  Boletín de prensa, 25 de noviembre de 2026. https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/enoe/enoe2026_11.pdf
- INEGI (2026). *ENOE, microdatos del tercer trimestre de 2026*. https://www.inegi.org.mx/programas/enoe/15ymas/
- Materiales del curso Econometría I 2026. https://github.com/benjov/Econometria-I-2026
