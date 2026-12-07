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

![Modelo conceptual](./imgs/merx.png)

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
* `margen_bruto_periodo`: margen bruto acumulado del producto en el período de corte (aditiva).
* `indice_rotacion`: velocidad de salida del inventario (`unidades_vendidas_periodo / NULLIF(unidades_stock, 0)`, no aditiva / ratio).



---

### 8.4.2 Dimensiones y dimensiones conformadas

Para garantizar consistencia entre ambas tablas de hechos y permitir análisis comparativos sin discrepancias, **`Dim_Producto`** y **`Dim_Tiempo`** se diseñan como **dimensiones conformadas** (compartidas por `Fact_Ventas_Ofertas` y `Fact_Inventario_Rentabilidad`).

#### 1. `Dim_Producto` *(Dimensión conformada)*

* **Granularidad:** Un registro por producto (`productid`).
* **Jerarquía:** `Categoría` $\rightarrow$ `Subcategoría` $\rightarrow$ `Producto`.
* **Atributos:** `sk_producto` (PK sustituta), `productid` (NK), `productnumber`, `nombre_producto`, `categoria`, `subcategoria`, `es_producto_terminado` (`finishedgoodsflag`), `costo_estandar` (`standardcost`), `precio_lista` (`listprice`), `estado_ciclo_vida` (*Vigente*, *Fin de venta*, *Descontinuado*), `flag_costo_precio_cero`.

#### 2. `Dim_Tiempo` *(Dimensión conformada)*

* **Granularidad:** Un registro por día calendario (`fecha`).
* **Jerarquía:** `Año` $\rightarrow$ `Trimestre` $\rightarrow$ `Mes` $\rightarrow$ `Día`.
* **Atributos:** `sk_fecha` (PK sustituta, ej. formato `YYYYMMDD`), `fecha`, `anio`, `trimestre`, `nombre_trimestre`, `mes`, `nombre_mes`, `dia_mes`, `dia_semana`, `es_fin_de_semana`.

#### 3. `Dim_Territorio`

* **Granularidad:** Un registro por territorio comercial (`territoryid`), incluyendo un miembro reservado para operaciones sin territorio asignado.
* **Jerarquía:** `Grupo_Region` $\rightarrow$ `Pais_Region` $\rightarrow$ `Territorio`.
* **Atributos:** `sk_territorio` (PK sustituta), `territoryid` (NK), `nombre_territorio`, `pais_region_code`, `grupo_region`.

#### 4. `Dim_Oferta_Especial`

* **Granularidad:** Un registro por promoción o esquema de descuento (`specialofferid`).
* **Jerarquía:** `Categoria_Oferta` $\rightarrow$ `Tipo_Oferta` $\rightarrow$ `Oferta_Especial`.
* **Atributos:** `sk_oferta` (PK sustituta), `specialofferid` (NK), `descripcion_oferta`, `tipo_oferta`, `categoria_oferta`, `porcentaje_descuento` (`discountpct`), `fecha_inicio`, `fecha_fin`, `es_con_descuento` (booleano para separar `specialofferid = 1` de promociones activas).

---

### 8.4.3 Medidas derivadas (KPIs analíticos)

Además de las medidas base almacenadas en las tablas de hechos, la capa dimensional define indicadores calculados dinámicamente al agregar por cualquier nivel de jerarquía (categoría, territorio, oferta o período):

* **`% Margen Bruto`:** $\frac{\sum \text{margen\_bruto}}{\sum \text{ingreso\_neto}} \times 100$ (mide la rentabilidad porcentual tras aplicar descuentos).
* **`Tasa de Descuento Promedio (%)`:** $\frac{\sum \text{monto\_descuento}}{\sum \text{ingreso\_bruto}} \times 100$ (evalúa la intensidad real del descuento otorgado en D2).
* **`Variación de Unidades Vendidas (%)`:** $\frac{\text{Unidades}_{\text{actual}} - \text{Unidades}_{\text{base}}}{\text{Unidades}_{\text{base}}} \times 100$ (cuantifica el impacto de una promoción en D2 o la caída de demanda en D10).

---

### Esquema visual del modelo dimensional

```mermaid
erDiagram
    DIM_TIEMPO ||--o{ FACT_VENTAS_OFERTAS : "sk_fecha"
    DIM_PRODUCTO ||--o{ FACT_VENTAS_OFERTAS : "sk_producto"
    DIM_TERRITORIO ||--o{ FACT_VENTAS_OFERTAS : "sk_territorio"
    DIM_OFERTA_ESPECIAL ||--o{ FACT_VENTAS_OFERTAS : "sk_oferta"

    DIM_TIEMPO ||--o{ FACT_INVENTARIO_RENTABILIDAD : "sk_fecha"
    DIM_PRODUCTO ||--o{ FACT_INVENTARIO_RENTABILIDAD : "sk_producto"

    DIM_PRODUCTO {
        int sk_producto PK
        int productid NK
        varchar productnumber
        varchar nombre_producto
        varchar categoria
        varchar subcategoria
        numeric costo_estandar
        numeric precio_lista
        varchar estado_ciclo_vida
    }

    DIM_TIEMPO {
        int sk_fecha PK
        date fecha
        int anio
        int trimestre
        int mes
        varchar nombre_mes
        int dia_mes
    }

    DIM_TERRITORIO {
        int sk_territorio PK
        int territoryid NK
        varchar nombre_territorio
        varchar pais_region_code
        varchar grupo_region
    }

    DIM_OFERTA_ESPECIAL {
        int sk_oferta PK
        int specialofferid NK
        varchar descripcion_oferta
        varchar tipo_oferta
        varchar categoria_oferta
        numeric porcentaje_descuento
    }

    FACT_VENTAS_OFERTAS {
        int sk_fecha FK
        int sk_producto FK
        int sk_territorio FK
        int sk_oferta FK
        int salesorderid
        int salesorderdetailid
        int unidades_vendidas
        numeric ingreso_bruto
        numeric monto_descuento
        numeric ingreso_neto
        numeric costo_total_vendido
        numeric margen_bruto
    }

    FACT_INVENTARIO_RENTABILIDAD {
        int sk_fecha FK
        int sk_producto FK
        int unidades_stock
        numeric valor_inventario
        int unidades_vendidas_periodo
        numeric margen_bruto_periodo
        numeric indice_rotacion
    }

```

¿Quieres que continuemos ahora con **8.5 (Mapeo de datos)** y **8.6 (Especificación de transformaciones)** con el mismo nivel de detalle?









#### 8.3 y 8.4 DWH empresarial y modelo dimensional

En el **DWH empresarial** agrupamos la información para que no esté partida en mil pedazos: producto con su categoría y subcategoría, detalle de ventas ya cruzado con su cabecera y con el costo estándar del producto, ofertas con su producto asociado, territorios y existencias de inventario.

Ya en el **modelo dimensional**, armamos dos tablas de hechos y dimensiones compartidas (conformadas):

* **`Fact_Ventas_Ofertas`** (cada fila es una línea de una orden de venta): cruza con `Dim_Tiempo`, `Dim_Producto`, `Dim_Territorio` y `Dim_Oferta_Especial`. Sirve un montón para **D2** (ver qué pasa con unidades vendidas, descuentos, ingresos netos y margen bruto cuando hay oferta).


* **`Fact_Inventario_Rentabilidad`** (cada fila representa un producto en un corte/período): cruza con `Dim_Tiempo`, `Dim_Producto` y `Dim_Territorio`. Ayuda sobre todo en **D10** (stock disponible, valor del inventario, ventas del período, margen y rotación).


* **Dimensiones y jerarquías:**
* `Dim_Producto` (conformada): `Categoría` $\rightarrow$ `Subcategoría` $\rightarrow$ `Producto`.


* `Dim_Tiempo` (conformada): `Año` $\rightarrow$ `Trimestre` $\rightarrow$ `Mes` $\rightarrow$ `Día`.


* `Dim_Territorio`: `Grupo` $\rightarrow$ `País/Región` $\rightarrow$ `Territorio`.


* `Dim_Oferta_Especial`: tipo de oferta, descripción, porcentaje de descuento y vigencia.





---

### 8.5 a 8.8 Mapeo, transformaciones y carga (sin humo)

* **Mapeo (8.5):** cada campo de origen (por ejemplo `salesorderdetail.orderqty`, `unitprice`, `unitpricediscount`, `product.standardcost`) se mapea a su columna en el DWH empresarial y luego a su medida o atributo dimensional, asignando claves sustitutas (`sk_*`) para no depender solo de los IDs crudos del sistema transaccional.


* **Transformaciones (8.6):** no basta con poner "se limpian datos". Hay que decir qué falla y qué haces:


* Si falta territorio o subcategoría (`NULL`), usas `COALESCE` y un valor por defecto (*"Sin asignar"*) para que la fila no desaparezca en un `JOIN`.
* Calculas en la capa de transformación `ingreso_bruto = orderqty * unitprice`, `descuento = ingreso_bruto * unitpricediscount`, `ingreso_neto = ingreso_bruto - descuento` y `margen_bruto = ingreso_neto - (orderqty * standardcost)`.
* Filtras cantidades inválidas (`orderqty <= 0`) y conviertes fechas a tipo fecha limpia (`::date`) para enlazar con `Dim_Tiempo`.


* **Carga de dimensiones (8.7):** extraes de Staging, limpias, creas o buscas la clave sustituta `sk_*` y defines cómo tratar cambios: actualizar directo (**SCD Tipo 1**) cuando solo importa el valor actual, o guardar historial (**SCD Tipo 2**) si necesitas conservar cómo estaban antes ciertos valores.


* **Carga de hechos (8.8):** tomas las líneas válidas, buscas las `sk_*` de cada dimensión, calculas las medidas y mandas a una tabla de error/cuarentena lo que venga roto o incompleto.



---

### 8.9 Ejemplo con los datos reales que ya sacaste

Con tus filas reales de Postgres (`productid` `1`, `2`, `3`, `4` y `316` — *Adjustable Race*, *Bearing Ball*, *BB Ball Bearing*, *Headset Ball Bearings*, *Blade* — todos con `standardcost = 0.0`, `listprice = 0.0` y `stock_total` entre `1085` y `1361`):

1. **Dato original:** salen de `production.product` y `production.productinventory` con costo `0.0`, precio `0.0` y stocks altos (`1085`, `1109`, `1352`, `1322`, `1361`).
2. **Al transformarlo:** al ver `standardcost = 0.0` y `listprice = 0.0`, el proceso les pone una marca (`flag_costo_precio_cero = true`) para que no calculen porcentajes de margen falsos ni rompan fórmulas con divisiones por cero, pero sí conservan el conteo real de unidades en inventario.
3. **Resultado en el modelo:** entran a `Dim_Producto` y `Fact_Inventario_Rentabilidad` con sus unidades reales en stock, lo que en **D10** permite revisar por qué hay más de mil unidades de esos artículos y si corresponden a componentes internos o productos a revisar/descontinuar.








¡Claro que sí, retrocedamos y aclaremos el panorama con calma!

### 1. ¿La base de datos es funcional?

En tu captura anterior se veía la terminal `psql` conectada a la base `Adventureworks` y el listado de tablas cargadas por el usuario `postgres`, y me diste las 68 tablas exactas de tu base (divididas en `humanresources`, `person`, `production`, `purchasing` y `sales`). **La estructura está cargada**, aunque para darla por 100 % funcional a nivel de datos conviene verificar con un par de `SELECT COUNT(*)` que las tablas que vas a usar tengan filas y no estén vacías (a veces en scripts de carga un CSV falla o queda a medias).

### 2. ¿Por qué parecía enredado?

Porque antes habíamos mezclado el avance de las secciones con datos de ejemplo sueltos. En la **Tarea #2** (`Diseño y especificación del Data Warehouse`), el orden lógico es exactamente el que pides: **primero conocer y analizar tu base de datos (`8.1`), escoger solo lo que te sirve para tus dos decisiones —D2: Lanzar una oferta especial para un producto y D10: Descontinuar la producción de un producto— y dejar fuera el resto**.

---

## Tarea #2 — Diseño y especificación del Data Warehouse (basada en las tablas de tu base)

### 8.1 Análisis de las fuentes de datos

#### A. Resumen de la fuente de datos

La fuente operacional es tu base de datos **Adventureworks** en **PostgreSQL** (cargada desde el repositorio `adventure-works-postgres` / script `install.sql` de Lorin Thwaits, basado en AdventureWorks 2014 OLTP). Contiene **68 tablas** repartidas en cinco esquemas:

* `humanresources` (6 tablas)
* `person` (13 tablas)
* `production` (25 tablas)
* `purchasing` (5 tablas)
* `sales` (19 tablas)

Para este proyecto **no** se usa toda la base. Solo se extraen las tablas de **`production`** y **`sales`** necesarias para evaluar **D2 (Lanzar una oferta especial para un producto)** y **D10 (Descontinuar la producción de un producto)**.

#### B. Selección explícita: qué tablas de tu base SÍ entran y cuáles NO

De las **68 tablas** que listaste, este es el filtro concreto para **D2** y **D10**:

* **Tablas que SÍ seleccionamos (9 tablas):**
* `production.product` (datos del producto, costos estándar, precios de lista y fechas de venta/retiro)
* `production.productsubcategory` (subcategoría del producto)
* `production.productcategory` (categoría principal del producto)
* `production.productinventory` (cantidad en inventario por ubicación para calcular stock y rotación)
* `sales.salesorderheader` (fecha de la orden, estado y territorio de venta)
* `sales.salesorderdetail` (líneas vendidas: cantidad, precio unitario, descuento unitario, producto y oferta)
* `sales.specialoffer` (tipo, categoría, porcentaje de descuento y vigencia de la oferta especial)
* `sales.specialofferproduct` (relación entre ofertas especiales y productos)
* `sales.salesterritory` (territorio y región geográfica de venta)


* **Tablas que NO seleccionamos (59 tablas restantes) y por qué:**
* `humanresources.*` (`department`, `employee`, `employeedepartmenthistory`, `employeepayhistory`, `jobcandidate`, `shift`): hablan de empleados, turnos y salarios, no del ciclo o promoción de un producto.
* `person.*` (`address`, `addresstype`, `businessentity`, `businessentityaddress`, `businessentitycontact`, `contacttype`, `countryregion`, `emailaddress`, `password`, `person`, `personphone`, `phonenumbertype`, `stateprovince`): datos de contacto, direcciones o credenciales de personas; no son necesarios para analizar ofertas o descontinuación de productos.
* `purchasing.*` (`productvendor`, `purchaseorderdetail`, `purchaseorderheader`, `shipmethod`, `vendor`): corresponden a compras a proveedores y métodos de envío, no a ventas promocionales ni descontinuación de producción del catálogo.
* Resto de `production.*` (`billofmaterials`, `culture`, `document`, `illustration`, `location`, `productcosthistory`, `productdescription`, `productdocument`, `productlistpricehistory`, `productmodel`, `productmodelillustration`, `productmodelproductdescriptionculture`, `productphoto`, `productproductphoto`, `productreview`, `scrapreason`, `transactionhistory`, `transactionhistoryarchive`, `unitmeasure`, `workorder`, `workorderrouting`): detalles de ingeniería, documentos, fotos, reseñas o trazabilidad de taller que exceden el subconjunto mínimo suficiente para D2 y D10.


* Resto de `sales.*` (`countryregioncurrency`, `creditcard`, `currency`, `currencyrate`, `customer`, `personcreditcard`, `salesorderheadersalesreason`, `salesperson`, `salespersonquotahistory`, `salesreason`, `salestaxrate`, `salesterritoryhistory`, `shoppingcartitem`, `store`): tarjetas, monedas, vendedores, motivos de venta o carrito de compras que no necesitamos para el alcance definido.

#### Tablas excluidas y justificación

| Conjunto excluido | Tablas principales | Justificación |
|---|---|---|
| `humanresources.*` y `person.*` | Empleados, candidatos, turnos, salarios, direcciones, contactos y credenciales | No intervienen en el análisis de promociones, ventas por producto o descontinuación. |
| `purchasing.*` | Órdenes de compra, proveedores y recepción | Describen abastecimiento y compras; no son necesarias para medir la demanda comercial ni el stock requerido por el alcance definido. |
| `production.*` restante | BOM, documentos, fotos, reseñas, costos históricos, manufactura y rutas de trabajo | Presentan detalle técnico o documental ajeno a las decisiones D2 y D10. |
| `sales.*` restante | Clientes, vendedores, tarjetas, monedas, motivos de venta, carrito e impuestos | No son indispensables para calcular unidades vendidas, descuentos, ingreso neto, margen e inventario del producto. |

Esta selección sigue el principio de minimización de datos y evita reproducir indiscriminadamente las tablas que no aportan a las decisiones analizadas.

#### C. Modelo conceptual (MERX) de las 9 tablas seleccionadas

* `production.productcategory` **1:N** `production.productsubcategory` **1:N** `production.product`
* `production.product` **1:N** `production.productinventory`
* `sales.specialoffer` **1:N** `sales.specialofferproduct` **N:1** `production.product`
* `sales.salesterritory` **1:N** `sales.salesorderheader` **1:N** `sales.salesorderdetail` (vinculada a `production.product` y `sales.specialoffer`)

#### D. Catálogo de datos (campos clave de las 9 tablas seleccionadas)

* `production.product`: `productid` (PK), `name`, `productnumber`, `finishedgoodsflag`, `standardcost`, `listprice`, `productsubcategoryid` (FK), `sellstartdate`, `sellenddate`, `discontinueddate`.
* `production.productsubcategory`: `productsubcategoryid` (PK), `productcategoryid` (FK), `name`.
* `production.productcategory`: `productcategoryid` (PK), `name`.
* `production.productinventory`: `productid` (PK/FK), `locationid` (PK/FK), `quantity`.
* `sales.salesorderheader`: `salesorderid` (PK), `orderdate`, `status`, `territoryid` (FK).
* `sales.salesorderdetail`: `salesorderid` (PK/FK), `salesorderdetailid` (PK), `orderqty`, `productid` (FK), `specialofferid` (FK), `unitprice`, `unitpricediscount`.
* `sales.specialoffer`: `specialofferid` (PK), `description`, `discountpct`, `type`, `category`, `startdate`, `enddate`.
* `sales.specialofferproduct`: `specialofferid` (PK/FK), `productid` (PK/FK).
* `sales.salesterritory`: `territoryid` (PK), `name`, `countryregioncode`, `group`.

---

### 8.2 Arquitectura de la solución

Sigue la secuencia obligatoria: `Fuentes de datos` $\rightarrow$ `Staging` $\rightarrow$ `Data Warehouse empresarial` $\rightarrow$ `Data Warehouse informacional / dimensional` $\rightarrow$ `Capa analítica` $\rightarrow$ `Usuarios finales`:

* **Fuentes de datos:** Las 9 tablas seleccionadas de `Adventureworks` en PostgreSQL.
* **Staging:** Copia cruda de esas 9 tablas (solo columnas seleccionadas) para aislar la extracción y validar que existan filas y claves.
* **Data Warehouse empresarial:** Tablas integradas y limpias del subconjunto (`dwh_producto`, `dwh_territorio`, `dwh_oferta_especial`, `dwh_venta_detalle`, `dwh_inventario_stock`) con reglas de consistencia.
* **Data Warehouse informacional / dimensional:** Tablas de hechos (`Fact_Ventas_Ofertas`, `Fact_Inventario_Rentabilidad`) y dimensiones (`Dim_Producto`, `Dim_Tiempo`, `Dim_Territorio`, `Dim_Oferta_Especial`).
* **Capa analítica:** Medidas, KPIs y consultas analíticas para responder las preguntas de D2 y D10.
* **Usuarios finales:** Áreas comercial y de operaciones/producción de AdventureWorks.

---

### 8.3 Diseño del Data Warehouse empresarial

* `dwh_producto` (1 fila por `productid`): une `product`, `productsubcategory` y `productcategory` para tener categoría, subcategoría, costos, precios y ciclo de vida en una sola entidad de negocio.
* `dwh_territorio` (1 fila por `territoryid`): limpia y estandariza `salesterritory` (`territoryid`, nombre, país/región, grupo).
* `dwh_oferta_especial` (1 fila por `specialofferid` y `productid`): integra `specialoffer` y `specialofferproduct` para conocer tipo, descuento y vigencia por producto.
* `dwh_venta_detalle` (1 fila por `salesorderid` + `salesorderdetailid`): une `salesorderdetail`, `salesorderheader` y el `standardcost` del producto para calcular ingreso bruto, descuento, ingreso neto y margen bruto.
* `dwh_inventario_stock` (1 fila por `productid` y `locationid`, o agregada por `productid`): combina `productinventory` y `standardcost` para medir stock y valor en inventario.

---

### 8.4 Diseño dimensional

* **Hechos:**
* `Fact_Ventas_Ofertas` (granularidad: línea de venta `salesorderid` + `salesorderdetailid`; dimensiones: `Dim_Tiempo`, `Dim_Producto`, `Dim_Territorio`, `Dim_Oferta_Especial`; medidas: `Unidades_Vendidas`, `Ingreso_Bruto`, `Monto_Descuento`, `Ingreso_Neto`, `Costo_Total_Vendido`, `Margen_Bruto`).
* `Fact_Inventario_Rentabilidad` (granularidad: `productid` y corte/período; dimensiones: `Dim_Tiempo`, `Dim_Producto`, `Dim_Territorio`; medidas: `Unidades_Stock`, `Valor_Inventario`, `Unidades_Vendidas_Periodo`, `Margen_Bruto_Periodo`, `Indice_Rotacion`).


* **Dimensiones:** `Dim_Producto` (conformada; jerarquía `Categoría -> Subcategoría -> Producto`), `Dim_Tiempo` (conformada; jerarquía `Año -> Trimestre -> Mes -> Día`), `Dim_Territorio` (jerarquía `Grupo -> País/Región -> Territorio`), `Dim_Oferta_Especial`.
* **Medidas derivadas:** `% Margen Bruto`, `Tasa de Descuento Promedio`, `Variación de Unidades Vendidas`.

---

### 8.5 a 8.8 Mapeo, transformaciones y cargas

* **8.5 Mapeo:** Cada campo de las 9 tablas de origen se enlaza a su atributo en el DWH empresarial y luego a su dimensión o tabla de hechos (con claves sustitutas `sk_*`).
* **8.6 Transformaciones:** Resolver nulos con valores por defecto (`COALESCE` / *"No aplica"*), filtrar cantidades inválidas (`orderqty > 0`), normalizar fechas a `date` y calcular `ingreso_bruto`, `descuento_monto`, `ingreso_neto` y `margen_bruto`.
* **8.7 Carga de dimensiones:** Extraer desde Staging, aplicar limpieza, asignar claves sustitutas `sk_*` (conservando IDs de origen) y manejar cambios de atributos (SCD Tipo 1 para actualización directa o Tipo 2 si se requiere historial).
* **8.8 Carga de hechos:** Leer líneas válidas de venta e inventario, resolver claves sustitutas de dimensiones (`sk_producto`, `sk_territorio`, `sk_oferta`, `sk_fecha`), calcular medidas y enviar a cuarentena registros incompletos o con claves rotas.

---

### 8.9 Ejemplos con datos reales (usando los 5 productos que ya sacaste)

Con las filas reales que extrajiste (`1: Adjustable Race`, `2: Bearing Ball`, `3: BB Ball Bearing`, `4: Headset Ball Bearings`, `316: Blade`, con `standardcost = 0.0`, `listprice = 0.0` y stock de `1,085` a `1,361` unidades):

* **Origen (`production.product` + `production.productinventory`):** Registros con `standardcost = 0.0`, `listprice = 0.0` y `stock_total` entre `1085` y `1361`.
* **Intermedio / DWH empresarial:** Se detecta que `standardcost` y `listprice` son `0.0` (típico de piezas/componentes internos o sin precio de lista asignado) y se etiquetan para no generar divisiones entre cero ni falsos márgenes porcentuales en **D10**, manteniendo su conteo físico real de unidades en `dwh_inventario_stock`.
* **Modelo dimensional:** Cargan en `Dim_Producto` y `Fact_Inventario_Rentabilidad` con sus unidades reales de stock (`1085`, `1109`, `1352`, `1322`, `1361`) y `Valor_Inventario = 0.00` bajo costo estándar actual.

---

### ¿Cómo comprobamos rápido que todo está bien y qué hacemos luego?

1. Corre un `SELECT COUNT(*)` en esas **9 tablas** en tu `psql` para confirmar que todas tienen datos cargados (es decir, que la base está 100 % funcional para tus consultas).
2. Dime si este esquema de **8.1 a 8.9** te queda claro o si quieres ajustar alguna de las 9 tablas elegidas antes de pasar a la **Tarea #3**.