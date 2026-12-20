# Réplica del S&P 500 con las 10 mayores empresas · registro previo (descriptivo)

Fecha de registro: 2026-12-21, **antes de ejecutar**. No es un contraste de hipótesis con criterios de aceptación: mide cuánto se parece una cartera de las 10 mayores empresas al S&P 500 y qué riesgo y rentabilidad tiene frente a SPY. No cuenta en Bonferroni.

## 1. Interpretación
"Las 10 mejores en cada momento" = **las 10 mayores por capitalización bursátil en cada fecha** (point-in-time), para replicar el índice con pocos valores. Si el usuario quería decir "las 10 de mejor rendimiento", es otra prueba, que no se hace aquí.

## 2. Carteras
Rebalanceo mensual con los datos del último día hábil del mes; compra al cierre de la sesión siguiente; coste 0,10 % por lado sobre la rotación.
- **Top10-cap:** las 10 mayores por capitalización, **ponderadas por capitalización entre ellas** (primaria).
- **Top10-igual:** las mismas 10, equiponderadas (descriptiva).
- **Referencia:** SPY. Si un valor deja de cotizar, se mantiene a su último precio hasta fin de mes.

## 3. Capitalización
Precio **sin ajustar** del día de la señal × acciones diluidas medias del último trimestre presentado en la SEC (primer valor presentado, vigente desde el día hábil siguiente a su presentación). Solo hay datos de la SEC desde 2010; periodo **2011-01 a 2026-10** (tramos 2011-2014, 2015-2020, 2021-2026). Se publican las 10 elegidas en fechas de muestra para que el usuario las juzgue.

## 4. Medidas
CAGR, volatilidad, Sharpe, caída máxima, beta y correlación con SPY (rentabilidades mensuales), error de seguimiento anualizado (desv. típica de la diferencia mensual × √12), rotación media mensual, cuota de las 10 en el peso del índice (aprox. por capitalización del universo con datos), por tramo y total.

## 5. Limitaciones declaradas
Capitalización aproximada (acciones medias diluidas, una clase de acciones, posibles desajustes con splits recientes); universo con datos de la SEC (empresas sin CIK no entran: puede faltar algún mega-valor deslistado); rentabilidades mensuales; sin impuestos; una sola muestra de 15 años en la que las mayores empresas tecnológicas dominaron: no extrapolable. No es una recomendación.

## Enmienda 1 (2026-12-21): capitalización corregida
Las dos primeras ejecuciones (50636895010 y 50637456115) dieron capitalizaciones imposibles por dos errores de datos (acciones medias derivadas por resta en el 4.º trimestre; precio del archivo ya ajustado por splits frente a acciones de la SEC en unidades de la fecha). La capitalización pasa a ser **precio del archivo × acciones ajustadas a unidades actuales con los splits**, con un tope de 10 billones de dólares como control de cordura. Se publican las 10 elegidas en fechas de muestra y los splits de AAPL, C, GE, NVDA, TSLA y GOOGL para verificar. Las dos primeras ejecuciones quedan como **inválidas**.
