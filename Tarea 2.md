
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
Una descripción completa de cada tabla dentro de la fuente de datos. Este catálogo 
debe incluir:
Nombre y propósito de la tabla.
Lista de campos, incluyendo nombre, tipo de dato, restricciones y descripción de negocio

### Selección de datos: 
> Deberá identificarse explícitamente:
qué tablas son necesarias.
qué atributos son necesarios.
cuáles no son necesarios.
por qué se selecciona cada elemento relevante.
El estudiante deberá evitar reproducir indiscriminadamente todo el esquema de la base de datos original.

Para este proyecto no se usa toda la base. Solo se extraen las tablas de **`production`** y **`sales`** necesarias para evaluar **D2 (Lanzar una oferta especial para un producto)** y **D10 (Descontinuar la producción de un producto)**.

De las 68 tablas, nos quedamos solo con **9** porque el resto no aporta a decidir sobre ofertas promocionales o retiro de productos:

* **Las 9 que SÍ van:**
* `production.product`, `production.productsubcategory` y `production.productcategory`: para saber qué producto es, de qué categoría/subcategoría viene, cuánto cuesta producirlo (`standardcost`), a qué precio de lista sale (`listprice`) y sus fechas de venta/retiro.
* `production.productinventory`: cuántas unidades hay guardadas para medir stock y rotación.
* `sales.salesorderheader` y `sales.salesorderdetail`: cada venta, fecha, territorio, cantidad vendida, precio unitario y descuento aplicado.
* `sales.specialoffer` y `sales.specialofferproduct`: qué ofertas existen, qué descuento dan, cuándo aplican y a qué productos tocan.
* `sales.salesterritory`: de qué zona o región viene la venta.


* **Las 59 que NO van (y por qué las dejamos fuera):**
* `humanresources.*` y `person.*`: empleados, turnos, salarios, direcciones o contactos; no cambian si conviene hacer una oferta o sacar un producto de producción.
* `purchasing.*`: compras a proveedores o envíos; aquí nos enfocamos en ventas/ofertas y ciclo/rentabilidad del producto, no en negociar con proveedores.
* El resto de `production.*` y `sales.*` (como `workorder`, `billofmaterials`, `document`, `productphoto`, `creditcard`, `shoppingcartitem`, etc.): meter todo eso sería ruido innecesario para D2 y D10.



El **modelo conceptual (MERX)** de esas 9 tablas es simple: `productcategory` agrupa `productsubcategory`, que agrupa `product`; `product` se relaciona con `productinventory` (stock) y, vía `specialofferproduct`, con `specialoffer` (promociones); por otro lado, `salesterritory` alimenta `salesorderheader`, que tiene sus líneas en `salesorderdetail` apuntando a producto y oferta.

---

### 8.2 Arquitectura por capas 

El proyecto pide seguir este recorrido exacto:
`Fuentes de datos` $\rightarrow$ `Staging` $\rightarrow$ `Data Warehouse empresarial` $\rightarrow$ `Data Warehouse informacional / dimensional` $\rightarrow$ `Capa analítica` $\rightarrow$ `Usuarios finales`.

En palabras sencillas:

1. **Fuentes de datos:** las 9 tablas elegidas de tu `Adventureworks` en Postgres.
2. **Staging:** una zona de paso donde copias esas tablas/columnas tal cual llegan para no tocar la base original y poder revisar cargas o reintentar sin miedo.


3. **DWH empresarial:** donde unificas y limpias esas piezas en entidades coherentes del negocio (`dwh_producto`, `dwh_territorio`, `dwh_oferta_especial`, `dwh_venta_detalle`, `dwh_inventario_stock`) con reglas claras.


4. **DWH informacional / dimensional:** el modelo listo para analizar rápido (hechos y dimensiones).


5. **Capa analítica:** las fórmulas de KPIs y consultas que responden las preguntas de D2 y D10.


6. **Usuarios finales:** quien toma decisiones comerciales (ofertas) y de producción/operaciones (descontinuar productos).



---

### 8.3 y 8.4 DWH empresarial y modelo dimensional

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