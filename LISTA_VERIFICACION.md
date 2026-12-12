# Lista de verificación antes de entregar

Lista de reproducibilidad del curso, recorrida. `[x]` = comprobado. `[ ]` = lo debe marcar el equipo.

## 1. El cuaderno corre

- [x] Se ejecutó de principio a fin con *Restart & Run All* (`jupyter nbconvert --execute`) en una copia limpia del repositorio.
- [x] Las rutas son relativas (`../datos/`, `../resultados/`).
- [x] Los datos están en el repositorio (`datos/enoe_sdemt_2026t3_columnas.csv.gz`).

## 2. El ambiente está declarado

- [x] `requirements.txt` con versiones exactas (`==`).
- [x] Versión de Python anotada (3.12).
- [x] No hay procesos aleatorios, así que no se necesita semilla. Se dice en el README.

## 3. Los datos son los que se cree

- [x] El número de observaciones que usa el modelo (88,167) es el que se reporta.
- [x] Los faltantes se cuentan y se reportan (escolaridad 230, estado conyugal 14, hijos 2; algunas mujeres tienen más
      de uno, así que en total se quitan 243).
- [x] Las variables 0/1 se definen con una condición explícita y la categoría de comparación está nombrada (soltera).
- [x] Logit y probit se estiman con la misma muestra.

## 4. El estimador es el que se quería

- [x] No se incluyen todas las categorías de estado conyugal junto con la constante.
- [x] Errores estándar agrupados por unidad primaria de muestreo, comparados con los clásicos y los robustos.
- [x] Se reporta el efecto marginal promedio y se dice por qué no el efecto en la media.
- [x] Se compara con la alternativa obvia (mínimos cuadrados) y se muestra su limitación (predicciones fuera de 0 a 1).
- [x] El efecto de la edad se calcula combinando `edad` y `edad2`, no por separado.

## 5. Hay verificación independiente

- [x] Contra un número publicado: tasa de participación contra el boletín del INEGI.
- [x] Dos cálculos que deben coincidir: efecto marginal de `statsmodels` contra el calculado a mano.
- [x] Una propiedad matemática: en el logit, promedio de probabilidades predichas igual a la proporción observada.

## 6. Signos y magnitudes

- [x] Los signos esperados están en la ficha y se comparan con los estimados. El de `hijos_nv` no coincide y además no es
      estable; se discute con el DAG.
- [x] Las magnitudes son razonables: probabilidades predichas entre 0.07 y 0.94.

## 7. Uso de inteligencia artificial

- [x] Se declara en qué se usó.
- [x] Las referencias se abrieron y verificaron.
- [x] Ningún número viene del asistente.
- [ ] **Cada integrante puede explicar cada parte del código.** Lo marca cada integrante.

## Pendientes antes de entregar

- [ ] Confirmar la tabla de contribuciones del README.
- [ ] Enviar el correo con nombres, números de cuenta y la liga https://github.com/alejandro0109005-gif/Econometr-a-Proyecto.
