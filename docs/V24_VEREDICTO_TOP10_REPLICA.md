# Réplica del S&P 500 con las 10 mayores empresas · resultado (descriptivo, **aproximado**)

Registro `docs/V24_TOP10_REPLICA.md` (+ enmienda 1). Resultado válido más reciente: run **50639391681** (`results/v24/v24_top10_50639391681.json`). Las tres ejecuciones anteriores quedaron invalidadas por errores de datos (`results/v24/invalidos/`).

## Aviso principal: la selección es incompleta
La capitalización se calcula solo para el 81 % de las acciones del índice (acciones de la SEC no disponibles o no interpretables para el resto). Entre las empresas más grandes por volumen **faltan**: Alphabet (GOOGL/GOOG) hasta 2021, Exxon (2011, 2015), GE (2011), Visa (2018-2021) y Berkshire (2018). Por tanto, las "10 mayores" son **las 10 mayores entre las que tienen dato**, no las 10 verdaderas. No se debe leer como una réplica exacta del índice. Las capitalizaciones que sí aparecen son plausibles (Apple 317 mil millones en 2011, 789 en 2018, 2,995 billones en 2021; Microsoft 789 en 2018).

## Resultados (neto de costes, rebalanceo mensual)
| | CAGR | Sharpe | Caída máx. mensual | Beta vs SPY | Correlación | Error de seguimiento |
|---|---|---|---|---|---|---|
| Top10 ponderadas por capitalización, 2011-2026 | 18,1 % | 0,97 | −38,6 % | 1,07 | 0,85 | 10,2 % |
| Top10 equiponderadas | 16,9 % | 0,96 | −36,4 % | 1,03 | 0,86 | 9,2 % |
| SPY | 13,8 % | 0,94 | −23,8 % | | | |

Por tramo (Top10 ponderadas / SPY): 2011-2014 11,6 % / 13,8 %; 2015-2020 23,0 % / 13,1 %; 2021-2026 17,7 % / 14,4 % (con Sharpe 0,82 frente a 1,02 y caída −38,6 % frente a −22,4 %). Rotación media 10 % mensual; las 10 representan entre el 22 % y el 35 % de la capitalización con datos.

## Lectura
- **Como réplica, es mediocre:** correlación mensual 0,85 y error de seguimiento ~10 % anual (un fondo indexado típico tiene menos de 0,1 %). Diez valores no siguen al índice de cerca; con las exclusiones, aún menos.
- **Como estrategia, no se puede concluir:** la ventaja de rentabilidad en 2015-2020 (+10 puntos anuales) viene de las grandes tecnológicas en esa etapa y coincide con las empresas que faltan o sobran por datos; en 2021-2026 el riesgo es mayor (beta 1,35, caída −38,6 %) y el Sharpe menor que el de SPY. No hay contraste estadístico ni criterios fijados; es descriptivo.
- **Concentración:** más rentabilidad en un tramo con más riesgo y más caída en otro: lo esperable de concentrar en pocos valores.

## Limitaciones
Capitalización incompleta (ver arriba) y aproximada (acciones medias diluidas del último trimestre, ajustadas por splits); universo con datos de la SEC; rentabilidades mensuales; sin impuestos; una sola muestra de 15 años dominada por las grandes tecnológicas.
