# Tarea #2: Diseño y especificación del Data 
Warehouse

## 8.1 Análisis de las fuentes de datos
La fuente de datos **Adventureworks** en **PostgreSQL** fue cargada desde el repositorio `adventure-works-postgres` / script `install.sql` de Lorin Thwaits, basado en AdventureWorks 2014 OLTP. Contiene **68 tablas** repartidas en cinco esquemas:

* `humanresources` (6 tablas)
* `person` (13 tablas)
* `production` (25 tablas)
* `purchasing` (5 tablas)
* `sales` (19 tablas)

![DB montada](./imgs/install.sql.png)

![Tablas de la BD](./imgs/data-analysis.png)

### Modelo conceptual

![Modelo conceptual](./imgs/merx.drawio.png)




### Catálogo de datos: 
La base contiene 68 tablas en cinco esquemas, pero para las dos decisiones que timamos (D2 y D10) con el análisis realizado en `data-analysis.ipynb` se seleccionaron estas nueve tablas:

- `production.productcategory`
- `production.productsubcategory`
- `production.product`
- `production.productinventory`
- `sales.salesterritory`
- `sales.specialoffer`
- `sales.specialofferproduct`
- `sales.salesorderheader`
- `sales.salesorderdetail`

La descripción completa de cada tabla dentro de la fuente de datos con ombre y propósito de la tabla.
Lista de campos, incluyendo nombre, tipo de dato, restricciones y descripción de negocio se encuentra en: 
 
[AdventureWorks Core](./aw-docs/data-sources/aw-core.md)

### Selección de datos

La selección se limita a la información necesaria para las decisiones D2 y D10. No se reproducirá el esquema completo de las 68 tablas.

#### Tablas necesarias y atributos utilizados

| Tabla | Atributos necesarios | Justificación |
|---|---|---|
| `production.productcategory` | `productcategoryid`, `name` | Clasifica los productos por categoría. |
| `production.productsubcategory` | `productsubcategoryid`, `productcategoryid`, `name` | Relaciona subcategorías con categorías principales. |
| `production.product` | `productid`, `name`, `productnumber`, `makeflag`, `finishedgoodsflag`, `standardcost`, `listprice`, `productsubcategoryid`, `sellstartdate`, `sellenddate`, `discontinueddate` | Identifica el producto y aporta costo, precio y ciclo de vida. |
| `production.productinventory` | `productid`, `locationid`, `quantity` | Permite calcular el stock disponible por producto. |
| `sales.specialoffer` | `specialofferid`, `description`, `discountpct`, `type`, `category`, `startdate`, `enddate`, `minqty`, `maxqty` | Describe promociones, descuentos y vigencia. |
| `sales.specialofferproduct` | `specialofferid`, `productid` | Vincula ofertas con productos elegibles. |
| `sales.salesterritory` | `territoryid`, `name`, `countryregioncode`, `group` | Permite agregar ventas por región. |
| `sales.salesorderheader` | `salesorderid`, `orderdate`, `status`, `onlineorderflag`, `territoryid`, `subtotal`, `taxamt`, `freight`, `totaldue` | Identifica la orden y aporta fecha, territorio y valores comerciales. |
| `sales.salesorderdetail` | `salesorderid`, `salesorderdetailid`, `orderqty`, `productid`, `specialofferid`, `unitprice`, `unitpricediscount`, `linetotal` | Permite calcular ventas, ingresos, descuentos y margen. |

Las claves primarias y foráneas se conservan para mantener la trazabilidad entre categorías, productos, inventario, ofertas y ventas.

#### Atributos excluidos

No se incluyen `rowguid`, `modifieddate`, datos físicos de embalaje o tamaño, direcciones, tarjetas de crédito, monedas, rastreo de envío, comentarios ni otros atributos técnicos o operativos que no intervienen en D2 y D10. Estos campos no ayudan a calcular inventario, unidades vendidas, descuentos, ingresos o descontinuación.

---

## 8.2 Arquitectura por capas 

8.2 Arquitectura de la solución
La arquitectura conceptual de la solución se diseña con el alcance mínimo suficiente para respaldar D2 (Lanzar una oferta especial para un producto) y D10 (Descontinuar la producción de un producto) dentro del objetivo de aumentar los márgenes de ganancia de AdventureWorks Cycles. Siguiendo el flujo por capas requerido, cada capa cumple una función específica y se conecta de forma secuencial con la siguiente.

#### Fuentes de datos
- Propósito: Proveer los registros operacionales originales (OLTP) de AdventureWorks vinculados a productos, inventario, ofertas promocionales, ventas y territorios.

- Datos que recibe: Eventos transaccionales y maestros generados por la operación de la base Adventureworks en PostgreSQL.

- Datos que produce: El subconjunto de 9 tablas seleccionadas (production.product, production.productsubcategory, production.productcategory, production.productinventory, sales.salesorderheader, sales.salesorderdetail, sales.specialoffer, sales.specialofferproduct y sales.salesterritory), excluyendo tablas y atributos irrelevantes para D2 y D10.

- Transformaciones principales: Ninguna transformación analítica o de negocio en origen; solo selección/extracción filtrada por las tablas y columnas necesarias.

- Relación con otras capas: Alimenta directamente a la capa de Staging, manteniendo intacta la base operacional en PostgreSQL.

#### Staging
- Propósito: Actuar como zona de aterrizaje temporal y aislada para copiar los datos seleccionados sin alterar la base original, permitiendo auditar cargas, validar integridad básica y reintentar procesos ante fallos.

- Datos que recibe: Extracciones crudas de las 9 tablas seleccionadas desde la fuente en PostgreSQL.

- Datos que produce: Tablas/estructuras de paso con los campos seleccionados tal como llegan, acompañadas de metadatos técnicos básicos de carga (ej. fecha/lote de extracción) para trazabilidad.

- Transformaciones principales: Copia directa, validación de tipos/estructura y separación o marcado de registros corruptos/incompletos sin aplicar reglas de negocio complejas.

- Relación con otras capas: Recibe desde Fuentes de datos y entrega datos validados de paso hacia el Data Warehouse empresarial.

#### Data Warehouse empresarial
- Propósito: Consolidar, depurar e integrar los datos del subconjunto seleccionado en entidades de negocio coherentes y consistentes a nivel corporativo.

- Datos que recibe: Registros en bruto y validados provenientes de Staging.

- Datos que produce: Entidades integradas del negocio: dwh_producto, dwh_territorio, dwh_oferta_especial, dwh_venta_detalle y dwh_inventario_stock.

- Transformaciones principales: Resolución de nulos mediante valores por defecto (COALESCE / "No aplica"), filtrado de cantidades inválidas (orderqty <= 0), estandarización de fechas/textos, cruce de ventas con costos estándar y cálculo de importes base (ingreso_bruto, descuento_monto, ingreso_neto, margen_bruto).

- Relación con otras capas: Toma datos desde Staging y abastece al Data Warehouse informacional / dimensional.

#### Data Warehouse informacional / dimensional
- Propósito: Organizar los datos integrados en un modelo dimensional (hechos y dimensiones) optimizado para consultas analíticas rápidas y agregaciones multidimencionales.

- Datos que recibe: Entidades limpias e integradas del Data Warehouse empresarial (dwh_producto, dwh_territorio, dwh_oferta_especial, dwh_venta_detalle, dwh_inventario_stock).

- Datos que produce: Tablas de hechos (Fact_Ventas_Ofertas y Fact_Inventario_Rentabilidad) y dimensiones conformadas/específicas (Dim_Producto, Dim_Tiempo, Dim_Territorio, Dim_Oferta_Especial) con claves sustitutas (sk_*) y jerarquías definidas.

- Transformaciones principales: Generación de claves sustitutas, aplicación de políticas de actualización/historial en dimensiones (SCD Tipo 1 / Tipo 2), resolución de claves foráneas dimensionales y estructuración según la granularidad de cada hecho.

- Relación con otras capas: Recibe desde el Data Warehouse empresarial y sirve como base de datos analítica para la Capa analítica.

#### Capa analítica
- Propósito: Traducir el modelo dimensional en métricas, reglas de cálculo y consultas estructuradas que responden directamente las preguntas de negocio de D2 y D10.

- Datos que recibe: Hechos, dimensiones, jerarquías y medidas almacenadas en el Data Warehouse informacional / dimensional.

- Datos que produce: Conjuntos de resultados agregados, valores de KPIs (Margen Bruto, % Margen Bruto, Ingresos Netos, Tasa de Descuento Promedio, Rotación de Inventario, Variación de Unidades Vendidas, Costo de Inventario) y salidas de consultas analíticas filtradas por parámetros.

- Transformaciones principales: Agregaciones (SUM, promedios ponderados), cálculos de razones/porcentajes (margen / ingreso, descuento / ingreso bruto, rotación) y aplicación de filtros temporales, de producto, territorio u oferta.

- Relación con otras capas: Consulta el Data Warehouse informacional / dimensional y alimenta la presentación y exploración de Usuarios finales.

#### Usuarios finales
- Propósito: Consumir la información analítica y los paneles de control para tomar decisiones fundamentadas orientadas a incrementar ingresos (D2) y reducir costos (D10).

- Datos que recibe: Visualizaciones, tablas comparativas, indicadores y respuestas a preguntas de negocio generados por la Capa analítica.

- Datos que produce: Decisiones de negocio y acciones operativas/comerciales (definir qué producto promocionar, con qué descuento o qué producto retirar de producción), sin modificar los datos del Data Warehouse.

- Transformaciones principales: Interpretación comparativa de métricas y filtros interactivos (período, producto, territorio, oferta) sobre la información ya agregada.

- Relación con otras capas: Es el destino final de la Capa analítica y cierra el ciclo de valor del diseño de Inteligencia de Negocios.
---

## 8.3 Diseño del Data Warehouse empresarial

El **Data Warehouse empresarial** (DWH corporativo) reúne y limpia las piezas de las **9 tablas seleccionadas** en PostgreSQL para que hablen un mismo idioma antes de pasar al modelo dimensional. En vez de tener la información partida en tablas operativas sueltas, aquí armamos entidades claras del negocio pensadas exclusivamente para **D2 (lanzar una oferta especial para un producto)** y **D10 (descontinuar la producción de un producto)**.

---

### 1. `dwh_producto`

* **Nombre:** `dwh_producto`
* **Propósito:** Centralizar la información maestra del producto, su jerarquía comercial, sus costos y precios de referencia, y las fechas de su ciclo de vida para evaluar promociones (D2) y analizar retiros o descontinuaciones (D10).
* **Granularidad:** Un registro por producto (`productid`).
* **Atributos:** `productid`, `productnumber`, `nombre_producto`, `categoria_nombre`, `subcategoria_nombre`, `finishedgoodsflag`, `standardcost`, `listprice`, `sellstartdate`, `sellenddate`, `discontinueddate`, `estado_ciclo_vida`, `flag_costo_precio_cero`.
* **Claves:** Clave primaria `productid` (clave natural del origen); clave foránea lógica `productsubcategoryid` / `productcategoryid` si se conserva referencia jerárquica.
* **Relaciones:** Se vincula `1:N` con `dwh_inventario_stock` (por `productid`), `1:N` con `dwh_oferta_especial` (por `productid`) y `1:N` con `dwh_venta_detalle` (por `productid`).
* **Origen de los datos:** `production.product`, `production.productsubcategory` y `production.productcategory` en PostgreSQL.
* **Reglas de integración:** Unir `product` con `productsubcategory` (`LEFT JOIN` por `productsubcategoryid`) y con `productcategory` (`LEFT JOIN` por `productcategoryid`) para no perder productos sin subcategoría o categoría asignada.
* **Transformaciones relevantes:** Asignar *"Sin categoría"* o *"Sin subcategoría"* cuando falte la relación (`COALESCE`), derivar `estado_ciclo_vida` (ej. *Vigente*, *Fin de venta*, *Descontinuado* según `discontinueddate` y `sellenddate`) y marcar `flag_costo_precio_cero` cuando `standardcost = 0` o `listprice = 0` para evitar divisiones entre cero o márgenes engañosos.

---

### 2. `dwh_territorio`

* **Nombre:** `dwh_territorio`
* **Propósito:** Estandarizar las zonas geográficas de venta para comparar el rendimiento de ofertas especiales (D2) y detectar caídas de demanda localizadas (D10).
* **Granularidad:** Un registro por territorio de ventas (`territoryid`), más un registro por defecto para ventas sin territorio asignado.
* **Atributos:** `territoryid`, `nombre_territorio`, `pais_region_code`, `grupo_region`.
* **Claves:** Clave primaria `territoryid`.
* **Relaciones:** Se relaciona `1:N` con `dwh_venta_detalle` (por `territoryid`).
* **Origen de los datos:** `sales.salesterritory` en PostgreSQL.
* **Reglas de integración:** Mantener un registro reservado (ej. `territoryid = -1` o equivalente) para órdenes que no tengan `territoryid` informado en la cabecera de venta.
* **Transformaciones relevantes:** Limpiar espacios en blanco y normalizar nombres de territorio, código de país/región y grupo regional (`North America`, `Europe`, `Pacific`, etc.).

---

### 3. `dwh_oferta_especial`

* **Nombre:** `dwh_oferta_especial`
* **Propósito:** Reunir el catálogo de ofertas especiales y los productos a los que aplica cada una para analizar descuentos, vigencia y respuesta promocional en D2.
* **Granularidad:** Un registro por combinación válida de oferta especial y producto (`specialofferid` + `productid`).
* **Atributos:** `specialofferid`, `productid`, `descripcion_oferta`, `tipo_oferta`, `categoria_oferta`, `discountpct`, `startdate`, `enddate`.
* **Claves:** Clave primaria compuesta (`specialofferid`, `productid`); claves foráneas lógicas `specialofferid` y `productid`.
* **Relaciones:** Se conecta `1:N` con `dwh_venta_detalle` a través de `(specialofferid, productid)` y se enlaza con `dwh_producto` por `productid`.
* **Origen de los datos:** `sales.specialoffer` y `sales.specialofferproduct` en PostgreSQL.
* **Reglas de integración:** Cruzar `sales.specialoffer` con `sales.specialofferproduct` por `specialofferid` para dejar explícito qué productos están habilitados en cada promoción.
* **Transformaciones relevantes:** Validar rangos de fechas (`startdate` y `enddate`), estandarizar `discountpct` (porcentaje decimal de descuento) y distinguir claramente la oferta base sin descuento (`specialofferid = 1`) de las promociones reales (`specialofferid > 1`).

---

### 4. `dwh_venta_detalle`

* **Nombre:** `dwh_venta_detalle`
* **Propósito:** Consolidar cada línea de venta con su fecha, territorio, oferta aplicada y costo estándar del producto para calcular ingresos, descuentos y margen bruto real tanto en D2 como en D10.
* **Granularidad:** Una fila por línea de detalle de orden de venta (`salesorderid` + `salesorderdetailid`).
* **Atributos:** `salesorderid`, `salesorderdetailid`, `orderdate`, `territoryid`, `productid`, `specialofferid`, `orderqty`, `unitprice`, `unitpricediscount`, `standardcost`, `ingreso_bruto`, `descuento_monto`, `ingreso_neto`, `costo_estandar_total`, `margen_bruto`.
* **Claves:** Clave primaria compuesta (`salesorderid`, `salesorderdetailid`); claves foráneas lógicas hacia `dwh_producto` (`productid`), `dwh_territorio` (`territoryid`) y `dwh_oferta_especial` (`specialofferid`, `productid`).
* **Relaciones:** Recibe líneas de detalle (`N:1` desde `dwh_venta_detalle` hacia `dwh_producto`, `dwh_territorio` y `dwh_oferta_especial`).
* **Origen de los datos:** `sales.salesorderdetail`, `sales.salesorderheader` y `production.product` (para `standardcost`) en PostgreSQL.
* **Reglas de integración:** Unir `salesorderdetail` con `salesorderheader` por `salesorderid` para traer `orderdate` y `territoryid`, y enlazar `productid` con `dwh_producto` para obtener `standardcost`.
* **Transformaciones relevantes:** Filtrar líneas con `orderqty > 0` y precios/descuentos válidos; convertir `orderdate` a fecha limpia (`::date`); calcular `ingreso_bruto = orderqty * unitprice`, `descuento_monto = ingreso_bruto * unitpricediscount`, `ingreso_neto = ingreso_bruto - descuento_monto`, `costo_estandar_total = orderqty * standardcost` y `margen_bruto = ingreso_neto - costo_estandar_total`.

---

### 5. `dwh_inventario_stock`

* **Nombre:** `dwh_inventario_stock`
* **Propósito:** Cuantificar las unidades disponibles en almacén y el valor del stock por producto para detectar exceso de inventario, baja rotación o capital inmovilizado en D10 (y apoyar decisiones de liquidación/promoción en D2).
* **Granularidad:** Un registro por producto y ubicación (`productid` + `locationid`), con posibilidad de agregar directamente por `productid`.
* **Atributos:** `productid`, `locationid`, `quantity`, `standardcost`, `valor_stock_estandar`.
* **Claves:** Clave primaria compuesta (`productid`, `locationid`); clave foránea lógica `productid` hacia `dwh_producto`.
* **Relaciones:** Se vincula `N:1` con `dwh_producto` por `productid`.
* **Origen de los datos:** `production.productinventory` y `production.product` en PostgreSQL.
* **Reglas de integración:** Cruzar `production.productinventory` con `production.product` por `productid` para asociar cada cantidad física con su `standardcost`.
* **Transformaciones relevantes:** Filtrar cantidades negativas o anómalas (`quantity >= 0`) y calcular `valor_stock_estandar = quantity * standardcost` (dejando trazabilidad cuando `standardcost = 0` en casos como componentes o registros con costo en cero).

---

### Justificación de las principales decisiones de diseño

* **Desnormalización controlada en `dwh_producto` y `dwh_venta_detalle`:** En la base transaccional, categoría, subcategoría, producto, cabecera de orden, detalle y costo están separados. Juntarlos en el DWH empresarial evita repetir `JOIN` complejos cada vez que se calcula un margen o se agrupa por categoría, sin perder el detalle por línea de venta.
* **Cálculo anticipado de `ingreso_bruto`, `descuento_monto`, `ingreso_neto` y `margen_bruto`:** Tener estas métricas calculadas en el DWH empresarial garantiza que todos los reportes y consultas usen exactamente la misma fórmula de margen y descuento, evitando discrepancias entre análisis.
* **Conservación de registros con `standardcost = 0` o `listprice = 0` con bandera de control:** En la base real aparecen artículos con costo o precio en `0.0` y alto stock; en vez de borrarlos a ciegas, se marcan (`flag_costo_precio_cero`) para proteger los cálculos de porcentaje de margen y a la vez permitir auditarlos en D10.
* **Uso de `LEFT JOIN` y valores por defecto para claves opcionales:** Evita que un registro válido de venta o producto se pierda solo porque un territorio o subcategoría venga vacío (`NULL`) en la operación diaria.


---
## 8.4 Diseño dimensional

El modelo dimensional reorganiza las entidades del Data Warehouse empresarial en un **esquema estrella / constelación de hechos** optimizado para consultas analíticas rápidas. En lugar de navegar múltiples uniones transaccionales, la gerencia cruza directamente eventos medibles (**tablas de hechos**) contra contextos descriptivos (**dimensiones**), manteniendo un alcance estricto para resolver **D2 (Lanzar una oferta especial para un producto)** y **D10 (Descontinuar la producción de un producto)**.

---

### 8.4.1 Tablas de hechos

Se definen dos tablas de hechos con granularidades distintas porque responden a procesos de negocio diferentes: el flujo transaccional de ventas/promociones (D2) y el estado periódico de existencias y rentabilidad (D10).

#### 1. `Fact_Ventas_Ofertas`

* **Proceso de negocio:** Registro de transacciones comerciales y aplicación de promociones/descuentos por línea de venta (orientada principalmente a **D2** y al análisis histórico de demanda en **D10**).
* **Granularidad:** Una fila por línea de detalle de orden de venta (`salesorderid` + `salesorderdetailid`).
* **Dimensiones asociadas:** `Dim_Tiempo`, `Dim_Producto`, `Dim_Territorio` y `Dim_Oferta_Especial`.
* **Claves foráneas dimensionales:** `sk_fecha`, `sk_producto`, `sk_territorio`, `sk_oferta` (más los identificadores degenerados `salesorderid` y `salesorderdetailid` para trazabilidad con la fuente).
* **Medidas y reglas de cálculo:**
* `unidades_vendidas`: cantidad física vendida en la línea (`orderqty`, aditiva).
* `ingreso_bruto`: monto total antes de descuentos (`orderqty * unitprice`, aditiva).
* `monto_descuento`: rebaja otorgada por la oferta (`ingreso_bruto * unitpricediscount`, aditiva).
* `ingreso_neto`: facturación real obtenida (`ingreso_bruto - monto_descuento`, aditiva).
* `costo_total_vendido`: costo estándar asociado a las unidades vendidas (`orderqty * standardcost`, aditiva).
* `margen_bruto`: contribución económica neta de la línea (`ingreso_neto - costo_total_vendido`, aditiva).



#### 2. `Fact_Inventario_Rentabilidad`

* **Proceso de negocio:** Seguimiento periódico de existencias en almacén, capital inmovilizado y desempeño comercial acumulado por producto (orientada principalmente a **D10** y al filtro de exceso de stock en **D2**).
* **Granularidad:** Un registro por producto (`productid`) y corte temporal de evaluación (mensual/trimestral).
* **Dimensiones asociadas:** `Dim_Tiempo` y `Dim_Producto` (dimensiones conformadas que permiten cruzar inventario con ventas del mismo período).
* **Claves foráneas dimensionales:** `sk_fecha` (fecha de corte) y `sk_producto`.
* **Medidas y reglas de cálculo:**
* `unidades_stock`: suma de existencias físicas disponibles del producto (`SUM(quantity)`, semi-aditiva respecto al tiempo).
* `valor_inventario`: capital inmovilizado valorado al costo estándar (`unidades_stock * standardcost`, semi-aditiva respecto al tiempo).
* `unidades_vendidas_periodo`: total de unidades vendidas del producto en el período de corte (aditiva).
* `margen_bruto_periodal`: margen bruto total acumulado del producto en el período (`SUM(margen_bruto)`, semi-aditiva respecto al tiempo).
* `costo_total`: suma de costos estándar de los productos vendidos en el período (`SUM(costo_total_vendido)`, semi-aditiva respecto al tiempo).
* `ingreso_total`: suma de ingresos netos por ventas del producto en el período (`SUM(ingreso_neto)`, semi-aditiva respecto al tiempo).
* `indice_rotacion`: relación entre unidades vendidas y stock promedio del período (`unidades_vendidas_periodo / ((LAG(unidades_stock) OVER (PARTITION BY productid ORDER BY sk_fecha) + unidades_stock) / 2)`, aditiva).

---

### 8.4.2 Dimensiones

Las dimensiones describen los contextos analíticos de las tablas de hechos, permitiendo desagregar y filtrar los datos medibles. Se definen las siguientes dimensiones:

#### 1. `Dim_Tiempo`

* **Nombre:** `Dim_Tiempo`
* **Propósito:** Permitir el análisis de datos a lo largo del tiempo, facilitando comparativas históricas y tendencias.
* **Granularidad:** Un registro por día (`date`).
* **Atributos:** `date`, `año`, `trimestre`, `mes`, `dia`, `nombre_mes`, `nombre_trimestre`, `semana_año`, `dia_semana`, `nombre_dia`.
* **Claves:** Clave primaria `sk_fecha` (sustituta, numérica y secuencial).
* **Relaciones:** Se vincula `1:N` con `Fact_Ventas_Ofertas` y `Fact_Inventario_Rentabilidad` (por `sk_fecha`).
* **Origen de los datos:** Generada en el proceso de ETL, sin origen directo en las bases transaccionales.
* **Reglas de integración:** Completar automáticamente con fechas futuras hasta el último día del período de análisis (ej. 2030-12-31).
* **Transformaciones relevantes:** Derivación de año, trimestre, mes, día y atributos de calendario a partir de la fecha (`date`); cálculo de la semana del año y día de la semana.

---

#### 2. `Dim_Producto`

* **Nombre:** `Dim_Producto`
* **Propósito:** Proveer información detallada y jerárquica sobre los productos, incluyendo su estado de ciclo de vida.
* **Granularidad:** Un registro por producto (`productid`).
* **Atributos:** `productid`, `nombre_producto`, `categoria_nombre`, `subcategoria_nombre`, `estado_ciclo_vida`.
* **Claves:** Clave primaria `sk_producto` (sustituta, numérica y secuencial).
* **Relaciones:** Se vincula `1:N` con `Fact_Ventas_Ofertas` y `Fact_Inventario_Rentabilidad` (por `sk_producto`).
* **Origen de los datos:** `dwh_producto` en el Data Warehouse empresarial.
* **Reglas de integración:** Ninguna regla adicional, se carga directamente desde el DWH empresarial.
* **Transformaciones relevantes:** Ninguna transformación adicional, se utiliza tal como proviene del DWH empresarial.

---

#### 3. `Dim_Territorio`

* **Nombre:** `Dim_Territorio`
* **Propósito:** Ofrecer detalles sobre los territorios de venta, permitiendo análisis geográficos y por región.
* **Granularidad:** Un registro por territorio (`territoryid`).
* **Atributos:** `territoryid`, `nombre_territorio`, `pais_region_code`, `grupo_region`.
* **Claves:** Clave primaria `sk_territorio` (sustituta, numérica y secuencial).
* **Relaciones:** Se vincula `1:N` con `Fact_Ventas_Ofertas` y `Fact_Inventario_Rentabilidad` (por `sk_territorio`).
* **Origen de los datos:** `dwh_territorio` en el Data Warehouse empresarial.
* **Reglas de integración:** Ninguna regla adicional, se carga directamente desde el DWH empresarial.
* **Transformaciones relevantes:** Ninguna transformación adicional, se utiliza tal como proviene del DWH empresarial.

---

#### 4. `Dim_Oferta_Especial`

* **Nombre:** `Dim_Oferta_Especial`
* **Propósito:** Detallar las ofertas especiales disponibles, sus características y vigencia.
* **Granularidad:** Un registro por oferta especial (`specialofferid`).
* **Atributos:** `specialofferid`, `descripcion_oferta`, `tipo_oferta`, `categoria_oferta`, `discountpct`, `startdate`, `enddate`.
* **Claves:** Clave primaria `sk_oferta` (sustituta, numérica y secuencial).
* **Relaciones:** Se vincula `1:N` con `Fact_Ventas_Ofertas` (por `sk_oferta`).
* **Origen de los datos:** `dwh_oferta_especial` en el Data Warehouse empresarial.
* **Reglas de integración:** Ninguna regla adicional, se carga directamente desde el DWH empresarial.
* **Transformaciones relevantes:** Ninguna transformación adicional, se utiliza tal como proviene del DWH empresarial.

---

### 8.5 Proceso de ETL

El proceso de ETL (Extracción, Transformación y Carga) se diseña para alimentar el Data Warehouse empresarial y el modelo dimensional a partir de las fuentes de datos originales y las tablas de Staging.

---

#### 1. Extracción

* **Fuentes:** Bases de datos PostgreSQL de AdventureWorks (tablas originales) y esquema de Staging.
* **Frecuencia:** Diaria, tras el cierre de operaciones.
* **Método:**
  * Conexión a las bases de datos fuente.
  * Ejecución de consultas SQL para seleccionar datos relevantes.
  * Exportación de resultados a archivos intermedios (CSV, Parquet, etc.) o carga directa a tablas de Staging.

---

#### 2. Transformación

* **Objetivo:** Limpiar, enriquecer y estructurar los datos para su integración en el Data Warehouse.
* **Operaciones:**
  * Limpieza de datos: eliminación de duplicados, corrección de formatos, tratamiento de valores nulos.
  * Enriquecimiento: cálculo de nuevos atributos, como márgenes, descuentos y estados de ciclo de vida.
  * Estandarización: unificación de formatos de fecha, texto y numéricos; codificación de categorías.
  * Integración: combinación de datos de diferentes fuentes y tablas en entidades coherentes.

---

#### 3. Carga

* **Destino:** Data Warehouse empresarial y modelo dimensional.
* **Frecuencia:** Diaria, tras la transformación de datos.
* **Método:**
  * Conexión al Data Warehouse (esquemas empresariales y dimensionales).
  * Inserción de datos en tablas correspondientes, respetando claves primarias y foráneas.
  * Actualización de índices y estadísticas para optimizar consultas.

---

### 8.6 Ejemplo de consultas D2 y D10

Consultas de ejemplo para responder a las decisiones D2 y D10, utilizando el modelo dimensional.

---

#### 1. Consulta D2: Lanzar oferta especial

**Objetivo:** Identificar productos con margen bruto potencialmente alto para una nueva oferta especial.

```sql
SELECT
  p.productid,
  p.nombre_producto,
  p.categoria_nombre,
  p.subcategoria_nombre,
  SUM(fd.ingreso_bruto) AS ingreso_bruto_anterior,
  SUM(fd.descuento_monto) AS descuento_total_anterior,
  (SUM(fd.ingreso_bruto) - SUM(fd.costo_total_vendido)) AS margen_bruto_anterior,
  AVG(fd.unidades_vendidas) AS rotacion_promedio
FROM
  Fact_Ventas_Ofertas fd
  JOIN Dim_Producto p ON fd.sk_producto = p.sk_producto
WHERE
  fd.sk_fecha < CURRENT_DATE - INTERVAL '30 days' -- Ventas de los últimos 30 días
GROUP BY
  p.productid, p.nombre_producto, p.categoria_nombre, p.subcategoria_nombre
HAVING
  AVG(fd.unidades_vendidas) > 10 -- Productos con rotación promedio alta
ORDER BY
  margen_bruto_anterior DESC
LIMIT 10;
```

**Explicación:** Esta consulta busca productos que han generado un alto margen bruto en el pasado reciente y que además tienen una buena rotación de inventario. Son candidatos ideales para recibir una oferta especial.

---

#### 2. Consulta D10: Descontinuar producto

**Objetivo:** Identificar productos con bajo rendimiento para considerar su descontinuación.

```sql
SELECT
  p.productid,
  p.nombre_producto,
  p.categoria_nombre,
  p.subcategoria_nombre,
  SUM(fd.ingreso_bruto) AS ingreso_bruto_total,
  SUM(fd.descuento_monto) AS descuento_total,
  (SUM(fd.ingreso_bruto) - SUM(fd.costo_total_vendido)) AS margen_bruto_total,
  SUM(i.unidades_stock) AS stock_total
FROM
  Fact_Inventario_Rentabilidad i
  JOIN Dim_Producto p ON i.sk_producto = p.sk_producto
  LEFT JOIN Fact_Ventas_Ofertas fd ON i.sk_producto = fd.sk_producto AND fd.sk_fecha = LAST_DAY(i.sk_fecha)
WHERE
  i.sk_fecha = LAST_DAY(CURRENT_DATE) -- Solo el último período disponible
GROUP BY
  p.productid, p.nombre_producto, p.categoria_nombre, p.subcategoria_nombre
HAVING
  SUM(fd.ingreso_bruto) < 1000 -- Bajo ingreso bruto total
  AND SUM(i.unidades_stock) > 500 -- Alto stock sin movimiento
ORDER BY
  margen_bruto_total ASC, stock_total DESC
LIMIT 10;
```

**Explicación:** Esta consulta identifica productos que, a pesar de tener un alto nivel de stock, han generado poco ingreso y margen bruto en el último período. Estos productos son candidatos para ser descontinuados.

---

## 8.9 Ejemplo de pipeline real D2 y D10

Ejemplo de cómo se vería un pipeline real de datos para las decisiones D2 y D10, desde la extracción hasta el análisis final.

---

### 8.9.1 Pipeline para D2

**Objetivo:** Lanzar una oferta especial para un producto.

**Fuentes de datos:** Tablas de ventas, productos y ofertas en PostgreSQL.

**Transformaciones:**
1. Calcular el margen bruto por producto y periodo.
2. Identificar productos con alta rotación y margen bruto positivo.
3. Seleccionar los mejores candidatos para la oferta especial.

**Carga:** Insertar registros de productos seleccionados en la tabla de ofertas especiales (`dwh_oferta_especial`).

**Consulta final:** Generar la lista de productos con su respectivo descuento y periodo de vigencia de la oferta.

---

### 8.9.2 Ejemplo real para D10

Se seleccionaron dos registros reales de inventario y producto:

| Origen | Campo | Producto 379 | Producto 383 |
|---|---|---:|---:|
| `production.product` | `productnumber` | `HN-1224` | `HN-3416` |
| `production.product` | `name` | Hex Nut 7 | Hex Nut 23 |
| `production.product` | `standardcost` | 0.00 | 0.00 |
| `production.product` | `listprice` | 0.00 | 0.00 |
| `production.productinventory` | `stock_total` | 1911 | 1901 |
| `production.product` | `sellenddate` | NULL | NULL |
| `production.product` | `discontinueddate` | NULL | NULL |

**Datos originales.** Las cantidades proceden de `production.productinventory` y se unen a `production.product` mediante `productid`.

**Transformación 1.** Se agrega el inventario y se controla la ausencia de registros:

```sql
COALESCE(SUM(pi.quantity), 0) AS stock_total
```

**Datos intermedios.**

| `productid` | `stock_total` | `standardcost` | `listprice` | Control |
|---:|---:|---:|---:|---|
| 379 | 1911 | 0.00 | 0.00 | `flag_costo_precio_cero = true` |
| 383 | 1901 | 0.00 | 0.00 | `flag_costo_precio_cero = true` |

**Transformación 2.** Se deriva `estado_ciclo_vida = Vigente` porque no hay fechas de fin de venta ni descontinuación. El valor estándar del inventario se calcula como `stock_total * standardcost`, obteniendo `0.00` en ambos casos. El stock real no se elimina ni se sustituye por cero.

**DW empresarial: `dwh_inventario_stock`.**

| `productid` | `nombre_producto` | `unidades_stock` | `valor_stock_estandar` | `estado_ciclo_vida` |
|---:|---|---:|---:|---|
| 379 | Hex Nut 7 | 1911 | 0.00 | Vigente |
| 383 | Hex Nut 23 | 1901 | 0.00 | Vigente |

**Modelo dimensional.** La dimensión `Dim_Producto` recibe el producto y su estado de ciclo de vida. `Fact_Inventario_Rentabilidad` recibe `unidades_stock` y `valor_inventario`. El indicador `indice_rotacion` queda pendiente mientras no existan ventas reales cargadas.

---

### 8.9.3 Ejemplo del procesamiento esperado para D2

La demostración completa de D2 debe seguir este flujo:

```text
Datos originales
sales.salesorderdetail + sales.salesorderheader
+ production.product + sales.specialoffer
↓
Validación de cantidades, precios y descuentos
↓
DW empresarial: dwh_venta_detalle
↓
ingreso_bruto, descuento_monto,
ingreso_neto y margen_bruto
↓
Modelo dimensional: Fact_Ventas_Ofertas
+ Dim_Tiempo + Dim_Producto + Dim_Territorio + Dim_Oferta_Especial
```

Las fórmulas son:

- `ingreso_bruto = orderqty * unitprice`.
- `descuento_monto = ingreso_bruto * unitpricediscount`.
- `ingreso_neto = ingreso_bruto - descuento_monto`.
- `costo_total_vendido = orderqty * standardcost`.
- `margen_bruto = ingreso_neto - costo_total_vendido`.

No se incluyen cifras de D2 como datos reales mientras `sales.salesorderdetail`, `sales.salesorderheader`, `sales.specialoffer` y `sales.specialofferproduct` estén vacías. El ejemplo se completará al cargar o disponer de registros de ventas reales en PostgreSQL.

### 8.9.4 Conclusión

Los datos reales permiten demostrar para D10 la extracción, integración, agregación de inventario, control de valores cero y carga hacia el modelo dimensional. Para D2, el diseño y las transformaciones están especificados, pero la prueba numérica final depende de la disponibilidad de datos reales de ventas y ofertas.

