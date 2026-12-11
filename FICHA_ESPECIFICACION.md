# Ficha de especificación

Formato de `Clase_15_CodigoAsistidoPorIA/01_Escribir_con_especificacion/ficha_especificacion.md`.
Se redactó **antes** de estimar cualquier modelo. Los signos esperados de la sección 6
están anotados antes de ver resultados; la comparación con lo estimado está en el README.

---

## 1. Pregunta empírica

En México, en el tercer trimestre de 2026, entre las personas de 25 a 54 años: ¿en cuántos
puntos porcentuales cambia la probabilidad de participar en el mercado laboral (estar
ocupada o buscar empleo) cuando hay niños menores de 6 años en el hogar, y es esa
diferencia distinta para mujeres que para hombres? Como pregunta secundaria de
estimación: ¿cambian los efectos marginales promedio (AME) si el modelo es logit o probit?

El trabajo es **descriptivo**: mide asociaciones condicionales, no el efecto causal de
tener hijos. Ver `README.md`, sección «Estrategia de identificación».

## 2. Datos

| | |
|---|---|
| Fuente | INEGI, ENOE, población de 15 años y más, microdatos del 3.er trimestre de 2026 (cuestionario ampliado), tabla `SDEMT` |
| Archivo en el repositorio | `datos/enoe_sdemt_2026t3_columnas.csv.gz` (sólo las columnas usadas; el archivo completo de INEGI no se versiona por tamaño) |
| Unidad de observación | Persona residente de un hogar |
| Filas de la tabla completa | 412,008 |
| Muestra de estimación (esperada) | alrededor de 166,000 personas de 25 a 54 años (se reporta el N exacto que usa cada modelo) |

### Universo y filtros (en este orden)

1. `r_def == 0`: entrevista completa.
2. `c_res` distinto de 2: se descartan las personas que ya no residen en el hogar. En el
   archivo, **todas** las filas con `c_res == 2` tienen sexo, edad, parentesco y estado
   conyugal vacíos, y por eso se interpretan como ausentes definitivos. El diccionario de
   INEGI no se pudo abrir desde el entorno de trabajo; esta lectura de los códigos se
   comprueba en el código y se declara en el README. Quedan `c_res` 1 y 3, que son los
   mismos que INEGI usa para publicar sus tasas (con ellos se reproduce el 59.0 % del boletín).
3. Para la verificación contra el boletín: `15 <= eda <= 98` (98 es «98 y más») y
   `clase1 ∈ {1, 2}`. Con tope en 97 la PEA total sale 61.94 millones y queda fuera del
   redondeo del boletín (62.0); con 98 sale 61.96. Se deja constancia del ajuste.
4. Para el modelo: `25 <= eda <= 54` y `clase1 ∈ {1, 2}`, más los faltantes de las
   covariables, que se **cuentan y se reportan**, no se descartan en silencio.

### Variables

| Variable | Definición | Unidades |
|---|---|---|
| `participa` (dependiente) | 1 si `clase1 == 1` (población económicamente activa: ocupada o buscando trabajo); 0 si `clase1 == 2` (no económicamente activa) | 0/1 |
| `mujer` | 1 si `sex == 2`; 0 si `sex == 1` | 0/1 |
| `edad`, `edad2` | `eda`; `edad2 = eda² / 100` | años |
| `escolaridad` | `anios_esc`; el código 99 («no especificado») se trata como faltante | años de estudio |
| `casado` | 1 si `e_con == 5` | 0/1 |
| `union_libre` | 1 si `e_con == 1` | 0/1 |
| `sep_div_viudo` | 1 si `e_con` ∈ {2, 3, 4} | 0/1 |
| (referencia) | soltero(a): `e_con == 6`. `e_con == 9` es faltante | |
| `rural` | 1 si `t_loc_tri == 4` (localidad de menos de 2,500 habitantes) | 0/1 |
| `entidad` | `cve_ent`, 32 entidades, efectos fijos (31 indicadoras) | |
| `nino1` | 1 si el hogar tiene **exactamente 1** niño menor de 6 años | 0/1 |
| `nino2mas` | 1 si el hogar tiene **2 o más** niños menores de 6 años | 0/1 |
| (referencia) | ningún niño menor de 6 años en el hogar | |
| `esc611` | 1 si el hogar tiene **al menos 1** niño de 6 a 11 años | 0/1 |

### Cómo se construye la variable de niños (parte central de la especificación)

Se necesita porque `n_hij` (hijos nacidos vivos) **sólo existe para mujeres**: en los
hombres está vacía sin excepción, por lo que no sirve para comparar sexos. Se construye
una medida del **hogar**, idéntica para hombres y mujeres.

1. **Identificar el hogar.** Llave de hogar: `cd_a, cve_ent, con, v_sel, n_pro_viv, n_hog, h_mud`.
   Es indispensable incluir `n_pro_viv` (número progresivo de vivienda). Sin él, hogares
   distintos se funden en uno: con la llave sin `n_pro_viv` hay 15,857 filas con la misma
   llave y el mismo número de renglón; con ella no hay ninguna.
2. **Contar niños.** Sobre las filas que pasaron los filtros 1 y 2, contar por hogar
   cuántas personas tienen `eda < 6`, y por separado cuántas tienen `6 <= eda <= 11`.
   La persona que se estudia (25 a 54 años) nunca se cuenta a sí misma.
3. **Asignar el conteo** a todas las personas del hogar. Un hombre de 35 años que vive
   con dos niños de 3 y 5 años recibe 2, igual que su pareja.
4. **Codificar** en `nino1`, `nino2mas` (referencia: cero niños) y `esc611`. Se usan
   indicadoras en vez de una cuenta lineal para no imponer que el segundo niño tenga el
   mismo efecto que el primero. La cuenta lineal se estima como robustez.
5. **Comprobaciones obligatorias** (el código las ejecuta y falla si no se cumplen):
   - el número de hogares construidos es igual al número de jefes (`par_c == 101`);
   - cada hogar tiene exactamente un jefe;
   - no hay dos filas con la misma llave de hogar y el mismo `n_ren`;
   - la suma de niños menores de 6 por hogar es igual al número de personas con `eda < 6`.

**Lo que esta variable mide y lo que no.** Es la presencia de niños pequeños en el hogar, no
la maternidad ni la paternidad de la persona: el niño puede ser un nieto, un sobrino o
un hijo de otro adulto del hogar. Para la pregunta de cargas de cuidado en el hogar es
razonable; para una pregunta sobre hijos propios no lo es. Por eso:
- el texto dice «niños menores de 6 años **en el hogar**» y nunca «hijos»;
- como robustez, para mujeres se reemplaza por `n_hij` (hijos nacidos vivos), que es una
  variable distinta y sólo existe para ellas;
- no se mide quién más del hogar puede cuidar a los niños (otros adultos), lo cual es una
  limitación declarada.

## 3. Modelo

Para cada sexo `s ∈ {mujer, hombre}`, con `x` el vector de regresores de la sección 2:

```
P(participa = 1 | x, s) = F( x'β_s ),   F = Λ (logit)   o   F = Φ (probit)
```

- **Estimador:** máxima verosimilitud ponderada (pseudo-verosimilitud) con el factor de
  expansión `fac_tri`, para logit y para probit. Se estiman con un solo modelo donde todos
  los regresores están interactuados con `mujer` (equivale a estimar por separado, y deja
  una matriz de covarianza conjunta para probar diferencias entre sexos).
- **Por qué logit/probit y no un modelo lineal de probabilidad:** la dependiente es binaria
  y la probabilidad está cerca de 0 o 1 en varios grupos; el modelo lineal puede predecir
  fuera de [0, 1] y tiene heterocedasticidad por construcción.
- **Errores estándar:** robustos agrupados por `upm` (unidad primaria de muestreo). Es el
  nivel al que se selecciona la muestra y dentro del cual hay correlación entre personas.
  No se agrupa por hogar, que es más fino que el diseño.
- **Efecto marginal que se reporta: AME** (efecto marginal promedio), ponderado con
  `fac_tri`, calculado como:
  - variables continuas (`edad`, que incluye `edad2`, y `escolaridad`): derivada
    de la probabilidad respecto a la variable, promediada sobre las personas de la muestra;
  - variables discretas (`nino1`, `nino2mas`, `esc611`, estado conyugal, `rural`): cambio
    promedio de la probabilidad al pasar de la categoría de referencia a la categoría,
    dejando al resto de la persona como está. En las categorías mutuamente excluyentes
    (estado conyugal, niños) las demás indicadoras del grupo se ponen en cero.
- **Por qué AME y no MEM:** el MEM evalúa en una «persona promedio» que no existe cuando
  hay indicadoras (no hay un 0.3 de casada ni de niño). El AME describe a la población.
- **Errores estándar de los AME:** método delta con la covarianza agrupada por `upm`;
  el jacobiano se calcula numéricamente (diferencias centrales).
- **Diferencia entre sexos:** AME(mujer) − AME(hombre) con su error estándar por método
  delta sobre la covarianza conjunta (las personas de una misma `upm` pueden ser de ambos sexos).

## 4. Qué se debe reportar

1. Cuadro de coeficientes del logit y del probit por sexo, con errores estándar agrupados
   y `N` (el que realmente usó el modelo; se compara con el `N` esperado y se reportan los
   faltantes por variable).
2. Cuadro de AME por sexo con intervalos de 95 %, para logit y para probit, y su diferencia.
3. Comparación explícita logit contra probit: razón de coeficientes y diferencia máxima de
   AME (en puntos porcentuales).
4. La diferencia de AME entre sexos para `nino1` y `nino2mas`, con su prueba.
5. Tasa de participación ponderada por sexo y por grupo de niños (descriptivo).
6. Robustez: (a) sin pesos; (b) niños como cuenta lineal; (c) sólo mujeres, `n_hij` en
   lugar de los niños del hogar; (d) un rango de edad distinto (25 a 44).
7. Las verificaciones de la sección 5.

## 5. Verificación

1. **Número publicado.** La tasa de participación y la PEA que salen de los microdatos
   (total, mujeres, hombres) se comparan contra el boletín de INEGI del 25 de noviembre
   de 2026 (tasa: 59.0 %, 45.9 %, 73.9 %; PEA: 62.0, 25.6 y 36.3 millones). Tolerancia:
   el redondeo de la cifra publicada (0.05 puntos porcentuales o 0.05 millones).
2. **Dos implementaciones independientes.** Los coeficientes de `statsmodels` (GLM
   binomial con pesos) se comparan con una máxima verosimilitud programada a mano
   (Newton-Raphson, sólo `numpy`). Se comparan también los AME calculados por el código
   propio con (i) los AME de `get_margeff` de `statsmodels` en las variables donde la
   definición coincide y (ii) un cálculo directo con `predict` sobre datos modificados.
3. **Identidades.** Con intercepto y logit, `Σ w·(y − p) = 0` y los residuales son
   ortogonales a cada regresor; las probabilidades ajustadas están en (0, 1);
   la tasa ponderada de participación predicha es igual a la observada; y las
   comprobaciones de la construcción de hogares (sección 2).

## 6. Signos esperados (anotados antes de estimar)

| Variable | Mujeres | Hombres | Por qué |
|---|---|---|---|
| `nino1`, `nino2mas` | negativo, el efecto más grande de todos | cercano a cero, quizá ligeramente positivo | el cuidado recae más en ellas |
| `escolaridad` | positivo | positivo, más pequeño | mayor salario potencial |
| `edad` | positivo y luego negativo (U invertida) | casi plano | entrada y salida de la actividad |
| `casado`, `union_libre` (frente a soltero) | negativo | positivo | especialización dentro de la pareja |
| `sep_div_viudo` (frente a soltero) | positivo | indeterminado | necesidad de ingreso propio |
| `rural` | indeterminado | positivo | el trabajo agropecuario es más frecuente en localidades pequeñas |
| `esc611` | negativo, más débil que `nino1` | cercano a cero | los niños escolares requieren menos cuidado |

Predicción sobre la comparación de modelos: los **coeficientes** del logit serán
aproximadamente 1.6 a 1.8 veces los del probit (la desviación estándar de la logística
es π/√3 ≈ 1.81 y la de la normal estándar es 1), pero los **AME** serán casi iguales.

## 7. Qué NO hay que hacer

- No usar `pd.factorize`, `cat.codes` ni `LabelEncoder` en variables cuyo signo se
  interpreta. Todas las indicadoras se definen con una condición explícita.
- No incluir una indicadora por cada categoría junto con la constante.
- No eliminar observaciones en silencio: cada faltante se cuenta y se reporta.
- No comparar modelos en muestras distintas: logit y probit, y las robusteces que
  se comparan con el modelo principal, usan la misma muestra salvo que se diga lo contrario.
- No usar lenguaje causal («efecto de tener hijos», «reduce») para los resultados.
- No recodificar los códigos de «no especificado» (99, 9) como valores reales.

---

## 8. Cambios posteriores a la redacción de la ficha

1. **Universo de la verificación:** edad hasta 98 en lugar de 97 (sección 2, punto 3). Motivo: el
   boletín de INEGI incluye «98 y más»; con tope en 97 la PEA total no cae en el redondeo publicado.
2. **`urbano` se reemplazó por `rural`.** La ficha original definía `urbano = (ur == 1)`. Al
   revisar los datos, `ur` no coincide con el tamaño de localidad (`t_loc_tri`): hay personas
   de localidades de menos de 2,500 habitantes con `ur == 1` y de localidades de 100 mil o más
   con `ur == 2`, y el peso de `ur == 1` (47 %) no corresponde a ninguna definición de
   «urbano» que se pueda comprobar. `t_loc_tri` sí es verificable (las localidades de menos de
   2,500 habitantes pesan 21.3 %). Por eso la covariable pasó a ser `rural = (t_loc_tri == 4)`,
   y el signo esperado del hombre cambió de «negativo» (urbano) a «positivo» (rural), que es la
   misma predicción con la variable invertida. El motivo del cambio es la validez de la
   definición, no el resultado. Se declara aquí que la decisión se tomó después de ver, en una
   primera corrida, los coeficientes de la versión con `urbano`.
3. **Errores estándar:** se calculan con un estimador sandwich propio (hessiano observado,
   corrección G/(G-1)), porque `statsmodels` advierte que su covarianza agrupada no está
   plenamente soportada con `freq_weights`. Se verifica contra `statsmodels` (cuaderno 03).
