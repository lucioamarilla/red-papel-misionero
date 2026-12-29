# 11 — Ducto D-09: delta de SGTE y materiales respecto de AE1

La consigna 2 pide redundancia **física**. En AE1 el único enlace de respaldo de campo era el
D-06 (Guardias de Seguridad). En AE2, además de los dos anillos in-rack del MDF, se agrega un
segundo ducto de fibra para **Básculas**: el **D-09**.

Este documento es el delta exacto que hay que llevarle a la planilla de materiales de AE1
(`AE1_Planilla_Materiales_Actualizada.xlsx`) para que las dos entregas queden consistentes.
Los ítems que no aparecen acá **no cambian**.

---

## 1. Por qué Básculas

Básculas es el único edificio con dos problemas de tendido simultáneos:

| Problema | Detalle |
|---|---|
| **Exposición mecánica** | su zanja cruza el playón de maniobras de camiones, que es donde se concentra el daño por choques, golpes de carretilla y Paso de montacargas |
| **Doble extremo de falla** | la zanja del D-08 es una de las más largas del predio (165 m) y comparte tramo con Recepción, así que un solo cable es un punto único de falla |

El D-09 recorre una **traza separada**, igual que hizo el D-06 con el D-05: es la misma lógica
que ya estaba aceptada en AE1 para Guardias, aplicada al segundo edificio con más riesgo. La
distancia se mantiene en 165 m porque va al mismo rack del IDF de Básculas, sólo que por el
otro lado del playón.

**Los 165 m son los mismos que el D-08 a propósito.** El IDF de Básculas tiene un rack de 12U
con un solo rack: los dos enlaces pueden salir por el mismo ODF, y así el ODF de ese edificio
sigue teniendo la misma cantidad de puertos que los demás.

---

## 2. Ficha del ducto nuevo

| Campo | Valor | Igual que |
|---|---|---|
| Etiqueta de cable | `D-09-R` (el sufijo `-R` indica respaldo, como el `D-06-R`) | `D-06-R` |
| Tramo | `SW-CORE-MDF Fa0/15` ↔ `SW-BASCU Gi0/2` | `D-08` |
| Distancia | **165 m** | `D-08` |
| Medio | fibra óptica monomodo OS2, 12 hilos | `D-08` |
| Canalización | ducto subterráneo HDPE, doble pared, **Ø32 mm** | `D-08` |
| Excavación | zanja de 0,40 × 0,80 m | `D-08` |
| Traza | separada del D-08 (por el lado opuesto del playón de maniobras) | `D-06` respecto del D-05 |
| Puertos del ODF | `ODF-MDF` p. 09 y `ODF-BAS` p. 02 | `ODF-MDF` p. 08 / `ODF-BAS` p. 01 |
| Optics | 2 módulos SFP+ 10G LR (uno por extremo) | `D-08` |

El criterio del Ø32 mm es el mismo que aplicó AE1: los tres ductos más largos (D-01 245 m,
D-02 242 m, D-05 236 m) llevan Ø50 mm; los medianos (D-03, D-04, D-07, D-06) llevan Ø40 mm; y
el de Básculas (D-08, 165 m) lleva Ø32 mm porque es el único de tramo corto y con menos caudal
de fibra. El D-09, con la misma longitud, lleva la misma sección.

---

## 3. Delta de la planilla de materiales

Los números de AE1 que se citan salen de la hoja **Materiales** de
`AE1_Planilla_Materiales_Actualizada.xlsx`.

### 3.1 Los que cambian

| Código | Material | AE1 | **AE2** | Δ | Precio unitario | Δ de costo |
|---|---|---|---|---|---|---|
| `MAT-FIB-001` | Fibra óptica monomodo OS2, 12 hilos | 1486 m | **1665 m** | **+179 m** | 1,80 | **+322,20** |
| `MAT-CAN-003` | Ducto HDPE corrugado doble pared Ø32 mm | 165 m | **330 m** | **+165 m** | 0,70 | **+115,50** |
| `MAT-OPT-002` | Módulo SFP+ 10G LR redundante | 2 unid. | **4 unid.** | **+2 unid.** | 80,00 | **+160,00** |
| | | | | | | **+597,70** |

**Cómo se calculan los 179 m de fibra.** En AE1 hay 1372 m de traza (la suma de los 8 ductos de
campo: 242 + 245 + 111 + 117 + 236 + 80 + 176 + 165) y se compraron 1486 m de fibra. La
diferencia, 114 m, es la reserva para empalmes, holguras en las cámaras y cortes: **8,3 %**. El
El D-09 son 165 m de traza, así que con el mismo criterio la compra es 165 × 1,083 = **178,7 m**,
redondeado a **179 m** en la planilla. El criterio y la aritmética están en la sección 4.

**Sobre `MAT-OPT-002`.** AE1 ya tenía un ítem aparte, de 2 unidades, para los dos SFP+ del
enlace redundante de Guardias. La forma más limpia de mantener la trazabilidad es **duplicar
ese ítem** y no sumar unidades a un código que dice «redundante Guardias»:

| Código | Material | Cantidad | Unidad | Referencia |
|---|---|---|---|---|
| `MAT-OPT-003` | Módulo SFP+ 10G LR redundante Básculas | 2 | unid. | III-F / D-09 |

Si se prefiere no crear un código nuevo, la alternativa es llevar `MAT-OPT-002` a 4 unidades y
cambiar su descripción a «Módulo SFP+ 10G LR enlaces redundantes». Las dos opciones son
defendibles; la primera es la que conserva la trazabilidad ducto por ducto.

### 3.2 Los que hay que revisar con el relevamiento

Estos ítems no se pueden cotizar de antemano porque la planilla de AE1 los tiene como
«pendiente de relevamiento» o como cantidad global sin desglose por ducto. Hay que mirarlos
contra el plano de canalizaciones y el corte de vista del D-08:

| Código | Material | Por qué hay que revisarlo | Acción sugerida |
|---|---|---|---|
| `MAT-CAN-004` | Cámara de inspección CI-XX (14 unid. en total) | las 14 cámaras están repartidas entre los 8 ductos y la planilla no dice cuántas lleva cada uno | replicar en el D-09 **la misma cantidad que tenga el D-08**, en el mismo criterio de separación (una cada ~40 m) |
| `MAT-CAN-005` | Cruce de calzada CC-XX (3 unid. en total) | si el D-08 cruza el playón con un cruce reforzado, el D-09 tiene que cruzarlo por el otro lado y necesita el mismo refuerzo | **1 cruce adicional** si el D-09 cruza la calzada del playón; el criterio es el del corte de vista |
| `MAT-CAN-006` | Bandeja portacables 100×50 | «pendiente relevamiento por edificio» | no cambia: es interior, y el D-09 no entra a ningún edificio nuevo |
| `MAT-CAN-007` | Caño EMT (bajada a toma) | ídem | no cambia |
| `MAT-CAN-008` | Caja de pase | ídem | no cambia |
| `MAT-ACC-001` | Set de bandejas / organizadores | uno por edificio (8 sets) | no cambia: no hay edificio nuevo |

El **criterio de cámaras de inspección** que se viene usando en AE1 es el del Plano 08: una
cámara cada 40 m aproximadamente, más una en cada cambio de dirección y en cada cruce de
calzada. Con 165 m de traza son 4 cámaras más 1 en el cruce, si el D-08 tiene esa misma
cantidad.

### 3.3 Los que no cambian

| Código | Material | Por qué no cambia |
|---|---|---|
| `MAT-CAB-001` | Cable UTP Cat6A 4 pares, 8015 m | los 3 cables nuevos de red (`NF-01`, `NF-01B`, `NF-03`, `NF-04`) van in-rack y miden menos de 2 m cada uno. Sobre los 8015 m ya hay holgura de sobra. |
| `MAT-CAN-001` | Ducto HDPE Ø50 mm, 723 m | corresponde a los 3 ductos largos; el D-09 no es de ese grupo |
| `MAT-CAN-002` | Ducto HDPE Ø40 mm, 484 m | corresponde a los 4 ductos medianos; el D-09 no es de ese grupo |
| `MAT-CAN-009` | Toma RJ45 Cat6A, 137 unid. | la dotación de puestos no cambia: siguen siendo 137 tomas |
| `MAT-RAC-001` … `003` | Racks 42U / 12U / 18U | no hay racks nuevos: el D-09 entra al rack de Básculas que ya existe |
| `MAT-PAT-001` … `003` | Patch panels y ODF | los 10 patch de cobre y los 8 ODF siguen siendo los mismos. El ODF de Básculas ya tiene la reserva de puertos: es el único que tiene 2 fibras y los demás tienen 1 |
| `MAT-SWI-001` … `003` | Switches | no hay switches nuevos: el uplink de respaldo usa los puertos libres del `SW-BASCU` y del `SW-CORE-MDF` |
| `MAT-ACC-002` | Patch cord Cat6A, 270 unid. | 2 × 135, uno por extremo de cada interconexión de puesto. La cantidad de parches no cambia |
| `MAT-ACC-003` | Etiquetadora + kit de identificación | ya estaba en AE1, y es lo que permite implementar la consigna 3 |
| `MAT-TEL-001` | Central IP UCM6304 | sin cambios |

---

## 4. Control: la suma de ductos cierra

Un chequeo rápido para verificar que la planilla sigue cuadrando con el planteo.

| Grupo de ductos | Ductos | Traza | Sección del ducto |
|---|---|---|---|
| Largos | D-01 (245) + D-02 (242) + D-05 (236) | 723 m | Ø50 mm — `MAT-CAN-001`: 723 m ✓ |
| Medianos | D-03 (111) + D-04 (117) + D-07 (176) + D-06 (80) | 484 m | Ø40 mm — `MAT-CAN-002`: 484 m ✓ |
| Cortos | D-08 (165) + D-09 (165) | 330 m | Ø32 mm — `MAT-CAN-003`: 165 → 330 m ✓ |
| **Total AE2** | **9 ductos** | **1372 + 165 = 1537 m** | |
| **Fibra comprada** | | **1665 m** | |

**La reserva de fibra no cambia de porcentaje.** En AE1 se compraron 1486 m de fibra para
1372 m de traza: la diferencia, 114 m, es la reserva para empalmes, holguras en las cámaras de
inspección y cortes, y equivale al **8,3 %**. Para el D-09, 165 m de traza con el mismo criterio
dan 165 × 1,083 = **178,7 m**, que se compran redondeados a **179 m**:

| | AE1 | AE2 | Δ |
|---|---|---|---|
| Traza de fibra de campo | 1372 m | 1537 m | +165 m |
| Fibra comprada | 1486 m | **1665 m** | +179 m |
| Reserva | 114 m (8,3 %) | 128 m (8,3 %) | +14 m |

Con 179 m el total de fibra queda en **1665 m**, no en 1664: la diferencia de un metro con el
redondeo a la baja es exactamente la holgura que se le deja al D-09 para el empalme en las
cámaras. Comprar 178 m también es válido, pero hay que **declarar** el criterio: lo que no es
defendible es que el número de metros comprados y el de metros de traza no expliquen la
diferencia.

Si la planilla ya quedó con 1664 m, el delta real es de 178 m y la reserva total de la planta
pasa a 127 m, o sea 8,26 %. La diferencia con 8,30 % es despreciable y se menciona en una línea
si se pregunta.

## 5. Qué hay que actualizar en el resto de los documentos de AE1

| Documento de AE1 | Qué cambiar |
|---|---|
| `01_Plano_General_Predio` (PDF) | sumar el D-09 al plano de ductos, con la traza separada del D-08 |
| `08_Plano_de_canalizaciones_y_cruces` (PDF) | dibujar el D-09 y sus cámaras de inspección; si cruza la calzada, el cruce `CC-04` |
| `06_Corte_de_zanja_tendido_subterraneo` (PDF) | el corte es idéntico al del D-08 (Ø32 mm, 0,40 × 0,80 m): no cambia |
| `04_Backbone_MDF-IDF_Especialización_de_canalización` (PDF) | el D-09 es una repetición del D-08 en canalización: se agrega a la lista |
| Tabla I del informe (medios y servicios) | una fila más: `D-09`, 165 m, fibra OS2 12 hilos, respaldo de Básculas |
| Tabla VI del informe (ductos) | una fila más |
| `07_Gantt-Papel_Misionero` (PDF) | agregar la ejecución del D-09, en la misma fecha que el D-08 o una fecha posterior |
| `AE1_Planilla_Materiales_Actualizada.xlsx` | el delta de la sección 3 |

Los PDF de AE1 son dibujos de AutoCAD exportados: si no se los puede editar, lo práctico es dejar
constancia por escrito del delta (este documento) y presentarlo junto con la planilla
actualizada. En una defensa oral eso es suficiente y además demuestra que el cambio se
calculó.

---

## 6. En Packet Tracer

El D-09 se modela con **cobre directo**, como todos los demás enlaces de backbone, por la
limitación de Packet Tracer que se explica en `07_STP_RSTP.md` (sección 7): no se pueden
cargar 9 pares de módulos SFP en un solo switch.

Lo que sí se hace en Packet Tracer:

- el cable aparece en `01_CABLEADO_AE2.csv` con la fila `D-09-R` y las dos columnas de medio
  (`cobre` en Packet Tracer, `fibra OS2 12 hilos` en la instalación real);
- las dos interfaces tienen la `description` con el ducto, la longitud y el medio real;
- la `description` de `SW-BASCU Gi0/2` dice `BACKBONE D-09 -> SW-CORE-MDF (165 m) - ENLACE DE
  RESPALDO`, igual que la de `Gi0/1` dice `D-08`;
- el trunk `SW-CORE-MDF Fa0/15` está configurado con las VLANs 11, 30, 40, 50 y 99 y con
  `spanning-tree cost 40000`.

Para verlo en fibra de verdad hay que cambiar de modelo de switch: el `3560-24PS` no admite
módulos agregables, así que no se le puede poner fibra. Los dos caminos verificados:

- **`3650-24PS`** (en lugar de `3560-24PS`) con el módulo **`GLC-LH-SMD`**, que es un SFP
  1000BASE-LX/LH óptico. Sus uplinks se llaman `GigabitEthernet1/0/1`, así que hay que adaptar
  los archivos (sección 5 de `14_ADAPTADOR_PT9.md`).
- **`Switch-PT`** con el módulo **`PT-SWITCH-NM-1FGE`**, que conserva la numeración
  `Gi0/1` y `Gi0/2` y no obliga a adaptar nada.

En los dos casos: *Physical → Modules* para agregar el módulo, y después un cable **Fiber** entre
`Gi0/2` y `Fa0/15`. Es el mismo paso a seguir que con el par `D-05` / `D-06` de Guardias.
