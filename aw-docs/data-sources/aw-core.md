# AdventureWorks Core

## Resumen

AdventureWorks Core representa la base de datos referente a toda la dinámica de la empresa AdventureWorks. En ella se distinguen dominios que abarcan ventas, compras, productos, entidades comerciales, envíos, ubicaciones y recursos humanos. Todos estos dominios se analizarán detalladamente en esta documentación.

## Modelo conceptual

Una representación conceptual de la fuente de datos mediante el Modelo Entidad Relacionalidad Extendido (MERX), que muestra las entidades, sus interrelaciones y sus atributos.

## Modelo lógico

Una representación lógica del modelo de datos de AdventureWorks.

## Catálogo de datos

### Address

Direcciones asociadas a personas y entidades comerciales.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| AddressID | int | NOT NULL | PK | Identificador único de la dirección. |
| AddressLine1 | nvarchar(60) | NOT NULL | — | Primera línea de la dirección. |
| AddressLine2 | nvarchar(60) | NULL | — | Línea secundaria opcional de la dirección. |
| City | nvarchar(30) | NOT NULL | — | Ciudad. |
| StateProvinceID | int | NOT NULL | FK | Provincia o estado asociado. |
| PostalCode | nvarchar(15) | NOT NULL | — | Código postal. |
| SpatialLocation | geography | NULL | — | Ubicación geográfica. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### AddressType

Tipos de dirección asociados a entidades comerciales.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| AddressTypeID | int | NOT NULL | PK | Identificador único del tipo de dirección. |
| Name | nvarchar(50) | NOT NULL | — | Nombre del tipo de dirección, como envío o facturación. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### BillOfMaterials

Lista de componentes necesarios para fabricar o ensamblar un producto.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| BillOfMaterialsID | int | NOT NULL | PK | Identificador único de la lista de materiales. |
| ProductAssemblyID | int | NOT NULL | FK | Producto ensamblado. |
| ComponentID | int | NOT NULL | FK | Componente utilizado en el ensamblaje. |
| StartDate | datetime | NOT NULL | — | Fecha de inicio de vigencia. |
| EndDate | datetime | NULL | — | Fecha de finalización de vigencia. |
| UnitMeasureCode | nchar(3) | NOT NULL | FK | Unidad de medida del componente. |
| BOMLevel | smallint | NOT NULL | — | Nivel jerárquico dentro del ensamblaje. |
| PerAssemblyQty | decimal(8,2) | NOT NULL, DEFAULT 1.00 | — | Cantidad del componente por unidad ensamblada. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### BusinessEntity

Entidad comercial genérica que puede representar una persona, tienda, proveedor u otra organización.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| BusinessEntityID | int | NOT NULL | PK | Identificador único de la entidad comercial. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### BusinessEntityAddress

Asocia una entidad comercial con una dirección y su tipo.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| BusinessEntityID | int | NOT NULL | PK, FK | Entidad comercial asociada. |
| AddressID | int | NOT NULL | PK, FK | Dirección asociada. |
| AddressTypeID | int | NOT NULL | PK, FK | Tipo de dirección. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### BusinessEntityContact

Asocia una entidad comercial con una persona de contacto.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| BusinessEntityID | int | NOT NULL | PK, FK | Entidad comercial asociada. |
| PersonID | int | NOT NULL | PK, FK | Persona de contacto. |
| ContactTypeID | int | NOT NULL | PK, FK | Tipo de relación de contacto. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ContactType

Clasifica la relación de una persona con una entidad comercial.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ContactTypeID | int | NOT NULL | PK | Identificador del tipo de contacto. |
| Name | nvarchar(50) | NOT NULL | — | Nombre del tipo de contacto. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### CountryRegion

Países y regiones utilizadas en direcciones y territorios.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| CountryRegionCode | nvarchar(3) | NOT NULL | PK | Código de país o región. |
| Name | nvarchar(50) | NOT NULL | — | Nombre del país o región. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### CountryRegionCurrency

Relación entre países o regiones y las monedas aceptadas.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| CountryRegionCode | nvarchar(3) | NOT NULL | PK, FK | País o región asociada. |
| CurrencyCode | nchar(3) | NOT NULL | PK, FK | Moneda asociada. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### CreditCard

Tarjetas de crédito utilizadas en compras y ventas.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| CreditCardID | int | NOT NULL | PK | Identificador único de la tarjeta. |
| CardType | nvarchar(50) | NOT NULL | — | Tipo de tarjeta. |
| CardNumber | nvarchar(25) | NOT NULL, UNIQUE | — | Número de tarjeta. |
| ExpMonth | tinyint | NOT NULL, entre 1 y 12 | — | Mes de expiración. |
| ExpYear | smallint | NOT NULL | — | Año de expiración. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### Culture

Culturas utilizadas para traducir y localizar información.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| CultureID | nchar(6) | NOT NULL | PK | Identificador de la cultura. |
| Name | nvarchar(50) | NOT NULL | — | Nombre descriptivo de la cultura. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### Currency

Monedas utilizadas en transacciones comerciales.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| CurrencyCode | nchar(3) | NOT NULL | PK | Código ISO de la moneda. |
| Name | nvarchar(50) | NOT NULL | — | Nombre de la moneda. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### CurrencyRate

Tasas de cambio entre pares de monedas en una fecha determinada.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| CurrencyRateID | int | NOT NULL | PK | Identificador único de la tasa. |
| CurrencyRateDate | datetime | NOT NULL | — | Fecha de la tasa de cambio. |
| FromCurrencyCode | nchar(3) | NOT NULL | FK | Moneda de origen. |
| ToCurrencyCode | nchar(3) | NOT NULL | FK | Moneda de destino. |
| AverageRate | money | NOT NULL, mayor que 0 | — | Tasa promedio. |
| EndOfDayRate | money | NOT NULL, mayor que 0 | — | Tasa de cierre. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### Customer

Clientes individuales o corporativos de la empresa.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| CustomerID | int | NOT NULL | PK | Identificador único del cliente. |
| PersonID | int | NULL | FK | Persona asociada, si el cliente es individual. |
| StoreID | int | NULL | FK | Tienda asociada, si el cliente es corporativo. |
| TerritoryID | int | NULL | FK | Región de ventas asociada. |
| AccountNumber | varchar(10) | NOT NULL, UNIQUE | — | Número de cuenta del cliente. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### EmailAddress

Direcciones de correo electrónico asociadas a personas.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| BusinessEntityID | int | NOT NULL | PK, FK | Persona asociada. |
| EmailAddressID | int | NOT NULL | PK | Identificador de la dirección de correo. |
| EmailAddress | nvarchar(50) | NOT NULL | — | Dirección de correo electrónico. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### Employee

Empleados de la empresa.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| BusinessEntityID | int | NOT NULL | PK, FK | Identificador del empleado. |
| NationalIDNumber | nvarchar(15) | NOT NULL, UNIQUE | — | Número de identificación nacional. |
| LoginID | nvarchar(256) | NOT NULL, UNIQUE | — | Credencial de acceso. |
| JobTitle | nvarchar(50) | NOT NULL | — | Título del puesto. |
| BirthDate | date | NOT NULL | — | Fecha de nacimiento. |
| MaritalStatus | nchar(1) | NOT NULL, S/M | — | Estado civil. |
| Gender | nchar(1) | NOT NULL, M/F | — | Género. |
| HireDate | date | NOT NULL | — | Fecha de contratación. |
| SalariedFlag | bit | NOT NULL | — | Indica si el empleado es asalariado. |
| VacationHours | smallint | NOT NULL, mayor o igual que 0 | — | Horas acumuladas de vacaciones. |
| SickLeaveHours | smallint | NOT NULL, mayor o igual que 0 | — | Horas acumuladas de licencia médica. |
| CurrentFlag | bit | NOT NULL, DEFAULT 1 | — | Indica si el empleado está activo. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### Illustration

Contenido gráfico asociado a modelos de productos.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| IllustrationID | int | NOT NULL | PK | Identificador único de la ilustración. |
| Diagram | xml | NULL | — | Contenido gráfico en formato XML. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### JobCandidate

Personas candidatas a puestos de empleo.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| JobCandidateID | int | NOT NULL | PK | Identificador del candidato. |
| BusinessEntityID | int | NULL | FK | Empleado asociado, cuando aplica. |
| Resume | xml | NULL | — | Currículum del candidato. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### Location

Ubicaciones físicas utilizadas en producción e inventario.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| LocationID | smallint | NOT NULL | PK | Identificador de la ubicación. |
| Name | nvarchar(50) | NOT NULL | — | Nombre de la ubicación. |
| CostRate | smallmoney | NOT NULL, mayor o igual que 0 | — | Costo por unidad de tiempo. |
| Availability | decimal(8,2) | NOT NULL, entre 0 y 100 | — | Porcentaje de disponibilidad. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### Password

Credenciales de autenticación asociadas a una persona.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| BusinessEntityID | int | NOT NULL | PK, FK | Persona asociada. |
| PasswordHash | varchar(128) | NOT NULL | — | Hash de la contraseña. |
| PasswordSalt | varchar(10) | NOT NULL | — | Sal utilizada para generar el hash. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### Person

Individuos que pueden ser empleados, contactos, clientes o candidatos.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| BusinessEntityID | int | NOT NULL | PK, FK | Identificador de la persona. |
| PersonType | nchar(2) | NOT NULL, EM/SP/SC/IN/VC/GC | — | Tipo de persona. |
| NameStyle | bit | NOT NULL, DEFAULT 0 | — | Estilo de presentación del nombre. |
| Title | nvarchar(8) | NULL | — | Título honorífico. |
| FirstName | nvarchar(50) | NOT NULL | — | Primer nombre. |
| MiddleName | nvarchar(50) | NULL | — | Segundo nombre. |
| LastName | nvarchar(50) | NOT NULL | — | Apellido. |
| Suffix | nvarchar(10) | NULL | — | Sufijo del nombre. |
| EmailPromotion | int | NOT NULL, DEFAULT 0 | — | Nivel de autorización para promociones por correo. |
| AdditionalContactInfo | xml | NULL | — | Información adicional de contacto. |
| Demographics | xml | NULL | — | Datos demográficos. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### PersonCreditCard

Relación entre personas y tarjetas de crédito.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| BusinessEntityID | int | NOT NULL | PK, FK | Persona asociada. |
| CreditCardID | int | NOT NULL | PK, FK | Tarjeta asociada. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### PersonPhone

Números telefónicos asociados a personas.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| BusinessEntityID | int | NOT NULL | PK, FK | Persona asociada. |
| PhoneNumber | nvarchar(25) | NOT NULL | PK | Número telefónico. |
| PhoneNumberTypeID | int | NOT NULL | PK, FK | Tipo de número telefónico. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### PhoneNumberType

Tipos de números telefónicos.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| PhoneNumberTypeID | int | NOT NULL | PK | Identificador del tipo. |
| Name | nvarchar(50) | NOT NULL | — | Nombre del tipo de teléfono. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### Product

Productos vendidos o utilizados en la fabricación de otros productos.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ProductID | int | NOT NULL | PK | Identificador del producto. |
| Name | nvarchar(50) | NOT NULL | — | Nombre del producto. |
| ProductNumber | nvarchar(25) | NOT NULL, UNIQUE | — | Número de identificación comercial. |
| MakeFlag | bit | NOT NULL, DEFAULT 1 | — | Indica si el producto se fabrica internamente. |
| FinishedGoodsFlag | bit | NOT NULL, DEFAULT 1 | — | Indica si es un producto terminado. |
| Color | nvarchar(15) | NULL | — | Color del producto. |
| SafetyStockLevel | smallint | NOT NULL, mayor o igual que 0 | — | Inventario mínimo de seguridad. |
| ReorderPoint | smallint | NOT NULL, mayor o igual que 0 | — | Nivel que activa el reabastecimiento. |
| StandardCost | money | NOT NULL, mayor o igual que 0 | — | Costo estándar. |
| ListPrice | money | NOT NULL, mayor o igual que 0 | — | Precio de lista. |
| Size | nvarchar(5) | NULL | — | Tamaño del producto. |
| SizeUnitMeasureCode | nchar(3) | NULL | FK | Unidad de medida del tamaño. |
| WeightUnitMeasureCode | nchar(3) | NULL | FK | Unidad de medida del peso. |
| Weight | decimal(8,2) | NULL, mayor o igual que 0 | — | Peso del producto. |
| ProductModelID | int | NULL | FK | Modelo del producto. |
| SellStartDate | datetime | NOT NULL | — | Fecha de inicio de venta. |
| SellEndDate | datetime | NULL | — | Fecha de finalización de venta. |
| DiscontinuedDate | datetime | NULL | — | Fecha de descontinuación. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ProductCategory

Agrupa las subcategorías de productos.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ProductCategoryID | int | NOT NULL | PK | Identificador de la categoría. |
| Name | nvarchar(50) | NOT NULL | — | Nombre de la categoría. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ProductCostHistory

Historial del costo estándar de los productos.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ProductID | int | NOT NULL | PK, FK | Producto asociado. |
| StartDate | datetime | NOT NULL | PK | Inicio de vigencia del costo. |
| EndDate | datetime | NULL | — | Fin de vigencia del costo. |
| StandardCost | money | NOT NULL, mayor o igual que 0 | — | Costo estándar vigente. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ProductDescription

Descripciones textuales de productos.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ProductDescriptionID | int | NOT NULL | PK | Identificador de la descripción. |
| Description | nvarchar(400) | NOT NULL | — | Texto descriptivo del producto. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ProductInventory

Inventario físico de un producto en una ubicación determinada.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ProductID | int | NOT NULL | PK, FK | Producto asociado. |
| LocationID | smallint | NOT NULL | PK, FK | Ubicación de inventario. |
| Shelf | nvarchar(10) | NOT NULL | PK | Estante de almacenamiento. |
| Bin | tinyint | NOT NULL | PK | Contenedor dentro del estante. |
| Quantity | smallint | NOT NULL, mayor o igual que 0 | — | Cantidad disponible. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ProductListPriceHistory

Historial de precios de lista de los productos.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ProductID | int | NOT NULL | PK, FK | Producto asociado. |
| StartDate | datetime | NOT NULL | PK | Inicio de vigencia del precio. |
| EndDate | datetime | NULL | — | Fin de vigencia del precio. |
| ListPrice | money | NOT NULL, mayor o igual que 0 | — | Precio de lista vigente. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ProductModel

Modelos conceptuales asociados a uno o varios productos.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ProductModelID | int | NOT NULL | PK | Identificador del modelo. |
| Name | nvarchar(50) | NOT NULL | — | Nombre del modelo. |
| CatalogDescription | xml | NULL | — | Descripción para catálogos. |
| Instructions | xml | NULL | — | Instrucciones de uso o ensamblaje. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ProductModelIllustration

Relación entre modelos de producto e ilustraciones.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ProductModelID | int | NOT NULL | PK, FK | Modelo de producto. |
| IllustrationID | int | NOT NULL | PK, FK | Ilustración asociada. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ProductModelProductDescriptionCulture

Asocia modelos, descripciones e idiomas para contenido localizado.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ProductModelID | int | NOT NULL | PK, FK | Modelo de producto. |
| ProductDescriptionID | int | NOT NULL | PK, FK | Descripción del producto. |
| CultureID | nchar(6) | NOT NULL | PK, FK | Cultura o idioma asociado. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ProductPhoto

Fotografías disponibles para los catálogos de productos.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ProductPhotoID | int | NOT NULL | PK | Identificador de la fotografía. |
| ThumbNailPhoto | varbinary(max) | NULL | — | Imagen en miniatura. |
| ThumbnailPhotoFileName | nvarchar(50) | NULL | — | Nombre del archivo de miniatura. |
| LargePhoto | varbinary(max) | NULL | — | Imagen de tamaño grande. |
| LargePhotoFileName | nvarchar(50) | NULL | — | Nombre del archivo de imagen grande. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ProductProductPhoto

Asocia productos con fotografías e identifica la imagen principal.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ProductID | int | NOT NULL | PK, FK | Producto asociado. |
| ProductPhotoID | int | NOT NULL | PK, FK | Fotografía asociada. |
| Primary | bit | NOT NULL, DEFAULT 0 | — | Indica si es la fotografía principal. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ProductSubcategory

Subcategorías dentro de una categoría de productos.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ProductSubcategoryID | int | NOT NULL | PK | Identificador de la subcategoría. |
| ProductCategoryID | int | NOT NULL | FK | Categoría principal. |
| Name | nvarchar(50) | NOT NULL | — | Nombre de la subcategoría. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ProductVendor

Relación entre productos y proveedores.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ProductID | int | NOT NULL | PK, FK | Producto asociado. |
| BusinessEntityID | int | NOT NULL | PK, FK | Proveedor asociado. |
| AverageLeadTime | int | NOT NULL, mayor o igual que 0 | — | Tiempo promedio de entrega en días. |
| StandardPrice | money | NOT NULL, mayor o igual que 0 | — | Precio estándar del proveedor. |
| LastReceiptCost | money | NULL | — | Costo de la última recepción. |
| LastReceiptDate | datetime | NULL | — | Fecha de la última recepción. |
| MinOrderQty | int | NOT NULL, mayor o igual que 0 | — | Cantidad mínima de pedido. |
| MaxOrderQty | int | NOT NULL | — | Cantidad máxima de pedido. |
| OnOrderQty | int | NULL, mayor o igual que 0 | — | Cantidad actualmente solicitada. |
| UnitMeasureCode | nchar(3) | NOT NULL | FK | Unidad de medida. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### PurchaseOrderDetail

Líneas individuales de una orden de compra.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| PurchaseOrderID | int | NOT NULL | PK, FK | Orden de compra asociada. |
| PurchaseOrderDetailID | int | NOT NULL | PK | Identificador de la línea. |
| DueDate | datetime | NOT NULL | — | Fecha esperada de entrega. |
| OrderQty | smallint | NOT NULL, mayor que 0 | — | Cantidad solicitada. |
| ProductID | int | NOT NULL | FK | Producto solicitado. |
| UnitPrice | money | NOT NULL, mayor o igual que 0 | — | Precio unitario. |
| LineTotal | decimal | COMPUTED | — | Total calculado de la línea. |
| ReceivedQty | decimal(8,2) | NOT NULL, mayor o igual que 0 | — | Cantidad recibida. |
| RejectedQty | decimal(8,2) | NOT NULL, mayor o igual que 0 | — | Cantidad rechazada. |
| StockedQty | decimal(9,2) | COMPUTED | — | Cantidad almacenada. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### PurchaseOrderHeader

Encabezado de las órdenes de compra realizadas a proveedores.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| PurchaseOrderID | int | NOT NULL | PK | Identificador de la orden. |
| RevisionNumber | tinyint | NOT NULL, DEFAULT 0 | — | Número de revisión. |
| Status | tinyint | NOT NULL, entre 1 y 4 | — | Estado de la orden. |
| EmployeeID | int | NOT NULL | FK | Empleado que creó la orden. |
| VendorID | int | NOT NULL | FK | Proveedor asociado. |
| ShipMethodID | int | NOT NULL | FK | Método de envío. |
| OrderDate | datetime | NOT NULL | — | Fecha de la orden. |
| ShipDate | datetime | NULL | — | Fecha de envío. |
| SubTotal | money | NOT NULL, mayor o igual que 0 | — | Subtotal. |
| TaxAmt | money | NOT NULL, mayor o igual que 0 | — | Impuestos. |
| Freight | money | NOT NULL, mayor o igual que 0 | — | Costo de transporte. |
| TotalDue | money | COMPUTED | — | Total a pagar. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### SalesOrderDetail

Líneas individuales de una orden de venta.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| SalesOrderID | int | NOT NULL | PK, FK | Orden de venta asociada. |
| SalesOrderDetailID | int | NOT NULL | PK | Identificador de la línea. |
| CarrierTrackingNumber | nvarchar(25) | NULL | — | Número de seguimiento del envío. |
| OrderQty | smallint | NOT NULL, mayor que 0 | — | Cantidad vendida. |
| ProductID | int | NOT NULL | FK | Producto vendido. |
| SpecialOfferID | int | NOT NULL | FK | Oferta aplicada. |
| UnitPrice | money | NOT NULL, mayor o igual que 0 | — | Precio unitario. |
| UnitPriceDiscount | money | NOT NULL, mayor o igual que 0 | — | Descuento unitario. |
| LineTotal | decimal | COMPUTED | — | Total calculado de la línea. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### SalesOrderHeader

Encabezado de las órdenes de venta realizadas a clientes.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| SalesOrderID | int | NOT NULL | PK | Identificador de la orden. |
| RevisionNumber | tinyint | NOT NULL, DEFAULT 0 | — | Número de revisión. |
| OrderDate | datetime | NOT NULL | — | Fecha de la orden. |
| DueDate | datetime | NOT NULL | — | Fecha esperada de entrega. |
| ShipDate | datetime | NULL | — | Fecha de envío. |
| Status | tinyint | NOT NULL, entre 1 y 8 | — | Estado de la orden. |
| OnlineOrderFlag | bit | NOT NULL, DEFAULT 1 | — | Indica si la orden se realizó en línea. |
| SalesOrderNumber | nvarchar(25) | NOT NULL, UNIQUE | — | Número de orden de venta. |
| PurchaseOrderNumber | nvarchar(25) | NULL | — | Número de orden de compra del cliente. |
| AccountNumber | nvarchar(15) | NULL | — | Número de cuenta del cliente. |
| CustomerID | int | NOT NULL | FK | Cliente asociado. |
| SalesPersonID | int | NULL | FK | Vendedor asignado. |
| TerritoryID | int | NULL | FK | Territorio de ventas. |
| BillToAddressID | int | NOT NULL | FK | Dirección de facturación. |
| ShipToAddressID | int | NOT NULL | FK | Dirección de envío. |
| ShipMethodID | int | NOT NULL | FK | Método de envío. |
| CreditCardID | int | NULL | FK | Tarjeta utilizada. |
| CreditCardApprovalCode | varchar(15) | NULL | — | Código de aprobación. |
| CurrencyRateID | int | NULL | FK | Tasa de cambio aplicada. |
| SubTotal | money | NOT NULL, mayor o igual que 0 | — | Subtotal. |
| TaxAmt | money | NOT NULL, mayor o igual que 0 | — | Impuestos. |
| Freight | money | NOT NULL, mayor o igual que 0 | — | Costo de envío. |
| TotalDue | money | COMPUTED | — | Total a pagar. |
| Comment | nvarchar(128) | NULL | — | Comentarios adicionales. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### SalesOrderHeaderSalesReason

Asocia órdenes de venta con los motivos de compra.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| SalesOrderID | int | NOT NULL | PK, FK | Orden de venta asociada. |
| SalesReasonID | int | NOT NULL | PK, FK | Motivo de venta asociado. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### SalesPerson

Vendedores empleados por la empresa.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| BusinessEntityID | int | NOT NULL | PK, FK | Identificador del vendedor. |
| TerritoryID | int | NULL | FK | Territorio asignado. |
| SalesQuota | money | NULL | — | Cuota de ventas. |
| Bonus | money | NOT NULL, mayor o igual que 0 | — | Bonificación. |
| CommissionPct | smallmoney | NOT NULL, entre 0 y 1 | — | Porcentaje de comisión. |
| SalesYTD | money | NOT NULL, mayor o igual que 0 | — | Ventas acumuladas del año. |
| SalesLastYear | money | NOT NULL, mayor o igual que 0 | — | Ventas del año anterior. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### SalesPersonQuotaHistory

Historial de cuotas asignadas a vendedores.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| BusinessEntityID | int | NOT NULL | PK, FK | Vendedor asociado. |
| QuotaDate | datetime | NOT NULL | PK | Fecha de asignación. |
| SalesQuota | money | NOT NULL, mayor o igual que 0 | — | Cuota asignada. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### SalesReason

Motivos comerciales asociados a las ventas.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| SalesReasonID | int | NOT NULL | PK | Identificador del motivo. |
| Name | nvarchar(50) | NOT NULL | — | Nombre del motivo. |
| ReasonType | nvarchar(50) | NOT NULL | — | Tipo de motivo. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### SalesTaxRate

Tasas de impuesto asociadas a una provincia o estado.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| SalesTaxRateID | int | NOT NULL | PK | Identificador de la tasa. |
| StateProvinceID | int | NOT NULL | FK | Provincia o estado. |
| TaxType | tinyint | NOT NULL, entre 1 y 3 | — | Tipo de impuesto. |
| TaxRate | smallmoney | NOT NULL, mayor o igual que 0 | — | Porcentaje de impuesto. |
| Name | nvarchar(50) | NOT NULL | — | Nombre de la tasa. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### SalesTerritory

Territorios geográficos utilizados en las ventas.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| TerritoryID | int | NOT NULL | PK | Identificador del territorio. |
| Name | nvarchar(50) | NOT NULL | — | Nombre del territorio. |
| CountryRegionCode | nvarchar(3) | NOT NULL | FK | País o región asociada. |
| Group | nvarchar(50) | NOT NULL | — | Grupo comercial del territorio. |
| SalesYTD | money | NOT NULL, mayor o igual que 0 | — | Ventas acumuladas del año. |
| SalesLastYear | money | NOT NULL, mayor o igual que 0 | — | Ventas del año anterior. |
| CostYTD | money | NOT NULL, mayor o igual que 0 | — | Costos acumulados del año. |
| CostLastYear | money | NOT NULL, mayor o igual que 0 | — | Costos del año anterior. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### SalesTerritoryHistory

Historial de asignaciones de vendedores a territorios.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| BusinessEntityID | int | NOT NULL | PK, FK | Vendedor asociado. |
| TerritoryID | int | NOT NULL | PK, FK | Territorio asignado. |
| StartDate | datetime | NOT NULL | PK | Inicio de la asignación. |
| EndDate | datetime | NULL | — | Fin de la asignación. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ScrapReason

Razones por las que se desechan productos durante la producción.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ScrapReasonID | smallint | NOT NULL | PK | Identificador del motivo. |
| Name | nvarchar(50) | NOT NULL | — | Nombre del motivo de descarte. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ShipMethod

Métodos de envío utilizados en compras y ventas.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ShipMethodID | int | NOT NULL | PK | Identificador del método. |
| Name | nvarchar(50) | NOT NULL | — | Nombre del método de envío. |
| ShipBase | money | NOT NULL, mayor o igual que 0 | — | Cargo base de envío. |
| ShipRate | money | NOT NULL, mayor o igual que 0 | — | Tarifa adicional por unidad. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### ShoppingCartItem

Productos agregados a un carrito de compra en línea.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| ShoppingCartItemID | int | NOT NULL | PK | Identificador del ítem. |
| ShoppingCartID | nvarchar(50) | NOT NULL | — | Identificador del carrito. |
| Quantity | int | NOT NULL, mayor que 0 | — | Cantidad seleccionada. |
| ProductID | int | NOT NULL | FK | Producto agregado. |
| DateCreated | datetime | NOT NULL | — | Fecha de creación del ítem. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### SpecialOffer

Promociones aplicables a productos.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| SpecialOfferID | int | NOT NULL | PK | Identificador de la oferta. |
| Description | nvarchar(255) | NOT NULL | — | Descripción de la promoción. |
| DiscountPct | smallmoney | NOT NULL, entre 0 y 1 | — | Porcentaje de descuento. |
| Type | nvarchar(50) | NOT NULL | — | Tipo de oferta. |
| Category | nvarchar(50) | NOT NULL | — | Categoría de la oferta. |
| StartDate | datetime | NOT NULL | — | Inicio de vigencia. |
| EndDate | datetime | NOT NULL | — | Fin de vigencia. |
| MinQty | int | NOT NULL, mayor o igual que 0 | — | Cantidad mínima requerida. |
| MaxQty | int | NULL | — | Cantidad máxima permitida. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### SpecialOfferProduct

Productos incluidos en una oferta especial.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| SpecialOfferID | int | NOT NULL | PK, FK | Oferta asociada. |
| ProductID | int | NOT NULL | PK, FK | Producto asociado. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### StateProvince

Estados o provincias utilizados en direcciones y territorios.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| StateProvinceID | int | NOT NULL | PK | Identificador de la provincia o estado. |
| StateProvinceCode | nchar(3) | NOT NULL | — | Código de provincia o estado. |
| CountryRegionCode | nvarchar(3) | NOT NULL | FK | País asociado. |
| IsOnlyStateProvinceFlag | bit | NOT NULL, DEFAULT 1 | — | Indica si el nombre corresponde únicamente a una provincia o estado. |
| Name | nvarchar(50) | NOT NULL | — | Nombre de la provincia o estado. |
| TerritoryID | int | NOT NULL | FK | Territorio de ventas asociado. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### Store

Tiendas asociadas a clientes corporativos.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| BusinessEntityID | int | NOT NULL | PK, FK | Identificador de la tienda. |
| Name | nvarchar(50) | NOT NULL | — | Nombre de la tienda. |
| SalesPersonID | int | NULL | FK | Vendedor asignado. |
| Demographics | xml | NULL | — | Datos demográficos de la tienda. |
| rowguid | uniqueidentifier | NOT NULL, UNIQUE, DEFAULT NEWID() | — | Identificador global único. |
| ModifiedDate | datetime | NOT NULL | — | Fecha de última modificación. |

### TransactionHistory

Historial de movimientos de inventario de los productos.

| Campo | Tipo de dato | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| TransactionID | int | NOT NULL | PK | Identificador de la transacción. |
| ProductID | int | NOT NULL | FK | Producto involucrado. |
| ReferenceOrderID | int | NOT NULL | — | Orden de compra o venta relacionada. |
| ReferenceOrderLineID | int | NOT NULL | — | Línea de la orden relacionada. |