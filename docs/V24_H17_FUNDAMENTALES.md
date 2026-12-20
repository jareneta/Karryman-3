# H17 · ¿Predicen los buenos fundamentales el éxito de la acción en bolsa? · registro previo

Fecha de registro: 2026-12-20, **antes de ejecutar H17**. Las secciones 1-8 no se editan; los cambios van como enmienda fechada al final.

## 0. Pregunta
El usuario pide medir la relación entre **fundamentales buenos** y el **éxito posterior de la acción**. H17 contrasta si las acciones del S&P 500 con mejores fundamentales (publicados y ya públicos) rinden más que el resto en los meses siguientes, y si una cartera de ellas supera al índice. Es un estudio de factor "calidad/crecimiento" con datos de la SEC; **no usa la valoración (PER, precio/ventas)**: no es posible hacerlo bien con los datos disponibles (ver §8).

## 1. Datos y universo
- Precios: `sp500data` `snapshot-2026-11` (S&P 500 point-in-time con deslistadas, ajustados por dividendos y splits), hasta 2026-10-30.
- Fundamentales: SEC EDGAR XBRL (`companyfacts`) con la **fecha de presentación**; se usa el **primer valor presentado** (no el reexpresado) y cada dato solo desde el **día hábil siguiente a su presentación**; caduca a los 140 días (`sec_fundamentals.fund_features`).
- Universo en cada fecha: miembros del S&P 500 ese día con ≥ 6 criterios evaluables (§2) y datos vigentes. Las empresas sin CIK en la SEC (sobre todo deslistadas) **quedan fuera**; la cobertura se informa por separado (activas / deslistadas).

## 2. Puntuación de fundamentales (parámetros fijados ahora; sin optimizar)
Ocho criterios binarios, con los datos trimestrales públicos más recientes:
1. crecimiento interanual de ingresos ≥ 10 %;
2. margen operativo ≥ 10 %;
3. beneficio neto positivo;
4. flujo de caja operativo positivo;
5. BPA diluido creciente (positivo y ≥ el del mismo trimestre del año anterior, o vuelta a positivo);
6. dilución de acciones ≤ 2 % interanual;
7. calidad de beneficios: beneficio neto no mayor que el flujo de caja operativo;
8. margen operativo no menor que el del mismo trimestre del año anterior.
**Puntuación = criterios cumplidos / criterios evaluables.** Quintiles por el rango percentil de la puntuación en cada fecha (Q5 = percentil > 80 %; Q1 = ≤ 20 %; los empates quedan del lado que dicta el rango medio).

## 3. Cartera y ejecución
Rebalanceo mensual: señal con los datos del último día hábil de cada mes t; compra al **cierre de la sesión siguiente** y se mantiene hasta el cierre de la sesión siguiente al siguiente rebalanceo. **Equiponderada**; si un valor deja de cotizar, se mantiene a su último precio hasta el fin del mes. Coste 0,10 % por lado sobre la rotación. Referencias: universo equiponderado (mismas acciones puntuadas) y SPY.

## 4. Periodos
Régimen **2015** (decisión del usuario): señales de 2015-01 a 2026-09 (la última rentabilidad llega a 2026-10-30), tramos **S1 2015-2020** y **S2 2021-2026**.

## 5. Criterios (fijados antes; diecisiete hipótesis en esta fase, Bonferroni k = 17: nivel IC 99,71 %; p < 0,05/17)
- **F1 (los buenos fundamentales rinden más).** Exceso mensual medio de Q5 sobre el universo equiponderado **> 0 en S1 y en S2**, y en el periodo completo el IC (remuestreo de meses) tiene límite inferior > 0, **neto de costes**.
- **F2 (la puntuación ordena).** Coeficiente de información medio (correlación de Spearman mensual entre puntuación y rentabilidad del mes siguiente) > 0 en S1 y S2, y Q5 − Q1 > 0 en ambos.
- **F3 (no es azar).** Valor p < 0,05/17 frente a 1.000 carteras aleatorias del mismo tamaño que Q5 cada mes.
- **"Los buenos fundamentales predicen el éxito"** si cumple F1, F2 y F3.
- **"Supera al S&P 500"** solo si, además, la CAGR neta de Q5 > la de SPY en el periodo completo, el IC de la diferencia mensual Q5 − SPY tiene límite inferior > 0 y su Sharpe ≥ el de SPY.
- Si no cumple: "no hay evidencia"; sin variantes.

## 6. Descriptivo (no decide)
Contraste por criterio (cumple / no cumple); éxito medido como "rendir más que SPY en el mes" (tasa en Q5, Q1 y todo el universo); cobertura por mes; Q5 sin costes; Q5 con puntuación calculada solo con ≥ 7 criterios evaluables.

## 7. Limitaciones declaradas
Sesgo de supervivencia en los fundamentales: la SEC solo mapea ticker→CIK de empresas actuales, por lo que se pierden muchas deslistadas (quebradas o adquiridas), sobre todo las de peor calidad; esto **favorece a las acciones de baja calidad en la comparación y puede ocultar un efecto real**. Sin valoración: unos buenos fundamentales pueden estar ya en el precio. Umbrales convencionales y arbitrarios. Etiquetas XBRL heterogéneas (bancos y aseguradoras sin margen bruto/operativo comparable). Datos de un tercero sin licencia clara. Solo S&P 500 (empresas grandes). Una sola muestra de 12 años.

## 8. Qué NO se hará
Cambiar umbrales, criterios o cortes tras ver resultados; elegir el criterio individual "mejor" como primario; añadir valoración a posteriori; presentar el descriptivo como evidencia.

## Enmienda 1 (2026-12-20, antes de ejecutar H17)
Una prueba con datos sintéticos mostró que con tantos empates en la puntuación (ocho criterios binarios) el corte por rango percentil medio puede dejar vacío el quintil superior. **Q5 = puntuación ≥ el percentil 80 de esa fecha; Q1 = puntuación ≤ el percentil 20; los empates en el corte entran en el grupo** (los grupos pueden superar el 20 % del universo). No cambia criterios, umbrales ni periodos. Se informa el tamaño medio de Q5 y del universo.

## Enmienda 2 (2026-12-21): errores de datos corregidos y H17 repetida
Se detectaron dos errores **de datos, no de criterios**: (1) las acciones medias se trataban como un flujo y el 4.º trimestre se derivaba como anual − 9 meses (sin sentido); (2) el BPA y las acciones presentados por la SEC están en las unidades de su fecha (sin ajustar por splits posteriores), por lo que las variaciones interanuales cruzaban splits de forma errónea. Corrección: acciones por trimestre sin restas y BPA/acciones convertidos a unidades actuales con los splits del propio archivo de precios. Criterios, umbrales y periodos **no cambian**; el resultado original (run 50628291134) queda como **superado**.
