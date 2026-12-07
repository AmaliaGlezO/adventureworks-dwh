# Tarea #3 — Diseño de la solución analítica

## 9.1 Consultas analíticas

Las consultas siguientes explican cómo se obtendrá la información para responder las decisiones principales D2 y D10. Los nombres corresponden al modelo dimensional diseñado en la Tarea 2.

### Consulta 1 — Evaluación de una oferta especial

**Pregunta de negocio:** ¿Qué productos presentan un incremento de ventas e ingreso neto suficiente para justificar el lanzamiento de una oferta especial, y qué porcentaje de descuento puede utilizarse sin afectar negativamente el margen bruto?

**Decisión asociada:** D2 — Lanzar una oferta especial para un producto.

**Hechos utilizados:**

- `Fact_Ventas_Ofertas`
- `Fact_Inventario_Rentabilidad`, opcional, para confirmar disponibilidad del producto

**Dimensiones utilizadas:**

- `Dim_Tiempo`
- `Dim_Producto`
- `Dim_Territorio`
- `Dim_Oferta_Especial`

**Medidas:**

- Unidades vendidas
- Ingreso bruto
- Monto del descuento
- Ingreso neto
- Costo total vendido
- Margen bruto
- Porcentaje de margen bruto
- Tasa de descuento promedio
- Variación de unidades vendidas
- Unidades disponibles en inventario

**Filtros:**

- Producto terminado: `es_producto_terminado = true`
- Producto vigente en la fecha del análisis
- Período anterior y período promocional definidos
- Territorio opcional
- Categoría o subcategoría opcional
- Exclusión de registros con `orderqty <= 0`
- Exclusión de descuentos menores que cero o mayores que uno
- Exclusión de productos con datos insuficientes de costo o precio

**Agrupaciones:**

- `categoria`
- `subcategoria`
- `productid`
- `nombre_producto`
- `territoryid` o `nombre_territorio`
- `periodo` o `fecha`
- `specialofferid` y `tipo_oferta`, cuando se compare una oferta activa con otra

**Cálculos:**

- `ingreso_bruto = SUM(orderqty * unitprice)`
- `monto_descuento = SUM(ingreso_bruto * unitpricediscount)`
- `ingreso_neto = SUM(ingreso_bruto - monto_descuento)`
- `costo_total_vendido = SUM(orderqty * costo_estandar)`
- `margen_bruto = ingreso_neto - costo_total_vendido`
- `% margen_bruto = margen_bruto / NULLIF(ingreso_neto, 0) * 100`
- `tasa_descuento = monto_descuento / NULLIF(ingreso_bruto, 0) * 100`
- `variacion_unidades = (unidades_actuales - unidades_base) / NULLIF(unidades_base, 0) * 100`

**Período de análisis:**

- Período base: doce meses anteriores al inicio de la posible oferta.
- Período promocional: duración real de la oferta propuesta.
- Comparación posterior: mismo número de días inmediatamente después de finalizar la oferta.
- Para análisis estacionales, el período puede compararse con el mismo período del año anterior.

**Resultado esperado:**

- Una tabla por producto con unidades vendidas antes y durante la oferta.
- Incremento o decremento de unidades vendidas.
- Ingreso neto, margen bruto y porcentaje de margen antes y durante la oferta.
- Porcentaje de descuento aplicado.
- Identificación de los productos cuyo incremento compensa la reducción del margen.
- Recomendación ordenada: ofertar, no ofertar o realizar una prueba piloto.

**Consulta SQL de referencia:**

```sql
SELECT
    p.categoria,
    p.subcategoria,
    p.productid,
    p.nombre_producto,
    SUM(v.unidades_vendidas) AS unidades_vendidas,
    SUM(v.ingreso_bruto) AS ingreso_bruto,
    SUM(v.monto_descuento) AS monto_descuento,
    SUM(v.ingreso_neto) AS ingreso_neto,
    SUM(v.margen_bruto) AS margen_bruto,
    CASE
        WHEN SUM(v.ingreso_neto) = 0 THEN NULL
        ELSE (SUM(v.margen_bruto) / SUM(v.ingreso_neto)) * 100
    END AS porcentaje_margen_bruto
FROM fact_ventas_ofertas v
JOIN dim_producto p
    ON p.sk_producto = v.sk_producto
JOIN dim_tiempo t
    ON t.sk_fecha = v.sk_fecha
JOIN dim_oferta_especial o
    ON o.sk_oferta = v.sk_oferta
WHERE t.fecha BETWEEN '2025-01-01' AND '2025-12-31'
  AND p.es_producto_terminado = true
  AND v.unidades_vendidas > 0
  AND o.es_con_descuento = true
GROUP BY
    p.categoria,
    p.subcategoria,
    p.productid,
    p.nombre_producto
ORDER BY margen_bruto DESC;
```

> Nota: la base actual no contiene filas en `sales.salesorderdetail`, `sales.salesorderheader`, `sales.specialoffer` ni `sales.specialofferproduct`. Por esta razón, la consulta puede implementarse posteriormente, pero no puede ejecutarse todavía con datos reales de ventas y promociones.

---

### Consulta 2 — Identificación de productos con exceso de inventario

**Pregunta de negocio:** ¿Qué productos tienen inventario elevado, baja rotación o costo/precio cero y deberían evaluarse para descontinuar su producción o reducir su stock?

**Decisión asociada:** D10 — Descontinuar la producción de un producto.

**Hechos utilizados:**

- `Fact_Inventario_Rentabilidad`
- `Fact_Ventas_Ofertas`, opcional, para comparar ventas del período

**Dimensiones utilizadas:**

- `Dim_Producto`
- `Dim_Tiempo`
- `Dim_Territorio`, opcional, cuando el análisis sea por ubicación comercial

**Medidas:**

- Unidades de stock
- Valor del inventario
- Unidades vendidas del período
- Margen bruto del período
- Índice de rotación
- Promedio de ventas mensuales
- Meses estimados de cobertura
- Variación de unidades vendidas

**Filtros:**

- Fecha de corte definida
- Estado del producto: vigente, fin de venta o descontinuado
- Productos terminados
- Stock mayor que cero
- Productos que superen el umbral de exceso configurado
- Excluir valores negativos de cantidad
- Mantener productos con costo/precio cero y marcar su bandera de control

**Agrupaciones:**

- `categoria`
- `subcategoria`
- `productid`
- `nombre_producto`
- `fecha_corte`
- `anio`
- `trimestre`
- `mes`

**Cálculos:**

- `unidades_stock = SUM(quantity)`
- `valor_inventario = SUM(unidades_stock * costo_estandar)`
- `unidades_vendidas_periodo = SUM(unidades_vendidas)`
- `promedio_ventas_mensual = unidades_vendidas_periodo / meses_periodo`
- `meses_cobertura = unidades_stock / NULLIF(promedio_ventas_mensual, 0)`
- `indice_rotacion = unidades_vendidas_periodo / NULLIF(unidades_stock, 0)`
- `% variacion = (ventas_actuales - ventas_base) / NULLIF(ventas_base, 0) * 100`

**Período de análisis:**

- Fecha de corte actual
- Últimos seis o doce meses para calcular ventas promedio
- Comparación con el mismo período del año anterior
- Se puede realizar mensualmente para observar tendencias

**Resultado esperado:**

- Lista de productos con alto stock y baja rotación.
- Valor económico del inventario inmovilizado.
- Meses estimados de cobertura.
- Identificación de productos sin movimientos o con ventas decrecientes.
- Identificación de productos con costo/precio cero.
- Recomendación: mantener, promover, reducir stock o evaluar descontinuación.

**Consulta SQL de referencia:**

```sql
SELECT
    p.categoria,
    p.subcategoria,
    p.productid,
    p.nombre_producto,
    SUM(i.unidades_stock) AS unidades_stock,
    SUM(i.valor_inventario) AS valor_inventario,
    SUM(i.unidades_vendidas_periodo) AS unidades_vendidas_periodo,
    CASE
        WHEN SUM(i.unidades_stock) = 0 THEN NULL
        ELSE SUM(i.unidades_vendidas_periodo) / SUM(i.unidades_stock)
    END AS indice_rotacion
FROM fact_inventario_rentabilidad i
JOIN dim_producto p
    ON p.sk_producto = i.sk_producto
JOIN dim_tiempo t
    ON t.sk_fecha = i.sk_fecha
WHERE t.fecha = '2025-12-31'
  AND p.es_producto_terminado = true
  AND i.unidades_stock > 0
GROUP BY
    p.categoria,
    p.subcategoria,
    p.productid,
    p.nombre_producto
ORDER BY indice_rotacion ASC,
         unidades_stock DESC;
```

Los resultados reales permitirán priorizar productos con alta disponibilidad física y baja salida comercial.

---

### Consulta 3 — Comparación entre productos similares

**Pregunta de negocio:** ¿Cómo se compara un producto seleccionado frente a otros productos de su misma subcategoría en ventas, margen e inventario?

**Dimensiones utilizadas:**

- `Dim_Producto`
- `Dim_Tiempo`
- `Dim_Territorio`

**Hechos utilizados:**

- `Fact_Ventas_Ofertas`
- `Fact_Inventario_Rentabilidad`

**Medidas:**

- Unidades vendidas
- Ingreso neto
- Margen bruto
- Porcentaje de margen
- Stock disponible
- Índice de rotación

**Filtros:**

- Misma subcategoría que el producto seleccionado
- Período común de análisis
- Territorio opcional
- Productos con unidades vendidas mayores que cero

**Agrupaciones:**

- `subcategoria`
- `productid`
- `nombre_producto`
- `periodo`

**Cálculos:**

- Ranking de unidades vendidas
- Ranking de margen bruto
- Ranking de índice de rotación
- Promedio de la subcategoría
- Diferencia porcentual frente al promedio

**Período de análisis:**

- Últimos doce meses o período definido por la organización

**Resultado esperado:**

- Comparación visible entre el producto seleccionado y sus sustitutos o artículos similares.
- Identificación de si el producto tiene mejor o peor rotación que el promedio.
- Apoyo para decidir promoción, mantenimiento o descontinuación.

---

## 9.2 Diseño de los paneles de control

Los paneles se diseñan conceptualmente para que los usuarios puedan tomar las decisiones D2 y D10 sin modificar directamente las tablas de datos. Ambos deben permitir combinar filtros de tiempo, producto y territorio, y presentar siempre el período seleccionado y el origen de los indicadores.

### Panel 1 — Evaluación de ofertas especiales (D2)

**Objetivo:** Identificar qué productos pueden beneficiarse de una oferta especial y determinar si el incremento esperado en unidades e ingreso neto compensa la reducción del margen.

**Preguntas de negocio que responde:**

- ¿Qué productos presentan la mejor combinación de ventas e margen bruto?
- ¿Qué producto tiene oportunidad de aumentar su demanda mediante una promoción?
- ¿Qué nivel de descuento mejora las unidades vendidas sin llevar el margen por debajo del límite definido?
- ¿Qué territorios responden mejor a una promoción?
- ¿Qué oferta ha obtenido mejores resultados en productos similares?
- ¿Existe stock suficiente para respaldar el aumento de demanda?

**KPIs incluidos:**

- Variación de unidades vendidas: principal indicador del impacto de la promoción.
- Ingreso neto: mide la facturación real después del descuento.
- Margen bruto: representa la contribución económica después del costo estándar.
- Porcentaje de margen bruto: permite comparar productos con diferentes volúmenes.
- Tasa de descuento promedio: muestra la intensidad promocional aplicada.
- Unidades disponibles: confirma que exista inventario suficiente.
- Días o meses con ventas: permiten evaluar la estabilidad del resultado.

**Dimensiones:**

- `Dim_Tiempo`: período anterior, período promocional y período posterior.
- `Dim_Producto`: categoría, subcategoría y producto.
- `Dim_Territorio`: grupo regional, país/región y territorio.
- `Dim_Oferta_Especial`: tipo, categoría, descripción y porcentaje de descuento.

**Filtros:**

- Rango de fechas con selección inicio–fin.
- Año, trimestre y mes.
- Categoría y subcategoría.
- Producto o lista de productos.
- Territorio, país o región.
- Tipo y categoría de oferta.
- Porcentaje de descuento mínimo y máximo.
- Comparación con período anterior.
- Exclusión de productos con margen o costo insuficientemente definido.

**Visualizaciones:**

1. **Tarjetas principales:** unidades vendidas, ingreso neto, margen bruto, porcentaje de margen y tasa de descuento.
2. **Gráfico de líneas:** unidades vendidas e ingreso neto por mes; permite comparar el período base con el período promocional.
3. **Gráfico de barras:** productos ordenados por variación de unidades vendidas o margen bruto.
4. **Gráfico combinado:** unidades vendidas y margen porcentual por nivel de descuento.
5. **Mapa o gráfico territorial:** ingreso neto y variación de unidades por territorio.
6. **Tabla de decisión:** producto, stock disponible, unidades anteriores, unidades nuevas, ingreso neto, margen y recomendación.
7. **Semáforo:** verde para oferta viable, amarillo para prueba piloto y rojo para no ofertar.

**Distribución de los elementos:**

- Parte superior: título, período seleccionado, filtros principales y botón de comparación.
- Columna izquierda: filtros de producto, categoría, territorio y oferta.
- Zona central superior: cuatro o cinco tarjetas con KPIs principales.
- Centro: serie temporal de unidades vendidas e ingreso neto.
- Parte derecha: ranking de productos con mayor incremento.
- Parte inferior: tabla de detalle y semáforo de recomendación.

**Interacción esperada:**

- Al seleccionar un producto se deben actualizar todas las demás visualizaciones.
- La selección de una categoría debe limitar los productos disponibles.
- El usuario podrá cambiar el rango de fechas sin alterar los cálculos.
- Al seleccionar un territorio se actualizarán los KPIs territoriales.
- Al pasar el cursor sobre una barra o punto se mostrará el valor exacto y la variación porcentual.
- Al seleccionar una fila se podrán comparar dos descuentos distintos.
- El panel deberá permitir exportar la tabla de decisión.

**Mockup conceptual:**

```mermaid
%%{init: {"theme": "neutral", "flowchart": {"curve": "basis", "nodeSpacing": 24, "rankSpacing": 32}}}%%
flowchart TB
    A["Filtros: fecha, categoría, producto, territorio y oferta"]

    subgraph KPIs["Indicadores principales"]
        B1["Unidades vendidas"]
        B2["Ingreso neto"]
        B3["Margen bruto"]
        B4["% margen bruto"]
        B5["Tasa de descuento"]
    end

    subgraph Central["Análisis de D2"]
        C1["Línea: ventas y ingreso por mes"]
        C2["Barras: variación por producto"]
        C3["Mapa o barras: resultado por territorio"]
    end

    subgraph Detalle["Tabla de decisión"]
        D1["Producto / stock / ventas base / ventas oferta / margen / recomendación"]
    end

    A --> KPIs
    KPIs --> Central
    Central --> Detalle
```

**Criterio visual de decisión:**

- Verde: incrementa unidades y mantiene el margen mínimo requerido.
- Amarillo: requiere una prueba piloto o no hay suficiente evidencia.
- Rojo: reduce margen o unidades sin compensación suficiente.

> Limitación actual: el panel D2 no puede mostrar resultados reales hasta que existan registros en las tablas de ventas y ofertas. Su estructura puede implementarse desde el modelo dimensional antes de disponer de datos reales.

---

### Panel 2 — Inventario y descontinuación de productos (D10)

**Objetivo:** Identificar productos con exceso de inventario, baja rotación y riesgo de descontinuación para apoyar decisiones operativas y comerciales.

**Preguntas de negocio que responde:**

- ¿Qué productos tienen mayor stock disponible?
- ¿Cuál es el valor de inventario inmovilizado?
- ¿Qué productos presentan baja rotación?
- ¿Cuántos meses de cobertura tiene cada producto?
- ¿Qué productos tienen costo o precio en cero?
- ¿La caída de ventas hace recomendable descontinuar un producto?
- ¿Qué productos pueden mantenerse, promocionar o retirar?

**KPIs incluidos:**

- Unidades totales en stock.
- Valor del inventario al costo estándar.
- Índice de rotación.
- Meses de cobertura.
- Unidades vendidas en el período.
- Margen bruto del período.
- Variación de unidades vendidas.
- Cantidad de productos con costo o precio cero.

**Dimensiones:**

- `Dim_Producto`: categoría, subcategoría, producto y estado de ciclo de vida.
- `Dim_Tiempo`: fecha de corte, año, trimestre y mes.
- `Dim_Territorio`, opcional: permite revisar inventario o ventas asociadas a territorio.

**Filtros:**

- Fecha de corte.
- Rango de meses para evaluar ventas promedio.
- Categoría y subcategoría.
- Producto específico.
- Estado de ciclo de vida.
- Rango mínimo de stock.
- Índice máximo de rotación.
- Meses mínimos o máximos de cobertura.
- Activación del indicador de costo/precio cero.

**Visualizaciones:**

1. **Tarjetas principales:** unidades totales, valor inmovilizado, rotación global y productos en riesgo.
2. **Gráfico de dispersión:** eje X = índice de rotación y eje Y = unidades en stock; permite identificar casos críticos.
3. **Gráfico de barras:** productos con mayor stock disponible.
4. **Gráfico de barras:** valor de inventario por categoría o subcategoría.
5. **Tabla de priorización:** stock, ventas, rotación, cobertura, costo/precio cero y recomendación.
6. **Gráfico de tendencia:** unidades vendidas y stock por mes.
7. **Semáforo:** mantener, promocionar, reducir o evaluar descontinuación.

**Distribución de los elementos:**

- Parte superior: fecha de corte, período de análisis y filtros principales.
- Columna izquierda: categorías, subcategorías y estados de ciclo de vida.
- Zona central superior: KPIs de stock, valor, rotación y cobertura.
- Centro: gráfico de dispersión entre stock y rotación.
- Parte derecha: ranking de productos con mayor inventario.
- Parte inferior: tendencia mensual y tabla de prioridad de descontinuación.

**Interacción esperada:**

- Al elegir una categoría se actualizarán las subcategorías y productos disponibles.
- Al seleccionar un producto se mostrará su tendencia de ventas e inventario.
- La fecha de corte cambiará el stock y el valor del inventario.
- El usuario podrá ajustar el umbral de rotación y meses de cobertura.
- Los puntos críticos podrán abrir una tabla con detalles del producto.
- El panel permitirá alternar entre valor monetario y unidades físicas.
- Los filtros deberán marcar explícitamente los productos con costo/precio cero.

**Mockup conceptual:**

```mermaid
%%{init: {"theme": "neutral", "flowchart": {"curve": "basis", "nodeSpacing": 24, "rankSpacing": 32}}}%%
flowchart TB
    A["Filtros: fecha de corte, categoría, subcategoría y estado"]

    subgraph KPIs["Indicadores principales"]
        B1["Unidades en stock"]
        B2["Valor del inventario"]
        B3["Índice de rotación"]
        B4["Meses de cobertura"]
        B5["Productos con costo/precio cero"]
    end

    subgraph Central["Análisis de D10"]
        C1["Dispersión: stock versus rotación"]
        C2["Barras: mayor stock por producto"]
        C3["Líneas: stock y ventas por mes"]
    end

    subgraph Detalle["Tabla de descontinuación"]
        D1["Producto / stock / rotación / cobertura / valor / recomendación"]
    end

    A --> KPIs
    KPIs --> Central
    Central --> Detalle
```

**Criterio visual de decisión:**

- Verde: stock adecuado, rotación suficiente y ventas estables.
- Amarillo: exceso moderado, baja rotación o cobertura prolongada.
- Rojo: alto stock, baja o nula rotación y ventas decrecientes.
- Atención especial: costo o precio cero, porque puede existir una excepción de negocio y no debe descontinuarse solo por ese indicador.

### 9.2.1 Criterios comunes de diseño

- Mantener títulos breves y explicar la unidad de cada indicador.
- Mostrar valores reales y, cuando corresponda, variaciones porcentuales.
- No utilizar el color como única forma de indicar estados.
- Incluir leyendas, tooltips y etiquetas en las visualizaciones.
- Mostrar el período de análisis y la fecha de corte.
- Diferenciar datos reales de ejemplos simulados.
- Permitir exportar tablas y seleccionar registros para análisis detallado.
- Mantener consistencia visual entre ambos paneles para facilitar su uso.
