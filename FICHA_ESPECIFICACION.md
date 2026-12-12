# Ficha de especificación

Formato de `Clase_15_CodigoAsistidoPorIA/01_Escribir_con_especificacion/ficha_especificacion.md`.
Esta versión se escribió para el enfoque en mujeres, **después de una exploración previa de los datos**: la versión
original (hombres y mujeres; commit `3f67bf8` del repositorio) sí se redactó antes de estimar cualquier modelo. Los signos
esperados (sección 6) se anotaron antes de correr los cuadernos finales, pero no son predicciones a ciegas. La sección 8
dice qué se sabía de antemano y qué cambió después.

---

## 1. Pregunta empírica

Entre las mujeres de 25 a 54 años en México, en el tercer trimestre de 2026: ¿se asocia más con participar en el
mercado laboral (estar ocupada o buscar empleo) el **número de hijos nacidos vivos** o la **presencia de niños
pequeños en el hogar**? ¿En cuántos puntos porcentuales cambia la probabilidad de participar con cada una?
Pregunta secundaria de estimación: ¿cambian los efectos marginales promedio (AME) si el modelo es logit o probit?

El trabajo es **descriptivo**: mide asociaciones condicionales, no el efecto causal de tener hijos.

## 2. Datos

| | |
|---|---|
| Fuente | INEGI, ENOE, población de 15 años y más, 3.er trimestre de 2026, tabla `SDEMT` |
| Archivo | `datos/enoe_sdemt_2026t3_columnas.csv.gz` (sólo las columnas usadas; el archivo completo de INEGI no se versiona) |
| Unidad de observación | Mujer residente de un hogar |
| Filas de la tabla completa | 412,008 |
| Muestra | Mujeres de 25 a 54 años, activas o no activas. Se reporta el N exacto que usa cada modelo |

### Universo y filtros (en este orden)

1. `r_def == 0`: entrevista completa.
2. `c_res` distinto de 2: se descartan las personas que ya no residen en el hogar (todas sus variables vienen vacías;
   se comprueba en el cuaderno 01 porque el diccionario de INEGI no se pudo abrir).
3. `sex == 2`, `25 <= eda <= 54` y `clase1` en {1, 2}.
4. Para la verificación contra el boletín de INEGI (población de 15 a 98 años, ambos sexos) se usa el factor de
   expansión `fac_tri`; 98 es «98 y más», como lo publica INEGI.

### Variables

| Variable | Definición | Unidades |
|---|---|---|
| `participa` (dependiente) | 1 si `clase1 == 1` (población económicamente activa); 0 si `clase1 == 2` | 0/1 |
| `edad`, `edad2` | `eda`; `eda² / 100` | años |
| `escolaridad` | `anios_esc`; el código 99 («no especificado») es faltante | años de estudio |
| `casada`, `union_libre`, `sep_div_viuda` | `e_con` = 5; 1; 2, 3 o 4. Referencia: soltera (`e_con` = 6). `e_con` = 9 es faltante | 0/1 |
| `rural` | 1 si `t_loc_tri == 4`, localidad de menos de 2,500 habitantes | 0/1 |
| entidad | 32 entidades, efectos fijos (31 indicadoras; referencia: la de menor clave) | |
| `hijos_nv` | hijos nacidos vivos (`n_hij`); el código 99 es faltante | número de hijos |
| `ninos_0_5` | residentes del hogar con menos de 6 años | número de niños |
| `ninos_6_11` | residentes del hogar de 6 a 11 años | número de niños |

**Lo que miden `ninos_0_5` y `ninos_6_11`.** Cuentan niños que viven en el hogar de la mujer, con todos los residentes
(hombres y mujeres, de cualquier edad). Pueden ser hijos, nietos o sobrinos: es la presencia de niños pequeños en el
hogar, no la maternidad. `hijos_nv` cuenta todos los hijos que la mujer ha tenido, de cualquier edad, vivan o no con ella.

**Llave de hogar:** `cd_a, cve_ent, con, v_sel, n_pro_viv, n_hog, h_mud`. `n_pro_viv` (número de vivienda) es
indispensable: sin ella hay 15,720 personas con la misma llave y el mismo número de renglón. El código exige:
hogares = jefes (`par_c == 101`), un jefe por hogar, llave única, y suma de niños por hogar igual al número de
niños en la tabla.

## 3. Modelo

`P(participa = 1 | x) = F(x'β)`, con `F` logística (logit) o normal (probit), estimado con `statsmodels`.

| Especificación | Variables de hijos |
|---|---|
| A | `hijos_nv` |
| B | `ninos_0_5` y `ninos_6_11` |
| C (principal) | `hijos_nv`, `ninos_0_5` y `ninos_6_11` |

Todas con los mismos controles (`edad`, `edad2`, `escolaridad`, `casada`, `union_libre`, `sep_div_viuda`, `rural`,
efectos fijos de entidad) y **la misma muestra** (sin faltantes en ninguna variable), para que las diferencias entre
especificaciones no vengan de observaciones distintas.

- **Estimador:** máxima verosimilitud, sin factor de expansión (el profesor no los usa en `Clase_05`). Los resultados
  describen a las mujeres de la muestra, no a todas las mujeres de México. Se muestra una variante con pesos como robustez.
- **Por qué logit/probit y no un modelo lineal de probabilidad:** la dependiente es binaria y el modelo lineal puede
  predecir fuera de [0, 1] y es heterocedástico por construcción.
- **Errores estándar: agrupados por `upm`** (unidad primaria de muestreo): es el nivel al que se selecciona la
  muestra, y dentro de él hay correlación entre mujeres. Se compara con el error clásico y el robusto.
- **Efecto marginal: AME** (promedio de los efectos individuales), en puntos porcentuales. Para variables continuas o
  de conteo, la derivada; para `rural`, el cambio de 0 a 1. No se usa el MEM, que evalúa en una mujer promedio que no
  existe (0.29 niños, 0.16 rural). El AME de `edad`/`edad2` y de las indicadoras de estado conyugal no se reporta:
  `edad` entra con su cuadrado, y las tres categorías conyugales son excluyentes, así que el AME de cada una depende
  de una referencia que `get_margeff` no fija. Sus coeficientes están en el cuadro completo.
- **Cuenta lineal:** `hijos_nv`, `ninos_0_5` y `ninos_6_11` entran como número, es decir, se supone el mismo efecto para
  cada hijo o niño adicional. Una variante con un indicador de «algún niño menor de 6» muestra qué pasa sin ese supuesto.

## 4. Qué se debe reportar

1. Cuadro de coeficientes con errores agrupados, z, p y `N` real que usó cada modelo; faltantes contados.
2. AME con IC al 95 % por especificación, para logit y probit.
3. Comparación logit/probit: razón de coeficientes y diferencia máxima de AME en puntos porcentuales y en errores estándar.
4. Signos estimados frente a esperados.
5. Error clásico, robusto y agrupado; AME frente a MEM.
6. Probabilidad media predicha con 0, 1, 2 y 3 niños menores de 6 años en el hogar.
7. Robustez: 25 a 44 años; indicador «algún niño menor de 6»; con factor de expansión.
8. Las verificaciones de la sección 5.

## 5. Verificación

1. **Número publicado.** Tasa de participación y PEA (total, mujeres, hombres) contra el boletín de INEGI del 25 de
   noviembre de 2026: 59.0 %, 45.9 %, 73.9 % y 62.0, 25.6, 36.3 millones. Tolerancia: el redondeo (0.05).
2. **Dos implementaciones.** (a) `Logit`/`Probit` contra un GLM binomial de `statsmodels`: coeficientes y errores
   agrupados. (b) El AME de `get_margeff` contra el cálculo directo con `predict` sobre datos modificados, que es el
   método de `Clase_05`.
3. **Identidades.** Score igual a cero en todos los regresores; en el logit, tasa predicha igual a la observada;
   probabilidades en (0, 1); regresores de rango completo; identidades de la construcción de hogares.

## 6. Signos esperados

| Variable | Signo | Por qué |
|---|---|---|
| `hijos_nv` | negativo | más hijos, más carga de cuidado |
| `ninos_0_5` | negativo, el de mayor magnitud | los niños pequeños requieren más cuidado |
| `ninos_6_11` | negativo, menor que el de `ninos_0_5` | los niños en edad escolar requieren menos cuidado |
| `escolaridad` | positivo | mayor salario potencial |
| `rural` | negativo | menos empleo asalariado disponible en localidades pequeñas |
| `casada`, `union_libre` (frente a soltera) | negativo | especialización dentro de la pareja |
| `sep_div_viuda` (frente a soltera) | positivo | necesidad de ingreso propio |
| `edad` | U invertida | entrada y salida de la actividad |

Predicción sobre logit y probit: los coeficientes del logit serán cercanos a 1.6 a 1.8 veces los del probit
(π/√3 ≈ 1.81 es la razón de las desviaciones estándar de las dos distribuciones), y los AME serán casi iguales.

## 7. Qué NO hay que hacer

- No incluir una indicadora por cada categoría junto con la constante (la referencia está nombrada).
- No eliminar observaciones en silencio: cada faltante se cuenta y se reporta. Los códigos de «no especificado»
  (99 y 9) son faltantes, no valores.
- No comparar modelos en muestras distintas.
- No usar lenguaje causal («el efecto de tener hijos», «reduce») para los resultados.
- No reportar como AME un cálculo que no lo es (por ejemplo, la derivada de `edad` sin tomar en cuenta `edad2`).

---

## 8. Transparencia: qué se sabía antes y qué cambió

1. **Cambio de alcance.** El proyecto comenzó con hombres y mujeres y una variable de niños del hogar. Se redujo a
   mujeres por simplicidad, y `n_hij` (hijos nacidos vivos), que sólo existe para mujeres, entró como variable de
   interés. Ese trabajo previo dejó una exploración de los datos (con indicadores `nino1`/`nino2mas` en lugar de
   conteos) en la que `n_hij` perdía fuerza al agregar los niños pequeños. **La expectativa de que los niños
   pequeños absorberían el efecto de `n_hij` no es, por tanto, una predicción hecha antes de ver datos.**
2. **El signo esperado de `hijos_nv` (negativo) no se cumple en la especificación C**, que da un valor ligeramente
   positivo. Se reporta tal cual, no se cambió el signo esperado después de ver el resultado.
3. **`rural` en lugar de `urbano`.** Se definió con `t_loc_tri` porque `ur` no coincide con el tamaño de localidad
   (cuaderno 01). La decisión se tomó por la validez de la definición, después de una primera corrida.
4. **Universo de la verificación:** edad hasta 98 en lugar de 97, porque el boletín de INEGI incluye «98 y más».
5. **Un error corregido durante el trabajo:** una versión intermedia de `enoe.py` no excluía el código 99 de
   escolaridad (se habría tratado como 99 años de estudio). Se corrigió antes de reportar resultados.
