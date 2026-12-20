# Barrido de parámetros con relación positiva con el rendimiento · registro previo

Fecha de registro: 2026-12-21, **antes de ejecutar**. Las secciones 1-7 no se editan; los cambios van como enmienda fechada al final.

## 0. Pregunta y riesgo
El usuario pide buscar algún parámetro de una empresa con relación positiva con su rendimiento en bolsa. Buscar entre muchos parámetros garantiza encontrar alguno "significativo" por azar (con 32 pruebas se esperan 1-2 falsos positivos al 5 %). Por eso el diseño separa **descubrimiento** y **replicación en periodos independientes**, corrige por multiplicidad y fija el listado de parámetros **antes** de mirar nada. Es un barrido (como `V24_ESCANEO_ANOMALIAS.md`): no cuenta en el Bonferroni de las hipótesis.

## 1. Datos
`sp500data` `snapshot-2026-11` (S&P 500 point-in-time con deslistadas) y fundamentales SEC con fecha de presentación (primer valor presentado; BPA y acciones convertidos a unidades actuales con los splits; ver enmiendas de H17 y H18/H19). Señal al último día hábil de cada mes; rentabilidad de la sesión siguiente a la señal hasta la sesión siguiente a la siguiente señal (igual que H17). Universo: miembros del S&P 500 ese día con el parámetro calculable y ≥ 30 acciones.

## 2. Parámetros (32; fijados ahora; signo = el valor tal cual, sin invertir)
**Precio y volumen (13):** rentabilidad 12 meses sin el último mes; 6 meses sin el último; 3 meses; último mes; distancia al máximo de 252 sesiones; volatilidad de 60 sesiones; rentabilidad diaria máxima de 21 sesiones; iliquidez de Amihud (60 sesiones); logaritmo del volumen en dólares (60 sesiones); precio / media de 200 sesiones − 1; volumen medio 21 / 252 sesiones; precio / media de 50 sesiones − 1; número de días al alza de 60.
**Fundamentales (13):** crecimiento interanual de ingresos; aceleración del crecimiento; margen operativo; margen bruto; variación del margen operativo; variación del margen bruto; margen neto; margen de caja operativa; dilución interanual de acciones; pasivos / activos; caja / activos; racha de trimestres con crecimiento ≥ 20 %; ROA (beneficio neto TTM / activos).
**Valoración y tamaño (6):** rentabilidad por beneficios (E/P, TTM); rentabilidad por ventas (S/P); rentabilidad por caja operativa (TTM / capitalización); devengos ((beneficio − caja operativa) TTM / activos); logaritmo de la capitalización; rotación de activos (ingresos TTM / activos).

## 3. Medidas
Por parámetro y mes: **coeficiente de información** (correlación de Spearman entre el parámetro y la rentabilidad del mes siguiente) y la diferencia de rentabilidad media entre el quintil superior y el inferior (**spread Q5 − Q1**, equiponderado, sin costes). Por periodo: media, estadístico t (media / desviación × √n) y p bilateral (aprox. normal).

## 4. Periodos
**Descubrimiento: 2015-2020** (72 meses). **Replicación 1: 2021-2026** (69 meses). **Replicación 2: 2011-2014** (48 meses, menor cobertura de fundamentales; solo comprobación de signo).

## 5. Reglas de decisión (fijadas antes)
1. **Candidato:** parámetro cuyo p bilateral en el descubrimiento pasa **Benjamini-Hochberg con q = 5 %** sobre los 32 contrastes.
2. **Replicado:** candidato con el **mismo signo** en la replicación 1, p unilateral < 0,05/(nº de candidatos) en la replicación 1, y mismo signo del IC y del spread en la replicación 2.
3. **Relación positiva robusta:** replicado, con IC medio y spread positivos en los tres periodos y spread medio ≥ 0,20 % mensual en descubrimiento y replicación 1.
4. Si ninguno cumple: "no hay evidencia". Se informan además los cinco parámetros con mayor |t| de cada periodo, sin interpretarlos como hallazgos.

## 6. Limitaciones declaradas
Sesgo de supervivencia en fundamentales (cobertura 51-83 % de miembros; se pierden deslistadas, sobre todo malas empresas); capitalización y valoración aproximadas (acciones medias diluidas ajustadas por splits); solo S&P 500 (grandes empresas); spreads brutos sin costes (un parámetro útil debería rendir tras costes: se comprobaría en una hipótesis aparte); los periodos de replicación son cortos (48-69 meses) y los meses no son independientes en rachas; los 32 parámetros son los que se me ocurrieron, no todos los posibles.

## 7. Qué NO se hará
Añadir parámetros o cambiar umbrales tras ver resultados; invertir el signo de un parámetro para hacerlo "positivo"; presentar un candidato no replicado como hallazgo; recomendar operar con él.
