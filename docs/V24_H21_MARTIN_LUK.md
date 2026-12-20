# H21 — Aproximación mecánica a Martin Luk (pre-registro, 2026-12-20)

Escrito ANTES de ejecutar. Solo enmiendas fechadas posteriores.

## 0. Qué se prueba y qué no
Martin Luk (ganador del US Investing Championship) opera swing en líderes de fuerza relativa con **entradas en retrocesos hacia las medias de 9/21/50 EMA**, stops ajustados (mínimo del retroceso, ~1–2 %), trailing con la EMA de 9 sesiones (21/50 en tendencias fuertes) y tamaño grande por riesgo fijo (fuentes secundarias, sin verificar: financialwisdomtv, rattibha). Su operativa es **discrecional e intradía**; con datos diarios solo puede probarse una **aproximación mecánica**. Un resultado negativo NO refuta a Luk; un positivo no prueba que su método rinda igual.

## 1. Datos y universo
`sp500data snapshot-2026-11`, miembros del S&P 500 en cada fecha (incluye deslistadas), `V24_REGIMEN=2015`. Líquidas: precio ≥ 10 USD y volumen en dólares medio 60 sesiones ≥ 20 M. Señal al cierre t; entrada al cierre de t+1; costes 0,10 %/lado.

## 2. Reglas (fijas)
- **Líder (t):** cierre > EMA21 > EMA50, EMA50 > EMA50 de hace 10 sesiones, rentabilidad de 126 sesiones en el 25 % superior de los miembros ese día.
- **Disparador de retroceso (t):** líder; el mínimo de alguna de las últimas 3 sesiones ≤ 1,01 × EMA21; cierre > máximo de la sesión anterior; cierre > EMA9.
- **Stop inicial:** mínimo de las últimas 5 sesiones (en t). Riesgo = (entrada − stop)/entrada ∈ [1 %, 10 %], si no se descarta.
- **Salida:** stop tocado (mínimo ≤ stop; precio = min(apertura, stop)), o cierre < EMA9, o 60 sesiones. Una posición por valor.
- **R** = (salida/entrada − 1 − 0,002)/riesgo. Se registra también el exceso frente a SPY en el mismo periodo de tenencia.

## 3. Controles
**Placebo:** mismas fechas de entrada por mes (mismo número que las reales), líderes que cumplen el filtro de riesgo pero **sin** disparador, mismas salidas; 10 semillas.

## 4. Criterios (una hipótesis; IC 95 % por remuestreo de meses de entrada)
- A1: N ≥ 300 en 2015–2026 y R medio > 0 con límite inferior > 0.
- A2: R medio > 0 en 2015–2020 y en 2021–2026.
- A3: diferencia de R con el placebo > 0, límite inferior del IC > 0.
- A4: exceso medio frente a SPY (mismo periodo de tenencia) > 0, límite inferior > 0.
- A5: réplica 2011–2014: R medio > 0 y diferencia con el placebo > 0 (solo signo).
Si A1–A5 se cumplen solo habrá "candidata": para decir que supera al S&P 500 haría falta un test de cartera con capital y solapamientos que este test por operación no modela.

## 5. Limitaciones declaradas
Aproximación diaria de una operativa intradía discrecional; operaciones solapadas y correlacionadas entre sí; solo S&P 500 (Luk opera small/mid caps de crecimiento); los parámetros son una interpretación mía; sin look-ahead pero con la entrada al cierre siguiente (peor que su entrada intradía).

## Enmienda 1 (2026-12-20, tras la primera ejecución, run 50679268906 inválida)
La primera ejecución dio R medios NaN y un R de −1,1·10⁹ en la réplica: el filtro de riesgo 1–10 % se aplicaba con el cierre de la señal, no con el precio de entrada (cierre siguiente), de modo que había entradas con riesgo ≈ 0. Se corrige para que el filtro se aplique al riesgo real de entrada, como dice la sección 2, y se descartan precios de salida no finitos. No cambia ningún parámetro ni criterio. El resultado de esa ejecución se mueve a `results/v24/invalidos/`.
