# Ficha de especificación

Describe qué se estima y cómo, en el formato de ficha del curso. Los signos esperados (sección 5) se anotaron antes de
estimar los modelos finales, pero después de una exploración previa de los datos (ver sección 7).

## 1. Pregunta

Entre las mujeres de 25 a 54 años en México (tercer trimestre de 2026), ¿qué se relaciona más con la probabilidad de
participar en el mercado laboral: el número de hijos nacidos vivos o el número de niños pequeños en su hogar?
Trabajo descriptivo, no causal.

## 2. Datos

- **Fuente:** Encuesta Nacional de Ocupación y Empleo del INEGI, tercer trimestre de 2026, tabla sociodemográfica.
- **Archivo:** `datos/enoe_sdemt_2026t3_columnas.csv.gz`.
- **Formato:** CSV comprimido; se lee con `pandas.read_csv`.
- **Periodo:** tercer trimestre de 2026.
- **Unidad de observación:** mujer de 25 a 54 años, residente del hogar, con entrevista completa.
- **N esperado:** 88,410 mujeres antes de quitar faltantes; 88,167 en la muestra final (243 con algún faltante).
- **Filtros:** entrevista completa (`r_def == 0`); se quitan las personas que ya no viven en el hogar (`c_res == 2`);
  mujeres (`sex == 2`) de 25 a 54 años, activas o no activas (`clase1` 1 o 2).
- **Faltantes:** los códigos de «no especificado» (99 en escolaridad e hijos, 9 en estado conyugal) son faltantes. Las
  mujeres con algún faltante se quitan y se reporta cuántas son.

## 3. Variables

| Variable | Definición | Unidades |
|---|---|---|
| `participa` | 1 si `clase1 == 1`; 0 si `clase1 == 2` | 0 o 1 |
| `hijos_nv` | `n_hij` | número de hijos |
| `ninos_0_5`, `ninos_6_11` | residentes del hogar con menos de 6 años y de 6 a 11 años | número de niños |
| `edad`, `edad2` | `eda` y `eda² / 100` | años; años² / 100 |
| `escolaridad` | `anios_esc` | años |
| `casada`, `union_libre`, `sep_div_viuda` | `e_con` = 5; 1; 2, 3 o 4. Comparación: soltera (`e_con` = 6) | 0 o 1 |
| `rural` | 1 si `t_loc_tri == 4` (menos de 2,500 habitantes) | 0 o 1 |

Un hogar se identifica con `cd_a, cve_ent, con, v_sel, n_pro_viv, n_hog, h_mud`. Se exige un jefe o jefa por hogar.

## 4. Modelo y qué se reporta

- **Modelo:** logit y probit con todas las variables de la sección 3 y constante, estimados por máxima verosimilitud.
  La ecuación es `P(participa = 1) = F(b0 + b1·hijos_nv + b2·ninos_0_5 + b3·ninos_6_11 + b4·edad + b5·edad2 +
  b6·escolaridad + b7·casada + b8·union_libre + b9·sep_div_viuda + b10·rural)`, con `F` la función logística en el
  logit y la normal estándar en el probit. El modelo es lineal en el índice, no en la probabilidad.
- **Errores estándar:** agrupados por unidad primaria de muestreo (`upm`). Se comparan con los clásicos y los robustos.
- **Efectos:** efecto marginal promedio (`get_margeff(at='overall', dummy=True)`), en puntos porcentuales, con intervalo
  de confianza al 95 %. Se muestra también el efecto en la media, para ver la diferencia.
- **Pruebas (de Wald):** `hijos_nv = ninos_0_5`; `ninos_0_5 = ninos_6_11`; prueba conjunta de las tres variables de
  hijos igual a cero.
- **Comparaciones:** logit contra probit y contra mínimos cuadrados (modelo lineal de probabilidad), contando cuántas
  predicciones caen fuera de 0 a 1; modelo con y sin las variables de niños del hogar.
- **Comparación por desviación estándar:** el efecto de los hijos nacidos vivos sin los niños del hogar en el modelo
  contra el de un niño menor de 6 años, ambos multiplicados por su desviación estándar, porque los hijos van de 0 a 22 y
  los niños de 0 a 5.
- **Hogares:** cuántas mujeres sin hijos nacidos vivos viven con niños menores de 6, cuántas comparten hogar con otra mujer
  de la muestra y cuántas son trabajadoras domésticas que viven en el hogar donde trabajan, para dimensionar que los niños
  del hogar no siempre son hijos de la mujer.
- **Estabilidad:** el mismo logit con mujeres de 25 a 44 años, con efectos fijos de entidad, sin estado conyugal y sin
  escolaridad (estas dos pueden ser en parte consecuencia de tener hijos).
- **Identificación:** un DAG (notación de las notas del curso, sección 1.9) con las rutas traseras cerradas por los
  controles y las abiertas por variables no observadas y por la estructura del hogar; el estado conyugal y la
  escolaridad se tratan como posibles consecuencias de tener hijos.
- **Edad:** efecto total de un año más, combinando `edad` y `edad2`.
- **Probabilidad predicha** con 0, 1, 2 y 3 niños menores de 6.
- **Verificación:** tasa de participación contra el boletín del INEGI; efectos marginales calculados a mano;
  promedio de probabilidades predichas del logit igual a la proporción observada.

## 5. Signos esperados

| Variable | Signo | Hipótesis: por qué |
|---|---|---|
| `hijos_nv` | negativo | más hijos, más carga de cuidado |
| `ninos_0_5` | negativo, el más grande | los niños pequeños requieren más cuidado |
| `ninos_6_11` | negativo, menor que el de `ninos_0_5` | los niños en edad escolar requieren menos cuidado |
| `escolaridad` | positivo | mayor salario posible |
| `rural` | negativo | menos empleo disponible en localidades pequeñas |
| `casada`, `union_libre` | negativo | reparto de tareas en la pareja |
| `sep_div_viuda` | positivo | necesidad de ingreso propio |
| `edad`, `edad2` | positivo y negativo | la participación sube y luego baja con la edad |

## 6. Qué no se hace

- No se usa lenguaje causal.
- No se descartan faltantes sin reportarlos.
- No se comparan coeficientes de logit y probit directamente; se comparan efectos marginales.

## 7. Transparencia

- El proyecto empezó comparando hombres y mujeres; se redujo a mujeres por simplicidad. Antes de esta versión se exploraron
  los datos de mujeres, y ya se sabía que `hijos_nv` perdía fuerza al agregar los niños del hogar. Esa expectativa no es una
  predicción hecha antes de ver los datos.
- El signo esperado de `hijos_nv` (negativo) no se cumple en el modelo completo, y su coeficiente cambia de signo según
  los controles. No se cambió el signo esperado después de ver el resultado; se reporta que no es estable.
- Se agregaron después de ver los resultados, y no estaban en la ficha original: la comparación por desviación estándar
  (para responder a que los hijos y los niños se miden en escalas distintas), el conteo de mujeres sin hijos que viven con
  niños pequeños y la revisión del DAG, que al principio trataba el estado conyugal y la escolaridad sólo como controles
  previos y después los separó como posibles consecuencias de tener hijos.