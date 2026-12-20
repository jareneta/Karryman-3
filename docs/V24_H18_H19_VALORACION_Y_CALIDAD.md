# H18 (calidad a precio razonable) y H19 (calidad de beneficios) · registro previo

Fecha de registro: 2026-12-20, **antes de ejecutar H18 y H19**. Las secciones 1-8 no se editan; los cambios van como enmienda fechada al final. Se prueban a la vez: **Bonferroni con k = 19** para ambas (nivel IC 99,74 %; p < 0,05/19).

## 0. Origen
Tras H17 (`docs/V24_VEREDICTO_H17.md`: la puntuación de ocho criterios no predice), el usuario pide probar las dos vías abiertas:
- **H18:** añadir la **valoración**: ¿rinden más las empresas de buena calidad que además están baratas?
- **H19:** aislar la **calidad de beneficios** (que el beneficio esté respaldado por caja), el único criterio que se acercó a la significación en H17. **H19 se eligió mirando un resultado descriptivo de H17 en 2015-2026: dentro de ese periodo está seleccionada a posteriori**; la evidencia independiente es la réplica en 2011-2014, que ninguna prueba previa ha visto con estos datos.

## 1. Datos (como H17, ampliados)
`sp500data` `snapshot-2026-11` y fundamentales SEC con fecha de presentación, **primer valor presentado**, disponibles desde el día hábil siguiente. Para valorar se usa el **precio sin ajustar** (cierre real) del día de la señal y las acciones medias diluidas del último trimestre presentado (ambos en las unidades vigentes en esa fecha, para evitar el desajuste de los splits). Empresas sin CIK en la SEC quedan fuera (cobertura informada). Periodos: **2015-01 a 2026-10** (S1 2015-2020, S2 2021-2026) y **réplica 2011-01 a 2014-12**.

## 2. Variables (calculadas con los últimos cuatro trimestres consecutivos publicados, TTM)
- Rentabilidad por beneficios = beneficio neto TTM / (precio sin ajustar × acciones diluidas). Solo se define con beneficio neto TTM > 0.
- Rentabilidad por ventas = ingresos TTM / capitalización.
- Devengos = (beneficio neto TTM − flujo de caja operativo TTM) / activos totales del último balance. **Menos devengos = mejor calidad de beneficios.**
- Puntuación de calidad: la de H17 (ocho criterios), con el mismo corte Q5 (≥ percentil 80, empates incluidos).

## 3. Carteras y ejecución (igual que H17)
Rebalanceo mensual con los datos del último día hábil del mes; compra al cierre de la sesión siguiente; equiponderada; coste 0,10 % por lado sobre la rotación; si un valor deja de cotizar se mantiene a su último precio hasta fin de mes. Referencias: universo puntuado (acciones con la variable calculable) equiponderado y SPY.
- **H18:** cartera **Calidad+Barata** = Q5 de calidad **y** rentabilidad por beneficios ≥ la mediana de las acciones del universo con beneficios positivos ese día.
- **H19:** cartera **Menos devengos** = quintil con menores devengos (≤ percentil 20) del universo con devengos calculables.

## 4. Criterios (fijados antes)
**H18 (solo 2015-2026):**
- **V1:** exceso mensual medio de Calidad+Barata sobre el universo puntuado **> 0 en S1 y en S2**, y en el periodo completo el IC (remuestreo de meses, nivel 99,74 %) tiene límite inferior > 0, neto de costes.
- **V2 (la valoración aporta):** Calidad+Barata − (Q5 de calidad **no** barata) > 0 en S1 y en S2.
- **V3:** p < 0,05/19 frente a 1.000 carteras aleatorias del mismo tamaño tomadas del universo puntuado cada mes.
- **"Calidad a precio razonable rinde más"** si cumple V1, V2 y V3; **"supera al S&P 500"** si además su CAGR neta > la de SPY, el IC de Calidad+Barata − SPY tiene límite inferior > 0 y su Sharpe ≥ el de SPY.

**H19:**
- **A1 (2015-2026):** exceso mensual medio de Menos devengos sobre su universo **> 0 en S1 y en S2**, con IC (99,74 %) del periodo completo con límite inferior > 0, neto de costes.
- **A2 (réplica 2011-2014, independiente):** exceso mensual medio > 0 con IC al 95 % (un único contraste) con límite inferior > 0.
- **A3:** p < 0,05/19 frente a 1.000 carteras aleatorias del mismo tamaño en 2015-2026.
- **"Existe prima por calidad de beneficios"** si cumple A1, A2 y A3; **"supera al S&P 500"** con la misma condición adicional que H18.
- Si no cumplen: "no hay evidencia"; sin variantes.

## 5. Descriptivo (no decide)
H18: Calidad+Barata sin costes; Q5 de calidad no barata; quintil más barato por rentabilidad por beneficios y por ventas (sin calidad); réplica 2011-2014 de H18. H19: quintil con más devengos; spread; cobertura por mes.

## 6. Limitaciones declaradas
Sesgo de supervivencia en los fundamentales (la SEC solo asocia ticker→empresa para empresas actuales; se pierden muchas deslistadas y las de peor calidad), que **favorece a las malas empresas y puede ocultar un efecto real**; las acciones medias del trimestre pueden diferir de las vigentes si hay un split entre cierre del trimestre y la señal; la capitalización solo cuenta una clase de acciones; devengos con etiquetas XBRL heterogéneas (bancos y aseguradoras no comparables); solo S&P 500; datos de un tercero sin licencia clara; H19 está seleccionada a posteriori en 2015-2026; la réplica 2011-2014 son solo 48 meses y la cobertura de fundamentales es menor al inicio.

## 7. Qué NO se hará
Cambiar umbrales, cortes o variables tras ver resultados; elegir la mejor de las variantes descriptivas como primaria; añadir más hipótesis a esta ronda; presentar el descriptivo como evidencia.

## 8. Entregables
`docs/V24_VEREDICTO_H18_H19.md` y `results/v24/v24_fund2_*.json`.

## Enmienda 1 (2026-12-21): errores de datos corregidos y H18/H19 repetidas
Mismos errores que en la enmienda 2 de H17, más uno específico de la valoración: el precio del archivo (`close`) **no es "sin ajustar"**: ya está ajustado por splits a las unidades actuales, mientras que las acciones de la SEC están en las unidades de la fecha. Corrección: acciones (y BPA) convertidas a unidades actuales con los splits posteriores a su fecha de presentación; capitalización = precio del archivo × acciones ajustadas. Criterios, umbrales y periodos **no cambian**. Los resultados originales (run 50634827543) y el rerun parcial (50637463512) quedan como **superados**; H19 (que no usa acciones) no debería cambiar.
