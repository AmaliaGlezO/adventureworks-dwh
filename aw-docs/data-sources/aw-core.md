# AdventureWorks Core

## Resumen

AdventureWorks Core representa la base de datos referente a toda la dinámica de la empresa AdventureWorks. En ella se distinguen dominios que abarcan ventas, compras, productos, entidades comerciales, envíos, ubicaciones y recursos humanos. Todos estos dominios se analizarán detalladamente en esta documentación.

## Modelo conceptual

Una representación conceptual de la fuente de datos mediante el Modelo Entidad Relacionalidad Extendido (MERX), que muestra las entidades, sus interrelaciones y sus atributos.

## Modelo lógico

Una representación lógica del modelo de datos de AdventureWorks.

```mermaid
%%{init: {'flowchart': {'curve': 'linear'}}}%%
erDiagram
    PRODUCTCATEGORY ||--o{ PRODUCTSUBCATEGORY : "1 a N"
    PRODUCTSUBCATEGORY |o--o{ PRODUCT : "1 a N"
    PRODUCT ||--o{ PRODUCTINVENTORY : "1 a N"
    SPECIALOFFER ||--o{ SPECIALOFFERPRODUCT : "1 a N"
    PRODUCT ||--o{ SPECIALOFFERPRODUCT : "1 a N"
    SALESTERRITORY |o--o{ SALESORDERHEADER : "1 a N"
    SALESORDERHEADER ||--|{ SALESORDERDETAIL : "1 a N"
    SPECIALOFFERPRODUCT |o--o{ SALESORDERDETAIL : "oferta y producto"

    PRODUCTCATEGORY {
        int productcategoryid PK
        varchar name
        timestamp modifieddate
    }

    PRODUCTSUBCATEGORY {
        int productsubcategoryid PK
        int productcategoryid FK
        varchar name
        timestamp modifieddate
    }

    PRODUCT {
        int productid PK
        varchar name
        varchar productnumber
        numeric standardcost
        numeric listprice
        int productsubcategoryid FK
        timestamp sellstartdate
        timestamp modifieddate
    }

    PRODUCTINVENTORY {
        int productid PK, FK
        smallint locationid PK, FK
        varchar shelf PK
        smallint bin PK
        smallint quantity
        timestamp modifieddate
    }

    SPECIALOFFER {
        int specialofferid PK
        varchar description
        numeric discountpct
        timestamp startdate
        timestamp enddate
        timestamp modifieddate
    }

    SPECIALOFFERPRODUCT {
        int specialofferid PK, FK
        int productid PK, FK
        timestamp modifieddate
    }

    SALESTERRITORY {
        int territoryid PK
        varchar name
        varchar countryregioncode FK
        varchar group
        timestamp modifieddate
    }

    SALESORDERHEADER {
        int salesorderid PK
        timestamp orderdate
        smallint status
        boolean onlineorderflag
        int customerid FK
        int territoryid FK
        int shipmethodid FK
        numeric totaldue
        timestamp modifieddate
    }

    SALESORDERDETAIL {
        int salesorderid PK, FK
        int salesorderdetailid PK
        smallint orderqty
        int productid FK
        int specialofferid FK
        numeric unitprice
        numeric unitpricediscount
        numeric linetotal
        timestamp modifieddate
    }
```



## Catálogo de datos

La fuente de datos **Adventureworks** en **PostgreSQL** fue cargada desde el repositorio `adventure-works-postgres` / script `install.sql` de Lorin Thwaits, basado en AdventureWorks 2014 OLTP. Contiene **68 tablas** repartidas en cinco esquemas:

* `humanresources` (6 tablas)
* `person` (13 tablas)
* `production` (25 tablas)
* `purchasing` (5 tablas)
* `sales` (19 tablas)



### Alcance exacto del análisis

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


### production.productcategory

Agrupa los productos en categorías comerciales.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productcategoryid | integer | NOT NULL, secuencia | PK | Identificador único de la categoría. |
| name | character varying | NOT NULL | — | Nombre de la categoría. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

### production.productsubcategory

Clasifica productos dentro de una categoría principal.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productsubcategoryid | integer | NOT NULL, secuencia | PK | Identificador único de la subcategoría. |
| productcategoryid | integer | NOT NULL | FK | Categoría principal. |
| name | character varying | NOT NULL | — | Nombre de la subcategoría. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

### production.product

Maestra de productos comercializados o utilizados en fabricación.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productid | integer | NOT NULL, secuencia | PK | Identificador único del producto. |
| name | character varying(50) | NOT NULL | — | Nombre del producto. |
| productnumber | character varying(25) | NOT NULL, UNIQUE | — | Número o código del producto. |
| makeflag | boolean | NOT NULL, DEFAULT true | — | Indica si se fabrica internamente. |
| finishedgoodsflag | boolean | NOT NULL, DEFAULT true | — | Indica si es producto terminado. |
| color | character varying(15) | NULL | — | Color del producto. |
| safetystocklevel | smallint | NOT NULL | — | Inventario mínimo de seguridad. |
| reorderpoint | smallint | NOT NULL | — | Nivel que activa el reabastecimiento. |
| standardcost | numeric | NOT NULL | — | Costo estándar. |
| listprice | numeric | NOT NULL | — | Precio de lista. |
| size | character varying(5) | NULL | — | Tamaño del producto. |
| sizeunitmeasurecode | character varying(3) | NULL | FK | Unidad de medida del tamaño. |
| weightunitmeasurecode | character varying(3) | NULL | FK | Unidad de medida del peso. |
| weight | numeric(8,2) | NULL | — | Peso del producto. |
| productsubcategoryid | integer | NULL | FK | Subcategoría del producto. |
| productmodelid | integer | NULL | FK | Modelo asociado. |
| sellstartdate | timestamp | NOT NULL | — | Inicio de venta. |
| sellenddate | timestamp | NULL | — | Fin de venta. |
| discontinueddate | timestamp | NULL | — | Fecha de descontinuación. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

### production.productinventory

Inventario físico por producto y ubicación.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productid | integer | NOT NULL | PK, FK | Producto almacenado. |
| locationid | smallint | NOT NULL | PK, FK | Ubicación física. |
| shelf | character varying(10) | NOT NULL | PK | Estante. |
| bin | smallint | NOT NULL | PK | Contenedor. |
| quantity | smallint | NOT NULL, DEFAULT 0 | — | Cantidad disponible. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

### sales.salesterritory

Territorios utilizados para las operaciones de venta.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| territoryid | integer | NOT NULL, secuencia | PK | Identificador del territorio. |
| name | character varying(50) | NOT NULL | — | Nombre del territorio. |
| countryregioncode | character varying(3) | NOT NULL | FK | País o región asociada. |
| group | character varying(50) | NOT NULL | — | Agrupación comercial. |
| salesytd | numeric | NOT NULL | — | Ventas acumuladas del año. |
| saleslastyear | numeric | NOT NULL | — | Ventas del año anterior. |
| costytd | numeric | NOT NULL | — | Costos acumulados del año. |
| costlastyear | numeric | NOT NULL | — | Costos del año anterior. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

### sales.specialoffer

Promociones y descuentos aplicables a productos.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| specialofferid | integer | NOT NULL, secuencia | PK | Identificador de la oferta. |
| description | character varying(255) | NOT NULL | — | Descripción de la promoción. |
| discountpct | numeric | NOT NULL | — | Porcentaje de descuento. |
| type | character varying(50) | NOT NULL | — | Tipo de oferta. |
| category | character varying(50) | NOT NULL | — | Categoría de la oferta. |
| startdate | timestamp | NOT NULL | — | Inicio de vigencia. |
| enddate | timestamp | NOT NULL | — | Fin de vigencia. |
| minqty | integer | NOT NULL | — | Cantidad mínima requerida. |
| maxqty | integer | NULL | — | Cantidad máxima permitida. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

### sales.specialofferproduct

Relación entre ofertas especiales y productos elegibles.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| specialofferid | integer | NOT NULL | PK, FK | Oferta asociada. |
| productid | integer | NOT NULL | PK, FK | Producto incluido. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

### sales.salesorderheader

Encabezado de las órdenes de venta.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| salesorderid | integer | NOT NULL, secuencia | PK | Identificador de la orden. |
| revisionnumber | smallint | NOT NULL, DEFAULT 0 | — | Revisión del pedido. |
| orderdate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de la orden. |
| duedate | timestamp | NOT NULL | — | Fecha esperada de entrega. |
| shipdate | timestamp | NULL | — | Fecha de envío. |
| status | smallint | NOT NULL, DEFAULT 1 | — | Estado del pedido. |
| onlineorderflag | boolean | NOT NULL, DEFAULT true | — | Indica venta en línea. |
| salesordernumber | character varying(25) | NOT NULL | — | Número visible de la orden. |
| purchaseordernumber | character varying(25) | NULL | — | Orden de compra del cliente. |
| accountnumber | character varying(15) | NULL | — | Cuenta del cliente. |
| customerid | integer | NOT NULL | FK | Cliente asociado. |
| salespersonid | integer | NULL | FK | Vendedor asociado. |
| territoryid | integer | NULL | FK | Territorio de ventas. |
| billtoaddressid | integer | NOT NULL | FK | Dirección de facturación. |
| shiptoaddressid | integer | NOT NULL | FK | Dirección de envío. |
| shipmethodid | integer | NOT NULL | FK | Método de envío. |
| creditcardid | integer | NULL | FK | Tarjeta utilizada. |
| creditcardapprovalcode | character varying(15) | NULL | — | Código de aprobación. |
| currencyrateid | integer | NULL | FK | Tasa de cambio aplicada. |
| subtotal | numeric | NOT NULL | — | Subtotal. |
| taxamt | numeric | NOT NULL | — | Impuestos. |
| freight | numeric | NOT NULL | — | Costo de envío. |
| totaldue | numeric | NOT NULL, COMPUTED | — | Total a pagar. |
| comment | character varying(128) | NULL | — | Comentarios. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

### sales.salesorderdetail

Líneas individuales de las órdenes de venta.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| salesorderid | integer | NOT NULL | PK, FK | Orden asociada. |
| salesorderdetailid | integer | NOT NULL, secuencia | PK | Línea de la orden. |
| carriertrackingnumber | character varying(25) | NULL | — | Número de rastreo. |
| orderqty | smallint | NOT NULL | — | Cantidad vendida. |
| productid | integer | NOT NULL | FK | Producto vendido. |
| specialofferid | integer | NOT NULL | FK | Oferta aplicada. |
| unitprice | numeric | NOT NULL | — | Precio unitario. |
| unitpricediscount | numeric | NOT NULL, DEFAULT 0 | — | Descuento unitario. |
| linetotal | numeric | NOT NULL, COMPUTED | — | Total calculado de la línea. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

## Catálogo de datos del resto de tablas

Las tablas siguientes completan el catálogo de AdventureWorks Core. Los tipos, predeterminados y claves corresponden al esquema PostgreSQL analizado.

### Esquema `humanresources`

#### Department

Agrupa puestos de trabajo por áreas funcionales.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| departmentid | integer | NOT NULL, secuencia | PK | Identificador del departamento. |
| name | Name | NOT NULL | — | Nombre del departamento. |
| groupname | Name | NOT NULL | — | Grupo administrativo al que pertenece. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### Employee

Información laboral y personal de los empleados.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Identificador enlazado a persona y entidad comercial. |
| nationalidnumber | varchar(15) | NOT NULL | — | Número nacional de identificación. |
| loginid | varchar(256) | NOT NULL | — | Identificador de inicio de sesión. |
| jobtitle | varchar(50) | NOT NULL | — | Cargo del empleado. |
| birthdate | date | NOT NULL | — | Fecha de nacimiento. |
| maritalstatus | char(1) | NOT NULL | — | Estado civil. |
| gender | char(1) | NOT NULL | — | Género. |
| hiredate | date | NOT NULL | — | Fecha de contratación. |
| salariedflag | Flag | NOT NULL, DEFAULT true | — | Indica si el empleado es asalariado. |
| vacationhours | smallint | NOT NULL, DEFAULT 0 | — | Horas acumuladas de vacaciones. |
| sickleavehours | smallint | NOT NULL, DEFAULT 0 | — | Horas acumuladas por enfermedad. |
| currentflag | Flag | NOT NULL, DEFAULT true | — | Indica si el empleado está activo. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |
| organizationnode | varchar | NULL, DEFAULT '/' | — | Ruta jerárquica dentro de la organización. |

#### EmployeeDepartmentHistory

Historial de asignaciones de empleados a departamentos y turnos.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Empleado asignado. |
| departmentid | smallint | NOT NULL | PK, FK | Departamento asignado. |
| shiftid | smallint | NOT NULL | PK, FK | Turno asociado. |
| startdate | date | NOT NULL | PK | Inicio de la asignación. |
| enddate | date | NULL | — | Fin de la asignación. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### EmployeePayHistory

Historial de tasas salariales de los empleados.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Empleado asociado. |
| ratechangedate | timestamp | NOT NULL | PK | Fecha del cambio de salario. |
| rate | numeric | NOT NULL | — | Nueva tasa de salario. |
| payfrequency | smallint | NOT NULL | — | Frecuencia de pago. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### JobCandidate

Candidatos registrados para posibles puestos de trabajo.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| jobcandidateid | integer | NOT NULL, secuencia | PK | Identificador del candidato. |
| businessentityid | integer | NULL | FK | Empleado asociado, cuando aplica. |
| resume | xml | NULL | — | Currículum almacenado en XML. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### Shift

Turnos laborales disponibles en la organización.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| shiftid | integer | NOT NULL, secuencia | PK | Identificador del turno. |
| name | Name | NOT NULL | — | Nombre del turno. |
| starttime | time | NOT NULL | — | Hora de inicio. |
| endtime | time | NOT NULL | — | Hora de finalización. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

### Esquema `person`

#### Address

Direcciones utilizadas por personas y entidades comerciales.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| addressid | integer | NOT NULL, secuencia | PK | Identificador único de la dirección. |
| addressline1 | varchar(60) | NOT NULL | — | Línea principal de la dirección. |
| addressline2 | varchar(60) | NULL | — | Línea secundaria opcional. |
| city | varchar(30) | NOT NULL | — | Ciudad. |
| stateprovinceid | integer | NOT NULL | FK | Provincia o estado asociado. |
| postalcode | varchar(15) | NOT NULL | — | Código postal. |
| spatiallocation | varchar(44) | NULL | — | Ubicación geográfica cargada. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### AddressType

Tipos de dirección asociados a una entidad comercial.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| addresstypeid | integer | NOT NULL, secuencia | PK | Identificador del tipo de dirección. |
| name | Name | NOT NULL | — | Nombre del tipo de dirección. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### BusinessEntity

Entidad comercial genérica que identifica personas, tiendas y proveedores.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL, secuencia | PK | Identificador común de la entidad comercial. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### BusinessEntityAddress

Relaciona entidades comerciales con direcciones y tipos de dirección.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Entidad asociada. |
| addressid | integer | NOT NULL | PK, FK | Dirección asociada. |
| addresstypeid | integer | NOT NULL | PK, FK | Tipo de dirección. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### BusinessEntityContact

Relaciona entidades comerciales con personas de contacto.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Entidad asociada. |
| personid | integer | NOT NULL | PK, FK | Persona de contacto. |
| contacttypeid | integer | NOT NULL | PK, FK | Tipo de contacto. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### ContactType

Clasifica los tipos de relación de una persona con una entidad.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| contacttypeid | integer | NOT NULL, secuencia | PK | Identificador del tipo de contacto. |
| name | Name | NOT NULL | — | Nombre del tipo de contacto. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### CountryRegion

Catálogo de países y regiones geográficas.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| countryregioncode | varchar(3) | NOT NULL | PK | Código de país o región. |
| name | Name | NOT NULL | — | Nombre del país o región. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### EmailAddress

Direcciones de correo asociadas a personas.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Persona asociada. |
| emailaddressid | integer | NOT NULL, secuencia | PK | Identificador del correo. |
| emailaddress | varchar(50) | NULL | — | Dirección electrónica. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### Password

Datos criptográficos de autenticación asociados a una persona.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Persona asociada. |
| passwordhash | varchar(128) | NOT NULL | — | Hash de la contraseña. |
| passwordsalt | varchar(10) | NOT NULL | — | Sal utilizada en el hash. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### Person

Datos individuales de empleados, clientes, proveedores y contactos.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Identificador de la persona. |
| persontype | char(2) | NOT NULL | — | Tipo de persona. |
| namestyle | NameStyle | NOT NULL, DEFAULT false | — | Estilo de presentación del nombre. |
| title | varchar(8) | NULL | — | Título honorífico. |
| firstname | Name | NOT NULL | — | Primer nombre. |
| middlename | Name | NULL | — | Segundo nombre. |
| lastname | Name | NOT NULL | — | Apellido. |
| suffix | varchar(10) | NULL | — | Sufijo del nombre. |
| emailpromotion | integer | NOT NULL, DEFAULT 0 | — | Nivel de autorización para promociones. |
| additionalcontactinfo | xml | NULL | — | Información adicional de contacto. |
| demographics | xml | NULL | — | Datos demográficos. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### PersonPhone

Números telefónicos asociados a personas.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Persona asociada. |
| phonenumber | Phone | NOT NULL | PK | Número telefónico. |
| phonenumbertypeid | integer | NOT NULL | PK, FK | Tipo de teléfono. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### PhoneNumberType

Catálogo de tipos de números telefónicos.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| phonenumbertypeid | integer | NOT NULL, secuencia | PK | Identificador del tipo. |
| name | Name | NOT NULL | — | Nombre del tipo de teléfono. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### StateProvince

Estados o provincias asociados a países y territorios de ventas.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| stateprovinceid | integer | NOT NULL, secuencia | PK | Identificador de la provincia o estado. |
| stateprovincecode | char(3) | NOT NULL | — | Código de provincia o estado. |
| countryregioncode | varchar(3) | NOT NULL | FK | País asociado. |
| isonlystateprovinceflag | Flag | NOT NULL, DEFAULT true | — | Indica si es el único nombre provincial disponible. |
| name | Name | NOT NULL | — | Nombre de la provincia o estado. |
| territoryid | integer | NOT NULL | FK | Territorio de ventas asociado. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

### Esquema `purchasing`

#### ProductVendor

Relaciona productos con proveedores y condiciones de suministro.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productid | integer | NOT NULL | PK, FK | Producto suministrado. |
| businessentityid | integer | NOT NULL | PK, FK | Proveedor asociado. |
| averageleadtime | integer | NOT NULL | — | Días promedio de entrega. |
| standardprice | numeric | NOT NULL | — | Precio estándar acordado. |
| lastreceiptcost | numeric | NULL | — | Costo de la última recepción. |
| lastreceiptdate | timestamp | NULL | — | Fecha de la última recepción. |
| minorderqty | integer | NOT NULL | — | Cantidad mínima de compra. |
| maxorderqty | integer | NOT NULL | — | Cantidad máxima de compra. |
| onorderqty | integer | NULL | — | Cantidad pendiente de recepción. |
| unitmeasurecode | char(3) | NOT NULL | FK | Unidad de medida. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### PurchaseOrderDetail

Líneas de productos dentro de órdenes de compra.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| purchaseorderid | integer | NOT NULL | PK, FK | Orden de compra asociada. |
| purchaseorderdetailid | integer | NOT NULL, secuencia | PK | Identificador de la línea. |
| duedate | timestamp | NOT NULL | — | Fecha esperada de entrega. |
| orderqty | smallint | NOT NULL | — | Cantidad solicitada. |
| productid | integer | NOT NULL | FK | Producto comprado. |
| unitprice | numeric | NOT NULL | — | Precio unitario. |
| linetotal | numeric | NOT NULL, COMPUTED | — | Total calculado de la línea. |
| receivedqty | numeric(8,2) | NOT NULL | — | Cantidad recibida. |
| rejectedqty | numeric(8,2) | NOT NULL | — | Cantidad rechazada. |
| stockedqty | numeric(9,2) | NOT NULL, COMPUTED | — | Cantidad incorporada al inventario. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### PurchaseOrderHeader

Encabezado de las órdenes emitidas a proveedores.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| purchaseorderid | integer | NOT NULL, secuencia | PK | Identificador de la orden de compra. |
| revisionnumber | smallint | NOT NULL, DEFAULT 0 | — | Revisión del documento. |
| status | smallint | NOT NULL, DEFAULT 1 | — | Estado de la orden. |
| employeeid | integer | NOT NULL | FK | Empleado responsable. |
| vendorid | integer | NOT NULL | FK | Proveedor asociado. |
| shipmethodid | integer | NOT NULL | FK | Método de envío. |
| orderdate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de la orden. |
| shipdate | timestamp | NULL | — | Fecha de envío. |
| subtotal | numeric | NOT NULL | — | Subtotal. |
| taxamt | numeric | NOT NULL | — | Impuestos. |
| freight | numeric | NOT NULL | — | Flete. |
| totaldue | numeric | NOT NULL, COMPUTED | — | Total a pagar. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### ShipMethod

Métodos de transporte disponibles para compras y ventas.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| shipmethodid | integer | NOT NULL, secuencia | PK | Identificador del método. |
| name | Name | NOT NULL | — | Nombre del método de envío. |
| shipbase | numeric | NOT NULL | — | Cargo base. |
| shiprate | numeric | NOT NULL | — | Tarifa por unidad. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### Vendor

Proveedores que suministran productos y servicios.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Identificador del proveedor. |
| accountnumber | Name | NOT NULL | — | Número de cuenta del proveedor. |
| name | Name | NOT NULL | — | Nombre del proveedor. |
| creditrating | smallint | NOT NULL | — | Calificación crediticia. |
| preferredvendorstatus | Flag | NOT NULL, DEFAULT true | — | Indica si es proveedor preferido. |
| activeflag | Flag | NOT NULL, DEFAULT true | — | Indica si el proveedor está activo. |
| purchasingwebserviceurl | varchar(255) | NULL | — | URL del servicio web de compras. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

### Esquema `production`

#### BillOfMaterials

Lista componentes requeridos para fabricar un producto.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| billofmaterialsid | integer | NOT NULL, secuencia | PK | Identificador de la estructura. |
| productassemblyid | integer | NOT NULL | FK | Producto ensamblado. |
| componentid | integer | NOT NULL | FK | Componente utilizado. |
| startdate | timestamp | NOT NULL | — | Inicio de vigencia. |
| enddate | timestamp | NULL | — | Fin de vigencia. |
| unitmeasurecode | char(3) | NOT NULL | FK | Unidad de medida. |
| bomlevel | smallint | NOT NULL | — | Nivel dentro de la jerarquía. |
| perassemblyqty | numeric(8,2) | NOT NULL, DEFAULT 1 | — | Cantidad por ensamblaje. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### Culture

Culturas disponibles para descripciones localizadas.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| cultureid | char(6) | NOT NULL | PK | Identificador de cultura. |
| name | Name | NOT NULL | — | Nombre de la cultura. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### Document

Documentos asociados a procesos o componentes.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| documentnode | varchar | NOT NULL | PK | Nodo jerárquico del documento. |
| documentlevel | smallint | NULL | — | Nivel jerárquico. |
| title | varchar(50) | NOT NULL | — | Título del documento. |
| owner | integer | NOT NULL | — | Propietario del documento. |
| folderflag | Flag | NOT NULL | — | Indica si es una carpeta. |
| filename | varchar(400) | NOT NULL | — | Nombre del archivo. |
| fileextension | char(8) | NOT NULL | — | Extensión del archivo. |
| revision | char(5) | NOT NULL | — | Revisión del documento. |
| changenumber | integer | NOT NULL | — | Número de cambio. |
| status | smallint | NOT NULL | — | Estado del documento. |
| documentsummary | varchar | NULL | — | Resumen textual. |
| document | bytea | NULL | — | Contenido binario. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### Illustration

Ilustraciones gráficas asociadas a modelos de producto.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| illustrationid | integer | NOT NULL, secuencia | PK | Identificador de la ilustración. |
| diagram | xml | NULL | — | Diagrama almacenado en XML. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### Location

Ubicaciones físicas utilizadas en manufactura e inventario.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| locationid | integer | NOT NULL, secuencia | PK | Identificador de ubicación. |
| name | Name | NOT NULL | — | Nombre de la ubicación. |
| costrate | numeric | NOT NULL | — | Costo operativo. |
| availability | numeric(8,2) | NOT NULL | — | Capacidad disponible. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### ProductCostHistory

Historial del costo estándar de cada producto.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productid | integer | NOT NULL | PK, FK | Producto asociado. |
| startdate | timestamp | NOT NULL | PK | Inicio de vigencia. |
| enddate | timestamp | NULL | — | Fin de vigencia. |
| standardcost | numeric | NOT NULL | — | Costo estándar. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### ProductDescription

Descripciones comerciales utilizadas en catálogos.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productdescriptionid | integer | NOT NULL, secuencia | PK | Identificador de la descripción. |
| description | varchar(400) | NOT NULL | — | Texto descriptivo. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### ProductDocument

Relaciona documentos con productos.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productid | integer | NOT NULL | PK, FK | Producto asociado. |
| documentnode | varchar | NOT NULL | PK, FK | Documento asociado. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### ProductListPriceHistory

Historial de precios de lista de los productos.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productid | integer | NOT NULL | PK, FK | Producto asociado. |
| startdate | timestamp | NOT NULL | PK | Inicio de vigencia. |
| enddate | timestamp | NULL | — | Fin de vigencia. |
| listprice | numeric | NOT NULL | — | Precio de lista. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### ProductModel

Modelos conceptuales asociados a productos.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productmodelid | integer | NOT NULL, secuencia | PK | Identificador del modelo. |
| name | Name | NOT NULL | — | Nombre del modelo. |
| catalogdescription | xml | NULL | — | Descripción para catálogo. |
| instructions | xml | NULL | — | Instrucciones del modelo. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### ProductModelIllustration

Relaciona modelos de producto con ilustraciones.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productmodelid | integer | NOT NULL | PK, FK | Modelo asociado. |
| illustrationid | integer | NOT NULL | PK, FK | Ilustración asociada. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### ProductModelProductDescriptionCulture

Relaciona modelos, descripciones e idiomas.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productmodelid | integer | NOT NULL | PK, FK | Modelo asociado. |
| productdescriptionid | integer | NOT NULL | PK, FK | Descripción asociada. |
| cultureid | char(6) | NOT NULL | PK, FK | Cultura o idioma. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### ProductPhoto

Fotografías disponibles para productos.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productphotoid | integer | NOT NULL, secuencia | PK | Identificador de la fotografía. |
| thumbnailphoto | bytea | NULL | — | Imagen en miniatura. |
| thumbnailphotofilename | varchar(50) | NULL | — | Nombre del archivo miniatura. |
| largephoto | bytea | NULL | — | Imagen de gran tamaño. |
| largephotofilename | varchar(50) | NULL | — | Nombre del archivo grande. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### ProductProductPhoto

Relaciona productos con fotografías.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productid | integer | NOT NULL | PK, FK | Producto asociado. |
| productphotoid | integer | NOT NULL | PK, FK | Fotografía asociada. |
| primary | Flag | NOT NULL, DEFAULT false | — | Indica si es la imagen principal. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### ProductReview

Opiniones y calificaciones de clientes sobre productos.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| productreviewid | integer | NOT NULL, secuencia | PK | Identificador de la revisión. |
| productid | integer | NOT NULL | FK | Producto evaluado. |
| reviewername | Name | NOT NULL | — | Nombre del revisor. |
| reviewdate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de revisión. |
| emailaddress | varchar(50) | NOT NULL | — | Correo del revisor. |
| rating | integer | NOT NULL | — | Calificación otorgada. |
| comments | varchar(3850) | NULL | — | Comentario del revisor. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### ScrapReason

Motivos por los que se desechan productos durante la producción.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| scrapreasonid | smallint | NOT NULL, secuencia | PK | Identificador del motivo. |
| name | Name | NOT NULL | — | Nombre del motivo de descarte. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### TransactionHistory

Historial activo de movimientos de inventario.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| transactionid | integer | NOT NULL, secuencia | PK | Identificador de la transacción. |
| productid | integer | NOT NULL | FK | Producto involucrado. |
| referenceorderid | integer | NOT NULL | — | Orden de referencia. |
| referenceorderlineid | integer | NOT NULL, DEFAULT 0 | — | Línea de referencia. |
| transactiondate | timestamp | NOT NULL, DEFAULT now() | — | Fecha del movimiento. |
| transactiontype | char(1) | NOT NULL | — | Tipo de movimiento. |
| quantity | integer | NOT NULL | — | Cantidad afectada. |
| actualcost | numeric | NOT NULL | — | Costo real registrado. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### TransactionHistoryArchive

Archivo histórico de movimientos de inventario.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| transactionid | integer | NOT NULL | PK | Identificador archivado. |
| productid | integer | NOT NULL | FK | Producto involucrado. |
| referenceorderid | integer | NOT NULL | — | Orden de referencia. |
| referenceorderlineid | integer | NOT NULL, DEFAULT 0 | — | Línea de referencia. |
| transactiondate | timestamp | NOT NULL | — | Fecha del movimiento. |
| transactiontype | char(1) | NOT NULL | — | Tipo de movimiento. |
| quantity | integer | NOT NULL | — | Cantidad afectada. |
| actualcost | numeric | NOT NULL | — | Costo real registrado. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### UnitMeasure

Unidades de medida utilizadas por productos y componentes.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| unitmeasurecode | char(3) | NOT NULL | PK | Código de la unidad. |
| name | Name | NOT NULL | — | Nombre de la unidad. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### WorkOrder

Órdenes de trabajo para fabricar productos.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| workorderid | integer | NOT NULL, secuencia | PK | Identificador de la orden. |
| productid | integer | NOT NULL | FK | Producto a fabricar. |
| orderqty | integer | NOT NULL | — | Cantidad solicitada. |
| stockedqty | integer | NOT NULL, COMPUTED | — | Cantidad almacenada. |
| scrappedqty | smallint | NOT NULL, DEFAULT 0 | — | Cantidad descartada. |
| startdate | timestamp | NOT NULL | — | Fecha de inicio. |
| enddate | timestamp | NULL | — | Fecha de finalización. |
| duedate | timestamp | NOT NULL | — | Fecha de entrega esperada. |
| scrapreasonid | smallint | NULL | FK | Motivo de descarte. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### WorkOrderRouting

Etapas de producción de una orden de trabajo.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| workorderid | integer | NOT NULL | PK, FK | Orden de trabajo asociada. |
| productid | integer | NOT NULL | — | Producto en producción. |
| operationsequence | smallint | NOT NULL | PK | Secuencia de operación. |
| locationid | smallint | NOT NULL | FK | Ubicación de la operación. |
| scheduledstartdate | timestamp | NOT NULL | — | Inicio programado. |
| scheduledenddate | timestamp | NOT NULL | — | Fin programado. |
| actualstartdate | timestamp | NULL | — | Inicio real. |
| actualenddate | timestamp | NULL | — | Fin real. |
| actualresourcehrs | numeric(9,4) | NULL | — | Horas reales utilizadas. |
| plannedcost | numeric | NOT NULL | — | Costo planificado. |
| actualcost | numeric | NOT NULL | — | Costo real. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

### Esquema `sales`

#### CountryRegionCurrency

Relaciona países o regiones con monedas utilizadas.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| countryregioncode | varchar(3) | NOT NULL | PK, FK | País o región. |
| currencycode | char(3) | NOT NULL | PK, FK | Moneda utilizada. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### CreditCard

Tarjetas de crédito registradas para clientes.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| creditcardid | integer | NOT NULL, secuencia | PK | Identificador de la tarjeta. |
| cardtype | varchar(50) | NOT NULL | — | Tipo de tarjeta. |
| cardnumber | varchar(25) | NOT NULL | — | Número de tarjeta. |
| expmonth | smallint | NOT NULL | — | Mes de expiración. |
| expyear | smallint | NOT NULL | — | Año de expiración. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### Currency

Catálogo de monedas.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| currencycode | char(3) | NOT NULL | PK | Código de moneda. |
| name | Name | NOT NULL | — | Nombre de la moneda. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### CurrencyRate

Tasas de cambio entre pares de monedas.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| currencyrateid | integer | NOT NULL, secuencia | PK | Identificador de la tasa. |
| currencyratedate | timestamp | NOT NULL | — | Fecha de la tasa. |
| fromcurrencycode | char(3) | NOT NULL | FK | Moneda de origen. |
| tocurrencycode | char(3) | NOT NULL | FK | Moneda de destino. |
| averagerate | numeric | NOT NULL | — | Tasa promedio. |
| endofdayrate | numeric | NOT NULL | — | Tasa de cierre. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### Customer

Clientes individuales o corporativos.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| customerid | integer | NOT NULL, secuencia | PK | Identificador del cliente. |
| personid | integer | NULL | FK | Persona asociada, si aplica. |
| storeid | integer | NULL | FK | Tienda asociada, si aplica. |
| territoryid | integer | NULL | FK | Territorio de ventas. |
| accountnumber | varchar(10) | NOT NULL | — | Número de cuenta. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### PersonCreditCard

Relaciona personas con tarjetas de crédito.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Persona asociada. |
| creditcardid | integer | NOT NULL | PK, FK | Tarjeta asociada. |

#### SalesOrderHeaderSalesReason

Relaciona órdenes de venta con motivos comerciales.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| salesorderid | integer | NOT NULL | PK, FK | Orden asociada. |
| salesreasonid | integer | NOT NULL | PK, FK | Motivo asociado. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### SalesPerson

Vendedores empleados por la empresa.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Vendedor asociado. |
| territoryid | integer | NULL | FK | Territorio asignado. |
| salesquota | numeric | NULL | — | Cuota de ventas. |
| bonus | numeric | NOT NULL | — | Bonificación. |
| commissionpct | numeric | NOT NULL | — | Porcentaje de comisión. |
| salesytd | numeric | NOT NULL | — | Ventas acumuladas del año. |
| saleslastyear | numeric | NOT NULL | — | Ventas del año anterior. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### SalesPersonQuotaHistory

Historial de cuotas asignadas a vendedores.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Vendedor asociado. |
| quotadate | timestamp | NOT NULL | PK | Fecha de asignación. |
| salesquota | numeric | NOT NULL | — | Cuota asignada. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### SalesReason

Motivos comerciales asociados a las ventas.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| salesreasonid | integer | NOT NULL, secuencia | PK | Identificador del motivo. |
| name | Name | NOT NULL | — | Nombre del motivo. |
| reasontype | Name | NOT NULL | — | Tipo de motivo. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### SalesTaxRate

Tasas de impuesto asociadas a provincias o estados.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| salestaxrateid | integer | NOT NULL, secuencia | PK | Identificador de la tasa. |
| stateprovinceid | integer | NOT NULL | FK | Provincia o estado. |
| taxtype | smallint | NOT NULL | — | Tipo de impuesto. |
| taxrate | numeric | NOT NULL | — | Porcentaje de impuesto. |
| name | Name | NOT NULL | — | Nombre de la tasa. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### SalesTerritoryHistory

Historial de asignaciones de vendedores a territorios.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Vendedor asociado. |
| territoryid | integer | NOT NULL | PK, FK | Territorio asignado. |
| startdate | timestamp | NOT NULL | PK | Inicio de la asignación. |
| enddate | timestamp | NULL | — | Fin de la asignación. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### ShoppingCartItem

Artículos agregados a carritos de compra en línea.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| shoppingcartitemid | integer | NOT NULL, secuencia | PK | Identificador del ítem. |
| shoppingcartid | varchar(50) | NOT NULL | — | Identificador del carrito. |
| quantity | integer | NOT NULL | — | Cantidad seleccionada. |
| productid | integer | NOT NULL | FK | Producto agregado. |
| datecreated | timestamp | NOT NULL, DEFAULT now() | — | Fecha de creación. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |

#### Store

Tiendas asociadas a clientes corporativos.

| Campo | Tipo PostgreSQL | Restricciones | Clave | Descripción |
|---|---|---|---|---|
| businessentityid | integer | NOT NULL | PK, FK | Identificador de la tienda. |
| name | Name | NOT NULL | — | Nombre de la tienda. |
| salespersonid | integer | NULL | FK | Vendedor asignado. |
| demographics | xml | NULL | — | Datos demográficos de la tienda. |
| rowguid | uuid | NOT NULL, DEFAULT uuid_generate_v1() | — | Identificador global único. |
| modifieddate | timestamp | NOT NULL, DEFAULT now() | — | Fecha de última modificación. |
