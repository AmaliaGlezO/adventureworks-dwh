## Tarea #1 — Análisis y diseño de requerimientos

### 7.1 Selección y análisis de las decisiones

Para abordar el objetivo empresarial de **aumentar los márgenes de ganancia** de AdventureWorks Cycles, se seleccionan dos decisiones complementarias: una orientada a **incrementar ingresos** mediante rotación y volumen de productos promocionados, y otra orientada a **reducir costos** eliminando productos de bajo margen o escasa salida que absorben recursos operativos e inventario.

#### Decisión 1: D2 — Lanzar una oferta especial para un producto

* **Nombre:** D2 — Lanzar una oferta especial para un producto.


* **Descripción:** Aplicar un descuento promocional temporal sobre un producto o grupo específico de productos (bicicletas, componentes o accesorios) durante un período definido para estimular la demanda, acelerar el movimiento de inventario o captar mayor volumen de ventas.


* **Objetivo empresarial al que contribuye:** Incrementar los ingresos y mejorar el margen bruto total mediante mayor volumen de ventas y rotación de stock sin erosionar de forma permanente el precio de lista.
* **Importancia de la decisión para la empresa:** Una promoción mal diseñada puede regalar margen a clientes que ya comprarían al precio normal o liquidar unidades con ganancia negativa; bien enfocada, convierte inventario lento o productos de compra recurrente en flujo de ingresos y mayor contribución marginal.
* **Justificación de la selección:** Permite evaluar el equilibrio real entre descuento otorgado, volumen adicional vendido y margen neto resultante, conectando ventas, descuentos, productos y territorio.

#### Decisión 2: D10 — Descontinuar la producción de un producto

* **Nombre:** D10 — Descontinuar la producción de un producto.


* **Descripción:** Retirar de la planificación de manufactura un producto que presenta baja rentabilidad, caída sostenida en la demanda, altos costos de producción/mantenimiento o inventario inmovilizado.


* **Objetivo empresarial al que contribuye:** Reducir los costos operativos y de mantenimiento de inventario para elevar los márgenes de ganancia de la compañía.


* **Importancia de la decisión para la empresa:** Mantener en catálogo y línea de producción referencias poco rentables consume capacidad productiva, capital de trabajo y espacio de almacenamiento que podrían destinarse a productos más lucrativos.
* **Justificación de la selección:** Complementa a D2 porque mientras D2 busca impulsar el crecimiento comercial, D10 depura el portafolio y recorta ineficiencias de costos, ofreciendo un contraste claro en el análisis de márgenes.

---

### 7.2 Preguntas de negocio

#### Preguntas asociadas a D2 (Lanzar una oferta especial para un producto)

1. **D2-P1:** ¿Qué productos o subcategorías presentan menor rotación de inventario o mayor estacionalidad y son candidatos idóneos para una oferta especial en un período dado?
2. **D2-P2:** ¿Cuál ha sido el impacto histórico de ofertas o descuentos previos sobre el volumen de unidades vendidas, los ingresos netos y el margen bruto por producto y territorio?
3. **D2-P3:** ¿En qué territorios, canales o segmentos de clientes responde mejor la demanda ante promociones sin que el descuento anule la ganancia marginal?

#### Preguntas asociadas a D10 (Descontinuar la producción de un producto)

1. **D10-P1:** ¿Qué productos registran margen bruto bajo o negativo, caída continua en ventas y bajo volumen acumulado durante los últimos períodos?
2. **D10-P2:** ¿Qué costo estándar de producción, costo de inventario o participación marginal representan estos productos frente al resto del portafolio?
3. **D10-P3:** ¿Existen pedidos abiertos, stock remanente o dependencias de componentes/clientes que deban considerarse antes de descontinuar un producto?

---

### 7.3 Indicadores de desempeño (KPIs)

| ID / Nombre | Descripción | Propósito | Fórmula de cálculo | Unidad | Fuente de datos (AdventureWorks) | Preguntas relacionadas |
| --- | --- | --- | --- | --- | --- | --- |
| **KPI-1: Margen Bruto ($)** | Ganancia bruta generada tras descontar el costo de los bienes vendidos. | Medir la contribución económica real de las ventas y ofertas. | $\sum (\text{Ingreso Neto} - \text{Costo Estándar} \times \text{Cantidad})$ | Moneda ($) | `SalesOrderHeader`, `SalesOrderDetail`, `Product` | D2-P2, D2-P3, D10-P1, D10-P2 |
| **KPI-2: % Margen Bruto** | Porcentaje del ingreso neto que queda como margen bruto. | Comparar rentabilidad relativa entre productos, ofertas y líneas. | $\frac{\text{Margen Bruto}}{\text{Ingreso Neto}} \times 100$ | Porcentaje (%) | `SalesOrderDetail`, `Product` | D2-P2, D2-P3, D10-P1, D10-P2 |
| **KPI-3: Ingresos Netos** | Ventas facturadas descontando descuentos aplicados. | Evaluar el ingreso efectivo generado por producto, oferta o territorio. | $\sum (\text{Precio Unitario} \times (1 - \text{Tasa Descuento}) \times \text{Cantidad})$ | Moneda ($) | `SalesOrderHeader`, `SalesOrderDetail`, `SpecialOfferProduct` | D2-P2, D2-P3, D10-P1 |
| **KPI-4: Tasa de Descuento Promedio** | Porcentaje promedio de descuento concedido sobre el precio regular. | Controlar cuánto descuento se otorga para impulsar ventas. | $\frac{\sum \text{Monto Descuento}}{\sum \text{Venta Bruta sin Descuento}} \times 100$ | Porcentaje (%) | `SalesOrderDetail`, `SpecialOffer` | D2-P2, D2-P3 |
| **KPI-5: Rotación de Inventario** | Veces que el inventario se vende y repone en un período. | Detectar productos lentos (candidatos a D2) o estancados (candidatos a D10). | $\frac{\text{Unidades Vendidas en el Período}}{\text{Stock Promedio del Período}}$ | Veces (índice) | `SalesOrderDetail`, `ProductInventory` | D2-P1, D10-P1 |
| **KPI-6: Variación de Unidades Vendidas** | Cambio porcentual en unidades vendidas frente a un período base. | Evaluar la respuesta de volumen ante promociones o caídas de demanda. | $\frac{\text{Unidades Actuales} - \text{Unidades Base}}{\text{Unidades Base}} \times 100$ | Porcentaje (%) | `SalesOrderHeader`, `SalesOrderDetail` | D2-P1, D2-P2, D10-P1 |
| **KPI-7: Costo de Inventario / Stock Disponible** | Valor del inventario en existencia asociado a un producto. | Cuantificar capital inmovilizado o riesgo de remanente al descontinuar. | $\text{Stock Disponible} \times \text{Costo Estándar del Producto}$ | Moneda ($) | `ProductInventory`, `Product` | D2-P1, D10-P2, D10-P3 |

---

### 7.4 Parámetros de análisis

* **Período de tiempo (Año, Trimestre, Mes):** Necesario para comparar campañas promocionales, estacionalidad y tendencias de ventas o bajas de demanda a lo largo del tiempo.


* **Producto (Categoría, Subcategoría, Modelo, Producto):** Permite aislar bicicletas, componentes o accesorios específicos para evaluar ofertas (D2) o retiros de producción (D10).


* **Territorio de ventas / Región:** Permite analizar cómo varía la elasticidad al descuento y el volumen de ventas según la zona geográfica.


* **Tipo / Campaña de oferta especial (`SpecialOffer`):** Facilita revisar el comportamiento histórico de distintos esquemas promocionales en D2.
* **Estado del producto / Indicador de discontinuación (`SellEndDate` / estado activo):** Ayuda a distinguir productos activos de aquellos con cierre próximo o histórico en D10.

---

### 7.5 Visualizaciones propuestas


#### Visualización 1 (D2): Dispersión / Matriz de Descuento vs. Margen Bruto y Volumen por Producto

* **Pregunta de negocio que responde:** D2-P2 y D2-P3 — ¿Cómo impacta el nivel de descuento en el margen bruto y las unidades vendidas por producto y territorio?
* **KPIs / Información:** `% Margen Bruto`, `Tasa de Descuento Promedio`, `Unidades Vendidas` e `Ingreso Neto`.
* **Dimensiones utilizadas:** `Producto` (Subcategoría / Producto) y `Territorio`.
* **Parámetros / Filtros:** Período de tiempo, Categoría/Subcategoría, Territorio, Tipo de oferta.
* **Tipo de visualización:** Gráfico de dispersión / burbujas (eje X: `% Descuento`, eje Y: `% Margen Bruto`, tamaño de burbuja: `Unidades Vendidas`).
* **Justificación de la elección:** Permite identificar de un vistazo qué productos ganan tracción con descuentos moderados manteniendo un margen saludable frente a aquellos donde el descuento erosiona fuertemente la rentabilidad.
* **Ejemplo con datos (ilustrativo):**

| Producto (ejemplo) | Territorio | % Descuento prom. | Unidades vendidas | % Margen bruto |
| --- | --- | --- | --- | --- |
| *HL Road Frame - Red, 58* | Southwest | 5.0% | 420 | 38.4% |
| *Mountain-200 Black, 46* | Northwest | 15.0% | 610 | 27.1% |
| *Sport-100 Helmet, Red* | Canada | 20.0% | 890 | 31.5% |

#### Visualización 2 (D2): Barras agrupadas / Línea temporal de Unidades Vendidas vs. Margen Bruto por Período

* **Pregunta de negocio que responde:** D2-P1 y D2-P2 — ¿Qué productos tienen baja rotación y cómo evolucionan las ventas y el margen antes, durante y después de una promoción?
* **KPIs / Información:** `Unidades Vendidas`, `Rotación de Inventario` y `Margen Bruto ($)`.
* **Dimensiones utilizadas:** `Tiempo` (Mes/Semana) y `Producto`.
* **Parámetros / Filtros:** Período de tiempo, Producto, Territorio.
* **Tipo de visualización:** Gráfico combinado de barras (`Unidades Vendidas`) y línea (`Margen Bruto ($)`).
* **Justificación de la elección:** Facilita detectar picos promocionales y verificar si el aumento de unidades compensa o no la caída del margen unitario.
* **Ejemplo con datos (ilustrativo):**

| Mes (ejemplo) | Producto | Unidades vendidas | Margen bruto ($) |
| --- | --- | --- | --- |
| *Mes 1 (Pre-oferta)* | *AWC Logo Cap* | 150 | $540 |
| *Mes 2 (Con oferta)* | *AWC Logo Cap* | 480 | $1,120 |
| *Mes 3 (Post-oferta)* | *AWC Logo Cap* | 175 | $610 |

#### Visualización 3 (D10): Ranking / Tabla de productos candidatos a descontinuación

* **Pregunta de negocio que responde:** D10-P1, D10-P2 y D10-P3 — ¿Qué productos tienen menor margen bruto, menor rotación y mayor costo de inventario remanente?
* **KPIs / Información:** `Margen Bruto ($)`, `% Margen Bruto`, `Rotación de Inventario` y `Costo de Inventario`.
* **Dimensiones utilizadas:** `Producto` (Subcategoría, Producto) y `Tiempo`.
* **Parámetros / Filtros:** Período de tiempo, Categoría/Subcategoría, Umbral de `% Margen Bruto` o `Rotación`.
* **Tipo de visualización:** Tabla comparativa ordenada con barras de progreso / semáforo de margen y stock.
* **Justificación de la elección:** Reúne en una vista operativa las métricas de rentabilidad, rotación y stock remanente necesarias para decidir qué referencia retirar de producción sin pasar por alto inventario pendiente.
* **Ejemplo con datos (ilustrativo):**

| Producto (ejemplo) | Subcategoría | % Margen bruto | Rotación (veces) | Costo de inventario ($) |
| --- | --- | --- | --- | --- |
| *LL Mountain Frame - Silver, 42* | Mountain Frames | 6.2% | 0.8 | $14,200 |
| *Touring-3000 Yellow, 62* | Touring Bikes | 9.5% | 1.1 | $8,950 |
| *HL Touring Frame - Blue, 54* | Touring Bikes | 11.0% | 1.3 | $5,400 |

