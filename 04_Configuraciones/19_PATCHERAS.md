# PATCHERAS — consola de las 10 patcheras (consigna 3)

Este documento es la vista de rack: qué patch panel hay, dónde va, y qué hay rotulado en cada
puerto. Complementa a `../04_ETIQUETADO.md` (la nomenclatura) y a `../05_ETIQUETAS_AE2.csv`
(el detalle de los 135 puertos).

---

## 1. Las 10 patcheras de la instalación

La planilla de materiales de AE1 (`MAT-PAT-001` y `MAT-PAT-002`) compre 8 patch panels de cobre:
2 de 48 puertos (Administración y Producción) y 6 de 24 (los IDF). En el modelo de Packet Tracer,
donde cada edificio grande se resuelve con dos bancos de 24, son **10**.

| Patchera | Tipo en la instalación | Patch panel | Switch | Puertos | Puestos |
|---|---|---|---|---|---|
| `PP-ADM-A` | módulo A del patch de 48p de Administración | 24p Cat6A | `SW-ADM-A` | 001–024 | 24 |
| `PP-ADM-B` | módulo B del patch de 48p de Administración | 24p Cat6A | `SW-ADM-B` | 001–024 | 24 |
| `PP-PRD-A` | módulo A del patch de 48p de Producción | 24p Cat6A | `SW-PROD-A` | 001–013 | 13 |
| `PP-PRD-B` | módulo B del patch de 48p de Producción | 24p Cat6A | `SW-PROD-B` | 001–013 | 13 |
| `PP-ACO-1` | patch de 24p del IDF Acopio | 24p Cat6A | `SW-ACPIO` | 001–015 | 15 |
| `PP-CAL-1` | patch de 24p del IDF Control de Calidad | 24p Cat6A | `SW-CALID` | 001–013 | 13 |
| `PP-EMP-1` | patch de 24p del IDF Empaque | 24p Cat6A | `SW-EMPAQ` | 001–013 | 13 |
| `PP-GUA-1` | patch de 24p del IDF Guardias | 24p Cat6A | `SW-GUARD` | 001–007 | 7 |
| `PP-REC-1` | patch de 24p del IDF Recepción | 24p Cat6A | `SW-RECEP` | 001–009 | 9 |
| `PP-BAS-1` | patch de 24p del IDF Básculas | 24p Cat6A | `SW-BASCU` | 001–004 | 4 |
| | | | | | **135** |

Cada patchera lleva, además, un sticker propio en el marco:

```
   PP-GUA-1 · IDF Guardias de Seguridad · rack 12U de pared
   switch: SW-GUARD · patch de 24p Cat6A · 7 puestos en servicio
   troncales que salen de este IDF: Gi0/1 (D-05) y Gi0/2 (D-06, respaldo)
```

Esa última línea es la que hace útil el sticker del marco: en una sala con racks de 12U pegados
a la pared, saber de un vistazo qué patchera es cuál y qué troncales salen de ahí ahorra el
trabajo de abrir el switch.

---

## 2. Distribución física

| Patchera | Rack | Posición en el rack | Patch cords que salen |
|---|---|---|---|
| `PP-ADM-A` | 42U del MDF (compartido con el core) | U/3, debajo del core | 24 horizontales + 1 vertical al `SW-ADM-A` |
| `PP-ADM-B` | 42U del MDF | U/6, debajo de `PP-ADM-A` | 24 horizontales + 2 verticales (`Gi0/1` y `Gi0/2`) |
| `PP-PRD-A` | 18U de pared del IDF Producción | U/4 | 13 horizontales + 1 vertical al `SW-PROD-A` |
| `PP-PRD-B` | 18U de pared del IDF Producción | U/7 | 13 horizontales + 2 verticales |
| `PP-ACO-1` | 12U de pared | U/3 | 15 horizontales + 1 vertical |
| `PP-CAL-1` | 12U de pared | U/3 | 15 horizontales + 1 vertical |
| `PP-EMP-1` | 12U de pared | U/3 | 15 horizontales + 1 vertical |
| `PP-GUA-1` | 12U de pared | U/3 | 9 horizontales + 2 verticales (el par redundante) |
| `PP-REC-1` | 12U de pared | U/3 | 11 horizontales + 1 vertical |
| `PP-BAS-1` | 12U de pared | U/3 | 6 horizontales + 2 verticales (el par redundante) |

En total, **270 patch cords de cobre** (`MAT-ACC-002` en la planilla): 135 horizontales (puesto a
patchera) y 135 verticales (patchera a switch). El patch cord del puesto a la patchera es el que
tiene la etiqueta de roseta en un extremo; el de la patchera al switch lleva la etiqueta de
patchera.

### 2.1 El rack 42U del MDF, en detalle

Es el rack más cargado y el único con equipo de red además de patcheras y switches:

| U | Elemento |
|---|---|
| U/1–2 | `SRV-ARCHIVOS`, `SRV-CORREO`, `CALL-AGENT` (puerto `Fa0/10`, `Fa0/11`, `Fa0/12` del core) |
| U/3 | `PP-ADM-A` (patch panel 24p) |
| U/4 | `PP-PRD-A` + `PP-PRD-B` (los dos bancos de Producción) |
| U/5 | `PP-MDF-2` (patch de red: troncales in-rack y servidores) |
| U/6 | `PP-ADM-B` (patch panel 24p) |
| U/7 | `ODF-MDF` (ODF de fibra, 9 puertos = los 9 ductos de campo) |
| U/8 | `SW-CORE-MDF` (3560-24PS) |
| U/9 | `SW-ADM-A` + `SW-ADM-B` (los dos bancos de Administración) |
| U/10 | `SW-PROD-A` + `SW-PROD-B` |
| U/11 | `R1-INTERVLAN` (2911) |
| U/12 | `ASA5505` |
| U/13 | `R1-EDGE` (2911) |
| U/14 | regletas PDU y bandeja de cables |

`PP-MDF-2` es la patchera de red del rack: sus puertos numerados 049 a 055 llevan los siete
enlaces in-rack, y son los que están rotulados en la sección 4 de `../04_ETIQUETADO.md`.

---

## 3. Los puertos de cada patchera

El detalle de los 135 puertos, con equipo, VLAN y color de etiqueta, está en
`../05_ETIQUETAS_AE2.csv`. Acá va el resumen por patchera, que es lo que se lee en el rack.

### `PP-ADM-A` — Administración, banco 1 · 24 puertos · VLANs 10, 40

| Puertos | Qué hay patcheado |
|---|---|
| 001–018 | 18 PC (`PC-ADM-01` … `PC-ADM-18`) en VLAN 10, con un patch cord de voz al lado |
| 019–024 | 6 teléfonos IP (`TEL-ADM-01` … `TEL-ADM-06`) en VLAN 40 |
| — | el patch cord vertical al `SW-ADM-A Gi0/1` (trunk) y al `Gi0/2` (troncal interno) |

### `PP-ADM-B` — Administración, banco 2 · 24 puertos · VLANs 10, 30, 40, 50

| Puertos | Qué hay patcheado |
|---|---|
| 001–014 | 14 teléfonos IP (`TEL-ADM-07` … `TEL-ADM-20`) en VLAN 40 |
| 015–017 | 3 impresoras (`IMPR-ADM-01` … `-03`) en VLAN 10 |
| 018–021 | 4 cámaras IP (`CAM-ADM-01` … `-04`) en VLAN 30 |
| 022–024 | 3 AP Wi-Fi (`AP-ADM-01` … `-03`) en VLAN 50 |
| — | el patch cord vertical al `SW-ADM-B Gi0/1` (troncal interno) y al `Gi0/2` (**respaldo**) |

### `PP-PRD-A` — Producción, banco 1 · 13 puertos · VLANs 20, 30, 40

| Puertos | Qué hay patcheado |
|---|---|
| 001–006 | 6 PC (`PC-PROD-01` … `-06`) en VLAN 20 |
| 007–011 | 5 teléfonos IP (`TEL-PROD-01` … `-05`) en VLAN 40 |
| 012 | 1 impresora (`IMPR-PROD-01`) en VLAN 20 |
| 013 | 1 cámara (`CAM-PROD-01`) en VLAN 30 |
| — | patch cord vertical al `SW-PROD-A Gi0/1` (trunk) y al `Gi0/2` (troncal interno) |

### `PP-PRD-B` — Producción, banco 2 · 13 puertos · VLANs 30, 50

| Puertos | Qué hay patcheado |
|---|---|
| 001–009 | 9 cámaras IP (`CAM-PROD-02` … `-10`) en VLAN 30 |
| 010–013 | 4 AP Wi-Fi (`AP-PROD-01` … `-04`) en VLAN 50 |
| — | patch cord vertical al `SW-PROD-B Gi0/1` (troncal interno) y al `Gi0/2` (**respaldo**) |

### Los 6 IDF de una patchera

| Patchera | Puertos | Reparto |
|---|---|---|
| `PP-ACO-1` | 001–015 | 3 PC (11) · 3 teléfonos (40) · 1 impresora (11) · 6 cámaras (30) · 2 AP (50) |
| `PP-CAL-1` | 001–013 | 6 PC (11) · 3 teléfonos (40) · 1 impresora (11) · 2 cámaras (30) · 1 AP (50) |
| `PP-EMP-1` | 001–013 | 3 PC (11) · 3 teléfonos (40) · 1 impresora (11) · 4 cámaras (30) · 2 AP (50) |
| `PP-GUA-1` | 001–007 | 2 PC (11) · 2 teléfonos (40) · 2 cámaras (30) · 1 AP (50) |
| `PP-REC-1` | 001–009 | 2 PC (11) · 2 teléfonos (40) · 1 impresora (11) · 3 cámaras (30) · 1 AP (50) |
| `PP-BAS-1` | 001–004 | 1 PC (11) · 1 teléfono (40) · 2 cámaras (30) |

---

## 4. El orden de patcheo

Patchear en orden correlativo, de la toma más baja a la más alta del patch panel, y no al revés.
Un patch panel patcheado de abajo hacia arriba permite trabajar con el panel apoyado en la
bandeja sin que los cords de arriba estorben a los de abajo.

1. Localizar la roseta por su etiqueta (`PM-…-NNN-D`).
2. Traer el patch cord **de datos** hasta el puerto `NNN` de la patchera del banco que
   corresponde.
3. Localizar el periscopio y traer el patch cord **de voz** al mismo puerto `NNN`.
4. Del lado de la patchera, conectar los dos cords al patch panel y, a la vez, al switch.

En los puestos de Producción, Básculas, Guardias, Recepción, Empaque y Control de Calidad hay un
patch cord por toma. En Administración hay dos, y por eso el panel de 48 puestos tiene el doble
de patch cords: es el único edificio con voz en todos los puestos.

---

## 5. Verificación de la patchera

Antes de dar por cerrada una patchera:

| # | Prueba | Cómo |
|---|---|---|
| 1 | Cada puerto con equipo tiene su sticker | comparar con `../05_ETIQUETAS_AE2.csv` |
| 2 | El número de la toma es el mismo en roseta y patchera | recorrido físico de los N puertos |
| 3 | El switch ve la MAC del equipo en el puerto correcto | `show mac address-table` |
| 4 | El equipo obtiene IP de su VLAN | `show ip dhcp binding` en el router |
| 5 | Los puestos de voz tienen doble patch | revisar los 20 puestos de Administración |
| 6 | Las 2 tomas de reserva están rotuladas «libre» | `SW-ADM-A Fa0/23` y `Fa0/24` |

El punto 3 es el que detecta un error de patcheo con más valor: si el switch aprendió la MAC del
equipo en un puerto distinto del que dice su etiqueta, hay un cable cruzado y hay que
reencontrarlo. En una red con 7 VLANs ese es el error que más tiempo lleva diagnosticar si no se
detecta en el momento.
