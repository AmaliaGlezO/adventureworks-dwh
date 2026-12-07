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
        int productid UK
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
        int territoryid UK
        varchar nombre_territorio
        varchar pais_region_code
        varchar grupo_region
    }

    DIM_OFERTA_ESPECIAL {
        int sk_oferta PK
        int specialofferid UK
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
---

## 8.5 Mapeo de datos

El mapeo conecta cada campo útil de las **9 tablas seleccionadas** de `Adventureworks` en PostgreSQL con su representación en el **Data Warehouse empresarial** (8.3) y luego con las tablas de hechos y dimensiones del **modelo dimensional** (8.4), incorporando claves sustitutas (`sk_*`) y manteniendo trazabilidad hacia las claves naturales (`productid`, `territoryid`, `specialofferid`, `salesorderid`, `salesorderdetailid`).

| Origen (`PostgreSQL`) | Campo origen | Capa intermedia / DWH empresarial | Destino dimensional (`Hechos / Dimensiones`) |
| --- | --- | --- | --- |
| `production.product` | `productid`, `name`, `productnumber`, `finishedgoodsflag`, `standardcost`, `listprice`, `sellstartdate`, `sellenddate`, `discontinueddate` | `dwh_producto` (`productid`, `nombre_producto`, `standardcost`, `listprice`, ciclo de vida y bandera de costo/precio en cero) | `Dim_Producto` (`sk_producto`, `productid` NK, jerarquía y atributos de producto) |
| `production.productsubcategory` | `productsubcategoryid`, `productcategoryid`, `name` | `dwh_producto` (`subcategoria_nombre`) | `Dim_Producto` (`subcategoria`) |
| `production.productcategory` | `productcategoryid`, `name` | `dwh_producto` (`categoria_nombre`) | `Dim_Producto` (`categoria`) |
| `production.productinventory` | `productid`, `locationid`, `quantity` | `dwh_inventario_stock` (`productid`, `locationid`, `quantity`, `valor_stock_estandar`) | `Fact_Inventario_Rentabilidad` (`unidades_stock`, `valor_inventario` por corte y `sk_producto`) |
| `sales.salesterritory` | `territoryid`, `name`, `countryregioncode`, `group` | `dwh_territorio` (`territoryid`, `nombre_territorio`, `pais_region_code`, `grupo_region`) | `Dim_Territorio` (`sk_territorio`, `territoryid` NK, `nombre_territorio`, `pais_region_code`, `grupo_region`) |
| `sales.specialoffer` | `specialofferid`, `description`, `discountpct`, `type`, `category`, `startdate`, `enddate` | `dwh_oferta_especial` (`specialofferid`, `descripcion_oferta`, `discountpct`, `tipo_oferta`, `categoria_oferta`, vigencia) | `Dim_Oferta_Especial` (`sk_oferta`, `specialofferid` NK, atributos de promoción y vigencia) |
| `sales.specialofferproduct` | `specialofferid`, `productid` | `dwh_oferta_especial` (relación válida `specialofferid` + `productid`) | `Fact_Ventas_Ofertas` (`sk_oferta` y `sk_producto` asociados a la línea vendida) |
| `sales.salesorderheader` | `salesorderid`, `orderdate`, `status`, `territoryid` | `dwh_venta_detalle` (`salesorderid`, `orderdate`, `territoryid`) | `Fact_Ventas_Ofertas` (`sk_fecha` vía `orderdate`, `sk_territorio`, `salesorderid`) |
| `sales.salesorderdetail` | `salesorderid`, `salesorderdetailid`, `orderqty`, `productid`, `specialofferid`, `unitprice`, `unitpricediscount` | `dwh_venta_detalle` (`orderqty`, `unitprice`, `unitpricediscount`, `ingreso_bruto`, `descuento_monto`, `ingreso_neto`, `margen_bruto`) | `Fact_Ventas_Ofertas` (`unidades_vendidas`, `ingreso_bruto`, `monto_descuento`, `ingreso_neto`, `costo_total_vendido`, `margen_bruto`) |

---

## 8.6 Especificación de transformaciones

Cada transformación responde a un problema concreto de los datos operacionales de AdventureWorks para **D2** y **D10**, indicando qué se hace y qué resultado se espera:

* **Nulos en relaciones opcionales (`productsubcategoryid`, `productcategoryid`, `territoryid`):**
* *Problema:* Un `INNER JOIN` descartaría productos sin subcategoría/categoría o ventas sin territorio asignado.
* *Transformación:* Aplicar `LEFT JOIN` y `COALESCE` hacia un valor por defecto controlado (ej. *"Sin categoría"*, *"Sin subcategoría"*, *"Sin territorio"*).
* *Resultado esperado:* Se conservan todos los registros válidos de productos y órdenes sin perder totales en agregaciones.


* **Cálculo de montos de venta, descuento y margen bruto:**
* *Problema:* La tabla de detalle trae `orderqty`, `unitprice` y `unitpricediscount` (en proporción decimal), mientras que el costo unitario está en `production.product` y el margen no viene calculado.
* *Transformación:* Calcular `ingreso_bruto = orderqty * unitprice`, `descuento_monto = ingreso_bruto * unitpricediscount`, `ingreso_neto = ingreso_bruto - descuento_monto`, `costo_total_vendido = orderqty * standardcost` y `margen_bruto = ingreso_neto - costo_total_vendido`.
* *Resultado esperado:* Medidas consistentes en el DWH y en `Fact_Ventas_Ofertas` para evaluar el impacto real de las ofertas en ingresos y márgenes (D2) y la rentabilidad de cada producto (D10).


* **Registros con `standardcost = 0` o `listprice = 0`:**
* *Problema:* En la base real existen artículos con costo o precio en `0.0` y altos volúmenes de stock; calcular porcentajes de margen sobre cero genera divisiones entre cero o métricas engañosas.
* *Transformación:* Conservar el registro y asignar una bandera `flag_costo_precio_cero` (`true`/`false`), evitando calcular porcentajes de margen inválidos cuando el denominador es cero.
* *Resultado esperado:* Cálculos de KPIs numéricamente seguros y visibilidad explícita en D10 de productos con costo/precio en cero y stock acumulado.


* **Filtrado de cantidades y estados no válidos:**
* *Problema:* Cantidades nulas, cero o negativas (`orderqty <= 0`) o órdenes anuladas/inválidas distorsionan unidades vendidas y márgenes.
* *Transformación:* Filtrar `orderqty > 0`, `unitprice >= 0`, `unitpricediscount BETWEEN 0 AND 1` y excluir estados cancelados según la regla de cabecera de orden.
* *Resultado esperado:* Series de ventas y márgenes limpias para calcular variaciones de demanda y rotación.


* **Normalización de fechas y ciclo de vida:**
* *Problema:* Las marcas temporales (`timestamp`) dificultan el cruce directo con una dimensión diaria (`Dim_Tiempo`) y la lectura rápida del estado comercial del producto.
* *Transformación:* Convertir fechas a `::date` para obtener `sk_fecha` (`YYYYMMDD`) y clasificar `estado_ciclo_vida` (*Vigente*, *Fin de venta*, *Descontinuado*) a partir de `sellenddate` y `discontinueddate`.
* *Resultado esperado:* Cruces temporales uniformes y filtros claros de vigencia para D2 y D10.


---

## 8.7 Procesamiento de dimensiones

El procesamiento de dimensiones toma las entidades limpias del Data Warehouse empresarial (`dwh_producto`, `dwh_territorio`, `dwh_oferta_especial` y el calendario generado para `Dim_Tiempo`) y las carga en el modelo dimensional de forma ordenada y reproducible:

1. **Extracción y limpieza:** Se leen los registros validados desde el DWH empresarial, verificando unicidad por clave natural (`productid`, `territoryid`, `specialofferid`, `fecha`), estandarizando textos y asegurando la existencia de miembros por defecto (como *"Sin categoría"*, *"Sin subcategoría"* o *"Sin territorio"*) para evitar claves huérfanas al cargar los hechos.
2. **Asignación de claves sustitutas (`sk_*`):** A cada miembro nuevo se le asigna un identificador entero autogenerado (`sk_producto`, `sk_territorio`, `sk_oferta`, `sk_fecha` en formato `YYYYMMDD`), conservando la clave natural (`NK`) del origen como atributo de referencia y trazabilidad.
3. **Estrategia ante cambios en los datos (Slowly Changing Dimensions - SCD):**
* **SCD Tipo 1 (sobrescritura directa):** Se aplica en `Dim_Territorio` y en atributos descriptivos estáticos de `Dim_Producto` (como correcciones ortográficas en el nombre o jerarquía de categoría/subcategoría), donde interesa reflejar el estado vigente sin duplicar filas.
* **SCD Tipo 2 (conservación de historial con vigencia):** Se aplica cuando cambian `costo_estandar` (`standardcost`), `precio_lista` (`listprice`) o `estado_ciclo_vida` en `Dim_Producto`, registrando fechas de vigencia (`fecha_desde`, `fecha_hasta`) y un indicador `es_registro_actual`. Esto permite analizar en **D2** y **D10** qué costo o precio tenía el producto al momento de aplicarse una oferta o evaluarse su margen histórico.



---

## 8.8 Procesamiento de hechos

El procesamiento de las tablas de hechos (`Fact_Ventas_Ofertas` y `Fact_Inventario_Rentabilidad`) se ejecuta siempre **después** de actualizar las dimensiones para garantizar la integridad referencial:

1. **Origen y granularidad:**
* `Fact_Ventas_Ofertas` parte de `dwh_venta_detalle` respetando la granularidad de una fila por línea de orden de venta (`salesorderid` + `salesorderdetailid`).
* `Fact_Inventario_Rentabilidad` parte de `dwh_inventario_stock` cruzado con las agregaciones periódicas de `dwh_venta_detalle`, consolidando una fila por producto (`productid`) y fecha de corte.


2. **Búsqueda de claves dimensionales (Lookups):** Para cada registro de hecho se buscan las claves sustitutas vigentes en las dimensiones (`sk_fecha`, `sk_producto`, `sk_territorio`, `sk_oferta`) cruzando por sus claves naturales (`orderdate`, `productid`, `territoryid`, `specialofferid`).
3. **Cálculo de medidas:** Se transfieren las medidas aditivas ya validadas (`unidades_vendidas`, `ingreso_bruto`, `monto_descuento`, `ingreso_neto`, `costo_total_vendido`, `margen_bruto`) y, en el caso de inventario y rentabilidad periódica, se consolidan `unidades_stock`, `valor_inventario` e `indice_rotacion`.
4. **Tratamiento de registros incompletos o con errores:**
* Si falta un atributo opcional (por ejemplo, `territoryid` nulo en `salesorderheader`), el lookup asigna automáticamente la `sk_territorio` del miembro reservado *"Sin territorio"* para no perder la venta.
* Si un registro presenta claves críticas inexistentes (`productid` no encontrado en `Dim_Producto`) o valores inválidos (`orderqty <= 0` o `quantity < 0`), el registro **no se inserta** en la tabla de hechos; se desvía a una **tabla de cuarentena/auditoría** con el motivo del rechazo y la fecha de carga para su revisión posterior.

---

