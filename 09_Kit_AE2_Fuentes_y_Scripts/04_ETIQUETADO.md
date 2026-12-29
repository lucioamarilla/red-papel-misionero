# 04 — Etiquetado de los puestos de trabajo (consigna 3)

> «Etiquetar cada puesto de trabajo con su debida identificación del lado de la terminal ya
> sea en el periscopio o roseta y del lado del rack en la patchera.»

En este proyecto un puesto de trabajo **no es un cable suelto**: es un circuito con tres
puntos identificables. Los tres llevan el mismo código, y ese es el punto de toda la
convención.

```
   LADO TERMINAL                          LADO RACK
 ┌───────────────────┐   patch cord   ┌──────────────┐   patch cord   ┌──────────────┐
 │  ROSETA /         │ ═══════════►  │  PATCHERA    │ ═══════════►  │   SWITCH     │
 │  PERISCOPIO       │                │  PP-xxx-y    │               │  SW-xxx      │
 │                   │                │              │               │              │
 │  PM-GUA-1-001-D   │                │ PM-GUA-1-001 │               │ Fa0/1        │
 └───────────────────┘                └──────────────┘               └──────────────┘
   etiqueta pegada en                  etiqueta pegada en             description del
   la cara de la roseta                 el puerto de la patchera      puerto del switch
```

Con el mismo código en los tres puntos, se encuentra un extremo mirando el otro sin necesidad de
ninguna planilla: se saca el cable de un lado, se lee la etiqueta y se sabe exactamente dónde
va el otro extremo.

> **Ojo con una cosa antes de seguir:** en este proyecto un **puesto de trabajo** (la roseta y el
> periscopio de un escritorio) **no es un circuito, son dos**. La roseta va a un puerto del switch
> y el periscopio va a otro, porque el modelo de switches de AE1 le da a cada teléfono IP un
> puerto propio en lugar de colgarlo detrás de la PC. Por eso el número de etiqueta del
> periscopio del puesto 1 no es el mismo que el de la roseta del puesto 1, y eso está bien: el
> número identifica **el circuito**, no el puesto. El nombre del puesto va en la segunda línea
> del sticker (sección 2), que es donde lo lee el usuario.

---

## 1. La nomenclatura

```
   PM - <EDIF> - <BANCO> - <TOMA> - <TIPO>
   │     │        │        │        └── Letra del servicio (tabla 2)
   │     │        │        └─────────── Número de toma, 3 dígitos
   │     │        └──────────────────── Banco del switch (tabla 3)
   │     └───────────────────────────── Código de edificio (tabla 1)
   └──────────────────────────────── Proyecto: Papel Misionero
```

### Tabla 1 — Código de edificio

| Código | Edificio | VLAN de datos | Patchera | Switch(es) | Rack |
|---|---|---|---|---|---|
| `ADM` | Administración (MDF) | 10 | `PP-ADM-A`, `PP-ADM-B` | `SW-ADM-A`, `SW-ADM-B` | 42U compartido con el core |
| `PRD` | Producción | 20 | `PP-PRD-A`, `PP-PRD-B` | `SW-PROD-A`, `SW-PROD-B` | 18U de pared |
| `ACO` | Acopio | 11 | `PP-ACO-1` | `SW-ACPIO` | 12U de pared |
| `CAL` | Control de Calidad | 11 | `PP-CAL-1` | `SW-CALID` | 12U de pared |
| `EMP` | Empaque | 11 | `PP-EMP-1` | `SW-EMPAQ` | 12U de pared |
| `GUA` | Guardias de Seguridad | 11 | `PP-GUA-1` | `SW-GUARD` | 12U de pared |
| `REC` | Recepción y Control de Camiones | 11 | `PP-REC-1` | `SW-RECEP` | 12U de pared |
| `BAS` | Básculas | 11 | `PP-BAS-1` | `SW-BASCU` | 12U de pared |

### Tabla 2 — Sufijo del tipo de servicio

| Sufijo | Servicio | VLAN | Equipos | Cantidad |
|---|---|---|---|---|
| `D` | Datos (jack RJ45 de la roseta) | 10 / 11 / 20 | 41 PC | 41 |
| `V` | Voz (jack RJ11 del periscopio) | 40 | 39 teléfonos IP | 39 |
| `I` | Impresora / fotocopiadora | 10 / 11 / 20 | 8 impresoras | 8 |
| `C` | CCTV | 30 | 33 cámaras IP | 33 |
| `W` | Wi-Fi | 50 | 14 AP | 14 |

El servicio `D` y el `V` van **siempre juntos** en un puesto de trabajo, pero en **circuitos
distintos**: la roseta (datos) y el periscopio (voz) tienen cada uno su número de etiqueta, su
puerto de patchera y su puerto de switch. Ejemplo del puesto 1 de Administración:

| Lado terminal | Etiqueta | Patchera | Puerto | Switch | Puerto |
|---|---|---|---|---|---|
| roseta, jack de datos | `PM-ADM-A-001-D` | `PP-ADM-A` | 001 | `SW-ADM-A` | `Fa0/1` |
| periscopio, jack de voz | `PM-ADM-A-019-V` | `PP-ADM-A` | 019 | `SW-ADM-A` | `Fa0/19` |

Los dos stickers dicen «Puesto 1» en la segunda línea, que es lo que le sirve al usuario. Los
números son distintos porque son cables distintos, y esa es la gracia: un técnico que
desenchufe el periscopio tiene que poder encontrar su propio cable, no el de la roseta.

### Tabla 3 — Banco

| Valor | Significado |
|---|---|
| `A` / `B` | Bloque de 24 puertos de un switch de 48 puertos, modelado como dos bancos de 24 (Administración y Producción) |
| `1` | Switch de un solo banco (los 6 IDF) |

### Tabla 4 — Color de la etiqueta por VLAN

| VLAN | Servicio | Color | Código |
|---|---|---|---|
| 10 | Datos / Administración | azul | `#1f4e9c` |
| 11 | Datos generales | celeste | `#2e9bd6` |
| 20 | Producción | verde | `#1f7a3d` |
| 30 | CCTV | negro | `#111111` |
| 40 | VoIP | blanco | `#f2f2f2` |
| 50 | Wi-Fi | violeta | `#7a3fa0` |
| 99 | Gestión | amarillo | `#d9a400` |
| 999 | native de trunk | gris | **no se usa: no se etiqueta** |

El color no reemplaza al código: sirve para encontrar rápido de qué VLAN es un cable cuando se
tiene la etiqueta de frente al revés o a contraluz. La franja de color va en el borde
izquierdo de la etiqueta.

---

## 2. Los dos stickers de cada extremo

### Lado terminal (roseta o periscopio)

Se pega un sticker **por jack**, en la cara visible de la placa, con el código de este proyecto:

| Elemento | Texto del sticker | Ejemplo |
|---|---|---|
| Roseta, jack de datos | `PM-<EDIF>-<BANCO>-<TOMA>-D` | `PM-GUA-1-001-D` |
| Periscopio, jack de voz | `PM-<EDIF>-<BANCO>-<TOMA>-V` | `PM-GUA-1-003-V` |
| Cámara en placa de pared | `PM-<EDIF>-<BANCO>-<TOMA>-C` | `PM-BAS-1-003-C` |
| AP en techo | `PM-<EDIF>-<BANCO>-<TOMA>-W` | `PM-ADM-B-022-W` |

Debajo del código, en letra más chica, va el **nombre del puesto** tal como lo usa el usuario.
No es decorativo: es lo que permite que un técnico que no sepa la nomenclatura, o el propio
usuario, sepa qué equipo es. En el periscopio de voz es **necesario**, porque el número de
circuito no coincide con el número de puesto (ver la nota del principio).

```
   ┌─────────────────────────┐
   ▌ PM-GUA-1-001-D          │   ← código (obligatorio)
   ▌ Puesto 1 - Vigilancia   │   ← nombre del puesto
   └─────────────────────────┘

   ┌─────────────────────────┐
   ▌ PM-ADM-A-019-V          │   ← el circuito de voz del puesto 1
   ▌ Puesto 1 -mostrador     │   ← el mismo puesto, para que se entienda
   └─────────────────────────┘
```

### Lado rack (patchera)

Sobre el **puerto de la patchera** va un sticker con **el mismo número**, más la referencia al
switch. El código va sin la letra de servicio porque cada puerto de patchera alimenta un solo
circuito: no hay ambigüedad posible.

```
   PP-GUA-1
   ┌───────────────────────────────────────┐
   ▌003 │ PM-GUA-1-003                      │   ← puerto + etiqueta
   ▌    │ SW-GUARD Fa0/3 · VLAN 11/40      │   ← a dónde va, y por qué VLAN
   └───────────────────────────────────────┘
```

En el patch panel **de 48 puertos de Administración y Producción** el sticker va en el puerto
físico; el código ya dice si es el módulo A o el B (nota 3).

---

## 3. Cómo se numeran las tomas

**El número de la toma es el número de puerto del switch, en su propio banco, con 3 dígitos.**

| Patchera | Puertos | Etiquetas | Rango de puertos del switch |
|---|---|---|---|
| `PP-ADM-A` | 001 – 024 | `PM-ADM-A-001-D` … `PM-ADM-A-024-V` | `SW-ADM-A` `Fa0/1` … `Fa0/24` |
| `PP-ADM-B` | 001 – 024 | `PM-ADM-B-001-V` … `PM-ADM-B-024-W` | `SW-ADM-B` `Fa0/1` … `Fa0/24` |
| `PP-ACO-1` | 001 – 015 | `PM-ACO-1-001-D` … `PM-ACO-1-015-W` | `SW-ACPIO` `Fa0/1` … `Fa0/15` |
| `PP-PRD-A` | 001 – 013 | `PM-PRD-A-001-D` … `PM-PRD-A-013-C` | `SW-PROD-A` `Fa0/1` … `Fa0/13` |
| `PP-PRD-B` | 001 – 013 | `PM-PRD-B-001-C` … `PM-PRD-B-013-W` | `SW-PROD-B` `Fa0/1` … `Fa0/13` |
| `PP-CAL-1` | 001 – 013 | `PM-CAL-1-001-D` … `PM-CAL-1-013-W` | `SW-CALID` `Fa0/1` … `Fa0/13` |
| `PP-EMP-1` | 001 – 013 | `PM-EMP-1-001-D` … `PM-EMP-1-013-W` | `SW-EMPAQ` `Fa0/1` … `Fa0/13` |
| `PP-GUA-1` | 001 – 007 | `PM-GUA-1-001-D` … `PM-GUA-1-007-W` | `SW-GUARD` `Fa0/1` … `Fa0/7` |
| `PP-REC-1` | 001 – 009 | `PM-REC-1-001-D` … `PM-REC-1-009-W` | `SW-RECEP` `Fa0/1` … `Fa0/9` |
| `PP-BAS-1` | 001 – 004 | `PM-BAS-1-001-D` … `PM-BAS-1-004-C` | `SW-BASCU` `Fa0/1` … `Fa0/4` |

Son 10 patcheras y 135 puertos. El detalle de los 135, uno por uno, está en
`05_ETIQUETAS_AE2.csv` y en las dos columnas nuevas de `03_MAPA_PUERTOS_AE2.csv`
(`etiqueta_roseta_periscopio` y `puerto_patchera`).

### Cómo se ordenan los puertos dentro de un switch

Dentro de cada banco, los puertos se asignan por bloques, en este orden:

1. `Fa0/1 … Fa0/18` — las PC (Administración) o `Fa0/1 … Fa0/6` (Producción)
2. seguido, los teléfonos IP
3. luego las impresoras
4. luego las cámaras IP
5. por último los AP Wi-Fi

El orden importa por una razón práctica: si un puerto se rompe y hay que mover un puesto de
lugar, el número de toma sigue siendo el mismo y sólo hay que reetiquetar **una** patchera.

Las 2 tomas de voz de Administración que quedan instaladas sin equipo (hay 20 teléfonos para
18 PCs) están en `SW-ADM-A Fa0/23` y `Fa0/24`, y también llevan etiqueta: `PM-ADM-A-023-V` y
`PM-ADM-A-024-V` con la leyenda «libre». Es preferible rotularlas ahora que dejarlas en blanco,
porque una toma sin identificar es una toma que se va a usar sin documentar.

---

## 4. Etiquetado de la red (backbone y equipos)

Los puestos de trabajo no son el único circuito que hay que identificar. La red tiene 24 enlaces
de red, y cada uno lleva etiqueta en **las dos patcheras** (o en el ODF, si es de fibra).

| Etiqueta | Enlace | Tipo | Patchera del IDF | Patchera del core | Etiqueta |
|---|---|---|---|---|---|
| `NF-00` | `SW-ADM-A Gi0/1` ↔ `SW-CORE-MDF Gi0/1` | cobre, in-rack | `PP-MDF-2` p. 049 | `PP-MDF-2` p. 050 | `PM-MDF-2-049` |
| `NF-00B1` | `SW-ADM-A Gi0/2` ↔ `SW-ADM-B Gi0/1` | cobre, in-rack | `PP-ADM-B` p. 025 | `PP-ADM-A` p. 025 | `PM-ADM-B-025` |
| `NF-00B2` | `SW-PROD-A Gi0/2` ↔ `SW-PROD-B Gi0/1` | cobre, in-rack | `PP-PRD-B` p. 014 | `PP-PRD-A` p. 014 | `PM-PRD-B-014` |
| `NF-01` | `SW-CORE-MDF Gi0/2` ↔ `R1-INTERVLAN Gi0/0` | cobre, in-rack | `PP-MDF-2` p. 051 | — (en el router) | `PM-MDF-2-051` |
| `NF-01B` | `R1-INTERVLAN Gi0/1` ↔ `ASA5505 Gig0/1` | cobre, in-rack | `PP-MDF-2` p. 052 | — | `PM-MDF-2-052` |
| `NF-02` | `ASA5505 Gig0/0` ↔ `R1-EDGE Gi0/0` | cobre, in-rack | `PP-MDF-2` p. 053 | — | `PM-MDF-2-053` |
| `NF-03` | `SW-ADM-B Gi0/2` ↔ `SW-CORE-MDF Fa0/13` | cobre, in-rack | `PP-ADM-B` p. 026 | `PP-MDF-2` p. 054 | `PM-ADM-B-026` |
| `NF-04` | `SW-PROD-B Gi0/2` ↔ `SW-CORE-MDF Fa0/14` | cobre, in-rack | `PP-PRD-B` p. 015 | `PP-MDF-2` p. 055 | `PM-PRD-B-015` |
| `D-01` | `SW-PROD-A Gi0/1` ↔ core `Fa0/2` | fibra OS2 12 hilos, 245 m | `ODF-PRD` p. 01 | `ODF-MDF` p. 01 | `PM-PRD-1-ODF-01` |
| `D-02` | `SW-ACPIO Gi0/1` ↔ core `Fa0/1` | fibra, 242 m | `ODF-ACO` p. 01 | `ODF-MDF` p. 02 | `PM-ACO-1-ODF-01` |
| `D-03` | `SW-CALID Gi0/1` ↔ core `Fa0/3` | fibra, 111 m | `ODF-CAL` p. 01 | `ODF-MDF` p. 03 | `PM-CAL-1-ODF-01` |
| `D-04` | `SW-EMPAQ Gi0/1` ↔ core `Fa0/4` | fibra, 117 m | `ODF-EMP` p. 01 | `ODF-MDF` p. 04 | `PM-EMP-1-ODF-01` |
| `D-05` | `SW-GUARD Gi0/1` ↔ core `Fa0/5` | fibra, 236 m | `ODF-GUA` p. 01 | `ODF-MDF` p. 05 | `PM-GUA-1-ODF-01` |
| `D-06` | `SW-GUARD Gi0/2` ↔ core `Fa0/6` | fibra, 80 m (**respaldo**) | `ODF-GUA` p. 02 | `ODF-MDF` p. 06 | `PM-GUA-1-ODF-02` |
| `D-07` | `SW-RECEP Gi0/1` ↔ core `Fa0/7` | fibra, 176 m | `ODF-REC` p. 01 | `ODF-MDF` p. 07 | `PM-REC-1-ODF-01` |
| `D-08` | `SW-BASCU Gi0/1` ↔ core `Fa0/8` | fibra, 165 m | `ODF-BAS` p. 01 | `ODF-MDF` p. 08 | `PM-BAS-1-ODF-01` |
| `D-09` | `SW-BASCU Gi0/2` ↔ core `Fa0/15` | fibra, 165 m (**respaldo**, nuevo AE2) | `ODF-BAS` p. 02 | `ODF-MDF` p. 09 | `PM-BAS-1-ODF-02` |
| `ISP-1` | `R1-EDGE Gi0/1` ↔ `ISP-A Fa0/0` | fibra de carrier | — (fuera del rack) | — | `PM-EDGE-1-WAN-01` |
| `ISP-2` | `R1-EDGE Gi0/2` ↔ `ISP-B Fa0/0` | fibra de carrier | — | — | `PM-EDGE-1-WAN-02` |

En los enlaces de fibra la etiqueta del rack lleva **el ducto y la longitud**, que es lo
primero que hay que saber de un enlace de campo cuando algo falla:

```
   ODF-MDF p. 05
   ┌────────────────────────────────────────┐
   ▌ PM-GUA-1-ODF-01                        │
   ▌ D-05 · 236 m · fibra OS2 12 hilos      │
   ▌ ↔ SW-GUARD Gi0/1                       │
   └────────────────────────────────────────┘
```

---

## 5. Qué se entrega y en qué formato

| Archivo | Qué es |
|---|---|
| `13_ETIQUETAS_IMPRIMIBLES.html` | 135 stickers listos para imprimir: 24 por hoja A4 (3 × 8), con la franja de color de la VLAN. Se abre en el navegador y se imprime con Ctrl+P a tamaño real. |
| `05_ETIQUETAS_AE2.csv` | las 135 filas con ambos extremos, para importar a la planilla o al sistema de gestión de activos |
| `03_MAPA_PUERTOS_AE2.csv` | los 135 puertos con las columnas `etiqueta_roseta_periscopio` y `puerto_patchera` agregadas |
| `configs/*.txt` | la etiqueta de la roseta está **en la `description` de cada puerto del switch**, así que `show interfaces description` devuelve la identificación del otro extremo del cable |

El sticker mide 25 × 18 mm y está pensado para papel adhesivo blanco mate: el mate importa
porque el brillante reflects la luz del fluorescente del IDF y después de un rato el código se
vuelve ilegible. La etiquetadora del proyecto (`MAT-ACC-003` en la planilla de AE1) es de
tecla, no de código de barras, así que el código está escrito en dos renglones: el grande
abajo del todo.

---

## 6. Procedimiento de aplicación

1. **Antes de cablear:** rotular las 135 tomas del lado terminal (una por jack). Rotular
   primero el lado que se ve desde el puesto evita tener que volver al escritorio del
   usuario para descubrir cuál era.
2. **Antes de patchear:** rotular los 135 puertos de las 10 patcheras, en orden correlativo,
   con el sticker de `13_ETIQUETAS_IMPRIMIBLES.html`.
3. **Al cablear:** seguir el orden de `03_MAPA_PUERTOS_AE2.csv` (por switch, y dentro del
   switch por bloques). Cada patch cord que se pone va de un número de patchera al mismo
   número de patchera.
4. **Al terminar:** el switch tiene que devolver la misma información. La verificación es
   `show interfaces description | include PM-` y tiene que dar 135 líneas, una por puerto.
5. **Los enlaces de red** se rotulan aparte, con el formato de la sección 4, después de
   cablear el backbone.

---

## 7. Notas de implementación

### Nota 1 — Las patcheras del proyecto vs. las de Packet Tracer

La planilla de materiales de AE1 (`MAT-PAT-001` y `MAT-PAT-002`) compró **8 patch panels**: 2
de 48 puertos (Administración y Producción) y 6 de 24 (los IDF). El material instalado real
tiene, por lo tanto, una sola patchera por edificio. En Packet Tracer, como los switches de 48
puertos no están disponibles, cada uno se modela con dos bancos de 24 y entonces hay dos
patcheras.

La diferencia es sólo de implementación, y la nomenclatura está hecha para cubrir las dos:

| Real (48p) | Packet Tracer (2 × 24p) | Etiqueta |
|---|---|---|
| `PP-ADM` con patch de 48 puertos | `PP-ADM-A` (001–024) + `PP-ADM-B` (001–024) | `PM-ADM-A-001-D` / `PM-ADM-B-001-V` |
| `PP-PRD` con patch de 48 puertos | `PP-PRD-A` (001–013) + `PP-PRD-B` (001–013) | `PM-PRD-A-001-D` / `PM-PRD-B-001-C` |

En la instalación real se documenta el patch de 48 puertos como **dos módulos de 24**, A y
B, con el sticker de cada módulo. Es la forma habitual de trabajar con patch panels de 48
puestos y evita tener que aprender una nomenclatura distinta para el laboratorio.

### Nota 2 — El color no reemplaza al código

En una red con 7 VLANs, un error de patcheo entre dos VLANs parecidas (por ejemplo, conectar
una toma de la VLAN 11 en un puerto de la 20) es el error más común y el más difícil de
encontrar después. Por eso la etiqueta lleva el código **y** el color: el técnico ve que el
cable es celeste y que el puerto es verde, y sabe que hay algo mal antes de probarlo.

### Nota 3 — Las 137 tomas contra los 135 equipos

La sección III-A del informe calcula 137 tomas físicas y dice que 135 se ponen en servicio. Las
2 tomas de diferencia son de voz en Administración y están rotuladas «libre» (sección 3). Las
patcheras, en cambio, se rotulan con la cantidad de puertos que se usan.

### Nota 4 — Etiquetado en Packet Tracer

En Packet Tracer las etiquetas no se dibujan: se ponen en dos lugares.

- **En el switch:** en la `description` de cada puerto, y el generador ya escribe la etiqueta
  ahí. `PM-ADM-A-001-D Puesto 1 - datos - PC-ADM-01` en `Fa0/1`.
- **En la topología:** se puede usar la anotación de Packet Tracer (la chincheta con el ícono
  de nota) sobre cada dispositivo, con el mismo código, para que al presentar se vea la
  identificación en pantalla. En la entrega conviene pegar la tabla de `13_ETIQUETAS_IMPRIMIBLES.html`
  como anexo, porque 135 anotaciones en la pantalla no se leen.
