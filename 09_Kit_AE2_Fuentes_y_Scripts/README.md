# AE2 «Papel Misionero» — capa 2, redundancia y ruteo inter-VLAN

Kit completo de topología, configuración, etiquetado y pruebas para la **Actividad de Evaluación 2**
de **Redes de Datos** (Ingeniería en Sistemas, Universidad de la Cuenca del Plata).
Integrante: Lucio Amarilla.

Este kit **extiende** el de AE1: reutiliza la red física y la segmentación que ya estaban
resueltas, y le agrega lo que AE2 pide. Es **autocontenido** — se puede entregar solo.

> **Si sólo vas a leer un documento, leé `00_TUTORIAL_MAESTRO_AE2.md`.** Es autocontenido:
> los 13 pasos de armado, las 16 configuraciones de CLI embebidas, las 159 conexiones, las 6
> consignas y todos los comandos de verificación con la salida esperada. No necesitás abrir nada
> más para montar la topología.
>
> El resto de la carpeta es el respaldo: `14_ADAPTADOR_PT9.md` (qué modelos elegir de tu Packet
> Tracer), `10_CAMBIOS_vs_AE1.md` (qué cambió respecto de AE1), `09_GUIA_ARMADO_AE2.md` (la guía
> por fases), `07_STP_RSTP.md` (la redundancia en detalle) y `08_PLAN_PRUEBAS_AE2.md` (la
> batería de pruebas para entregar).

> **¿Vas a entregar o imprimir? usá `ENTREGABLES/`.** Son los mismos documentos convertidos a PDF,
> con el mismo estilo, en `00_INDICE.pdf` está el mapa de qué archivo resuelve qué consigna.
> El kit que está acá afuera es la fuente desde la que se genera, y se sigue editando en Markdown.

---

## 1. Las seis consignas y dónde está resuelto cada una

| Consigna | Qué se hizo | Dónde está |
|---|---|---|
| **1)** Desarrollar toda la topología en Packet Tracer, interconectando cada puesto con el dispositivo adecuado | 19 equipos de red y 137 equipos finales, 159 conexiones con puerto exacto. 1 puesto = 1 puerto = 1 patch cord | `09_GUIA_ARMADO_AE2.md`, `01_CABLEADO_AE2.csv`, `00_INVENTARIO_AE2.md` |
| **2)** Enlaces redundantes, físicos y con STP/RSTP | **4 enlaces de respaldo** (2 anillos in-rack + 2 pares de fibra por traza separada), `rapid-pvst` en los 11 switches, raíz en el core, costos 40000, y una medición comparada STP contra RSTP | `07_STP_RSTP.md`, `06_MATRIZ_TRUNKS_AE2.csv`, `11_DELTA_SGTE_D09.md` |
| **3)** Etiquetar los puestos en el lado terminal y en la patchera | nomenclatura con el mismo código en los 3 puntos, 135 stickers de roseta/periscopio y 135 de patchera, color por VLAN, hoja imprimible | `04_ETIQUETADO.md`, `05_ETIQUETAS_AE2.csv`, `13_ETIQUETAS_IMPRIMIBLES.html`, `configs/PATCHERAS.md` |
| **4)** Configurar los dispositivos de capa 2 con sus VLANs | 7 VLANs 802.1Q + la 999 de nativo, declaradas en los 11 switches, cada uno con las suyas | `06_TABLA_PUERTOS_AE2.md`, `configs/SW-*.txt` |
| **5)** Configurar cada interfaz como acceso o trunk | 138 puertos de acceso y 15 troncales, uno por uno, con su lista de VLANs | `06_MATRIZ_TRUNKS_AE2.csv`, `08_PLAN_PRUEBAS_AE2.md` (paso 3) |
| **6)** Agregar un router con subinterfaces para la interconexión inter-VLAN | **`R1-INTERVLAN`** (2911) con 7 subinterfaz `encapsulation dot1Q`, gateway y servidor DHCP de la planta. El core pasa a L2 puro | `configs/R1-INTERVLAN.txt`, `02_PLAN_DATOS_AE2.md` §2, `08_PLAN_PRUEBAS_AE2.md` (paso 4) |

---

## 2. Lo que cambió respecto de AE1

Tres cambios de fondo, y nada más:

| | AE1 | AE2 |
|---|---|---|
| **Ruteo inter-VLAN** | switch core con SVI + `ip routing` | router `R1-INTERVLAN` con 7 subinterfaz 802.1Q |
| **Redundancia** | 1 enlace de respaldo (Guardias) | **4**: 2 anillos in-rack + 2 pares de fibra por traza separada |
| **Etiquetado** | sólo `description` en los puertos | 135 etiquetas de terminal + 135 de patchera, con color por VLAN |

**Ningún equipo final cambia de IP, de VLAN ni de gateway.** El valor del gateway es el mismo
(`10.10.X.1`); lo que cambia es el equipo que lo tiene. Sólo se renumeran tres direcciones de
infraestructura, y el detalle está en `10_CAMBIOS_vs_AE1.md` §3.

---

## 3. Contenido de la carpeta

### Documentos

| Archivo | Qué es |
|---|---|
| `00_TUTORIAL_MAESTRO_AE2.md` | **el tutorial único**: los 13 pasos de armado de cero a prueba, con las 16 configuraciones embebidas, las 159 conexiones y los comandos de verificación. Alcanza por sí solo |
| `10_CAMBIOS_vs_AE1.md` | **leélo primero**: qué cambia, por qué, y los 4 errores que hay que evitar al montar |
| `09_GUIA_ARMADO_AE2.md` | la guía principal: 10 fases con verificación obligatoria en cada paso |
| `08_PLAN_PRUEBAS_AE2.md` | 10 bloques de prueba en el orden de las consignas, con la salida esperada |
| `02_PLAN_DATOS_AE2.md` | VLANs, subreds, gateways en subinterfaz, DHCP, tabla de rutas y NAT |
| `07_STP_RSTP.md` | los 4 enlaces de respaldo, la raíz, los costos, los roles esperados y la medición STP contra RSTP |
| `04_ETIQUETADO.md` | la nomenclatura de etiquetas, los colores por VLAN y el procedimiento de aplicación |
| `11_DELTA_SGTE_D09.md` | el ducto nuevo de Básculas y el delta exacto de la planilla de materiales |
| `00_INVENTARIO_AE2.md` | los 19 equipos de red, los modelos de Packet Tracer y el orden de armado |
| `06_TABLA_PUERTOS_AE2.md` / `.html` / `.pdf` | la tabla de los 135 puertos con VLAN, tipo, equipo, patchera y rol de Spanning Tree |
| `12_DIAGRAMA_TOPOLOGIA_AE2.svg` / `.txt` / `.png` / `.pdf` | el diagrama de la topología. El SVG es el maestro |
| `13_ETIQUETAS_IMPRIMIBLES.html` | 135 stickers listos para imprimir, 24 por hoja A4 |
| | el tutorial maestro los embebe: las 16 configs se leen del disco, así que no pueden quedar viejas |
| `14_ADAPTADOR_PT9.md` | **para tu versión de Packet Tracer**: los modelos que hay que elegir de la paleta, cómo leer los nombres de puerto en 2 minutos, el procedimiento de adaptación y dos correcciones al kit |

### Tablas para trabajar

| Archivo | Contenido |
|---|---|
| `01_CABLEADO_AE2.csv` | las **159** conexiones con origen, puerto, destino, puerto, medio en Packet Tracer, medio real y distancia |
| `03_MAPA_PUERTOS_AE2.csv` | los **135** puertos con VLAN, tipo, equipo, etiqueta de roseta, patchera, alimentación e IP |
| `05_ETIQUETAS_AE2.csv` | las **135** etiquetas con los dos extremos, la patchera, el color y el color de VLAN |
| `06_MATRIZ_TRUNKS_AE2.csv` | los **153** puertos de red y de acceso con su modo, VLANs, ducto y rol de STP |

### Configuraciones (`configs/`)

| Archivo | Equipo | Cambió en AE2 |
|---|---|---|
| `R1-INTERVLAN.txt` | router de interconexión (2911) | **nuevo** |
| `SW-CORE-MDF.txt` | switch core | **sí**: L2 puro, trunk al router, 3 uplinks, `default-gateway` |
| `SW-ADM-A.txt` `SW-ADM-B.txt` | banco 1 y 2 de Administración | `SW-ADM-B` **sí**: uplink de respaldo |
| `SW-PROD-A.txt` `SW-PROD-B.txt` | banco 1 y 2 de Producción | `SW-PROD-B` **sí**: uplink de respaldo |
| `SW-ACPIO.txt` `SW-CALID.txt` `SW-EMPAQ.txt` | IDF | `default-gateway` y etiquetas |
| `SW-GUARD.txt` `SW-RECEP.txt` `SW-BASCU.txt` | IDF | `SW-GUARD` y `SW-BASCU`: uplink de respaldo |
| `ASA5505.txt` | firewall perimetral | **sí**: el `inside` pasa a `172.16.0.2` |
| `R1-EDGE.txt` `ISP-A.txt` `ISP-B.txt` | borde | **sin cambios** |
| `ENDPOINTS.md` | las 135 PC, teléfonos, cámaras, AP e impresoras | gateway = router |
| `CALL_AGENT.md` | la central IP emulada | el pool DHCP lo manda el router |
| `PATCHERAS.md` | **nuevo**: la vista de rack de las 10 patcheras | — |

### Herramientas (`tools/`)

| Archivo | Qué hace |
|---|---|
| `generar_kit_ae2.py` | genera todos los CSV, las tablas, el inventario, las 16 configuraciones, la hoja de etiquetas y el SVG. **Se autovalida y falla si algo no cuadra.** |
| `verificar_ae2.py` | cruza mapa de puertos, configuraciones, cableado, etiquetas y trunks, y verifica las 6 consignas |
| `entregables.py` | arma la carpeta `ENTREGABLES/`: pasa los 13 `.md`, los 19 `.txt` de `configs/`, los 4 CSV, el diagrama y la hoja de etiquetas a **PDF**, y rehace el índice. Usa `pandoc` + el Chromium del sistema |
| `entregables.css` | el estilo de impresión de los PDF de entrega: el mismo azul `#0b6ea8`, las tablas con cabecera azul y filas alternas, DejaVu Sans y DejaVu Sans Mono |
| `pdf_min.py` | generador de PDF propio, sin dependencias |
| `render.sh` | regenera el PNG y el PDF del diagrama a partir del SVG |

### La carpeta de entrega (`ENTREGABLES/`)

`ENTREGABLES/` es la versión para entregar o imprimir: **sólo PDF, HTML y CSV**, con el
mismo estilo de la resolución y las referencias entre archivos ya reescritas para que
apunten a los PDF de la carpeta. Arranca por `ENTREGABLES/00_INDICE.pdf`: tiene la
portada, las seis consignas con el archivo que resuelve cada una, los números de control
y el detalle de los 44 archivos con su cantidad de páginas.

| Subcarpeta | Qué lleva |
|---|---|
| `documentos/` | los 12 documentos en PDF (vertical; a A4 apaisado los que tienen tablas de 7 columnas o más) |
| `configuraciones/` | un PDF por equipo con la ficha del equipo y la configuración textual intacta, más `00_CONFIGURACIONES_COMPLETAS.pdf` con las 16 de red encadenadas |
| `tablas/` | los 4 CSV originales y su versión PDF en A4 apaisado, con los anchos de columna repartidos |
| `diagramas/` | `12_DIAGRAMA_TOPOLOGIA_AE2.pdf` |
| `etiquetas/` | `13_ETIQUETAS_IMPRIMIBLES.html` (para verlas) y `.pdf` (para imprimir, 24 stickers por hoja A4) |

---

## 4. Cómo se usa

### Antes de cualquiera de las dos: chequeá tu versión

Leé `14_ADAPTADOR_PT9.md` §3 y hacé el `show ip interface brief` en un switch y un router de
prueba. Son dos minutos y evitan el único error que rompe el kit: elegir un modelo de switch que
no tenga los 2 puertos gigabit, o que no tenga PoE.

### Si ya tenés la topología de AE1 armada

1. **File → Open** el `.pkt` de AE1, **Save As** `PapelMisionero_AE2.pkt`.
2. Agregá el `R1-INTERVLAN` (2911) en el rack del MDF.
3. Cableá 5 enlaces nuevos: `NF-01` (core `Gi0/2` ↔ router `Gi0/0`), `NF-01B` (router `Gi0/1` ↔
   ASA `Gig0/1`), `NF-03` (`SW-ADM-B Gi0/2` ↔ core `Fa0/13`), `NF-04` (`SW-PROD-B Gi0/2` ↔ core
   `Fa0/14`) y `D-09-R` (`SW-BASCU Gi0/2` ↔ core `Fa0/15`).
4. **Desconectá** el cable del core `Fa0/9` al ASA.
5. Pegá `configs/R1-INTERVLAN.txt`, después `configs/SW-CORE-MDF.txt`, después los 10 switches de
   acceso, después `configs/ASA5505.txt`.
6. Etiquetá (Fase 8) y probá (Fase 9).

**30 minutos de cambios sobre la AE1, más el etiquetado y las pruebas.**

### Si arrancás de cero

Seguí `09_GUIA_ARMADO_AE2.md` de arriba abajo. **3 h 15** de armado, 45 min de etiquetado, 1 h
de pruebas.

### Regenerar el kit

```bash
python3 tools/generar_kit_ae2.py   # CSVs, tablas, inventario, 16 configs, etiquetas, SVG y PDF
bash    tools/render.sh            # PNG y PDF del diagrama, a partir del SVG
python3 tools/verificar_ae2.py     # control de consistencia en las 6 consignas
python3 tools/entregables.py       # arma ENTREGABLES/ (los PDF de entrega y el índice)
python3 tools/entregables.py --indice   # sólo rehace 00_INDICE.pdf
```

No hay que instalar nada. `generar_kit_ae2.py` es la fuente de verdad: si cambia un número, se
regenera todo y los archivos no quedan desincronizados. `entregables.py` es el que arma
`ENTREGABLES/` a partir de esos archivos, y no al revés: **si tocás un `.md` o un `.txt`,
volvé a correrlo** para que los PDF de entrega queden al día.

### Cómo pegar las configuraciones

En cada equipo: **CLI** → `enable` (pede `enable secret`: `PapelMisionero2026`) → copiá desde
la primera línea `enable secret` hasta `copy running-config startup-config` y pegá con Enter. Si
tu Packet Tracer no acepta el pegado masivo, hacelo por bloques: cada bloque termina en `!`.

Los archivos usan la forma abreviada de las interfaces (`Fa0/x`, `Gi0/x`, `Gig0/x`), que es la
que muestra Packet Tracer en pantalla. El IOS acepta las dos formas.

---

## 5. Credenciales (sólo para el laboratorio)

| Dato | Valor |
|---|---|
| Habilitación (`enable`) | `PapelMisionero2026` |
| Usuario SSH | `netadmin` / `N3t4dm1n` |
| Contraseña de consola y vty | `PapelMisionero2026` |

En los archivos, `enable secret` y `username ... secret` van como hash tipo 5 de Cisco, así que
el texto plano no queda expuesto. **Son credenciales de laboratorio: no las uses en ningún lado
real.**

---

## 6. Notas de modelado en Packet Tracer

### Nota 1 — Administración y Producción usan dos bancos de 24

La planilla de AE1 asigna un switch PoE+ de 48 puertos a Administración (18 PC + 20 teléfonos + 3
impresoras + 4 cámaras + 3 AP = 48 exactos) y otro a Producción (26 puertos). El
`Cisco 3560-24PS` de Packet Tracer tiene 24, así que el kit implementa cada uno con dos bancos:
`SW-ADM-A` + `SW-ADM-B` (24+24) y `SW-PROD-A` + `SW-PROD-B` (13+13), unidos por un troncal
interno en `Gi0/2`→`Gi0/1`. La lógica es idéntica y la suma de puertos se mantiene en 135.

**En Packet Tracer 9.0.0 no hay ningún switch de 48 puertos.** El catálogo oficial ofrece
`2960-24TT`, `2950-24`, `2950T-24`, `3560-24PS`, `3650-24PS`, `Switch-PT`, `IE2000`, `IE-3400` e
`IE-9320`, y ninguno tiene 48 puertos. Los dos bancos, entonces, no son un rodeo por limitación:
son la única forma de representar el switch de 48 del proyecto dentro de la herramienta.

Lo único que se pierde es que el uplink del banco B queda justificado por la consigna 2 y no
por la herramienta: es el enlace del **anillo 1** (`NF-03`), y se defiende como redundancia de
equipo dentro del rack del MDF, igual que el `NF-04` de Producción. En la instalación real se
cablean igual, contra un solo switch de 48 puertos.

### Nota 2 — El backbone se modela con cobre, pero es fibra

En el PAPER el medio real de los 9 enlaces de backbone es **fibra óptica monomodo OS2 de 12
hilos en ducto subterráneo HDPE** (Tablas I, VI y X de AE1). Packet Tracer sólo permite instalar
1 o 2 módulos SFP de fibra por switch, así que con 9 enlaces saliendo del core es imposible
representarlos todos en fibra. Por eso:

- los cables de la tabla se conectan con **cobre directo**;
- la `description` de **cada interfaz de los dos extremos** declara el ducto, la longitud y el
  medio real (`BACKBONE D-09 -> SW-BAS (165 m) - fibra OS2 12 hilos en ducto HDPE`);
- `01_CABLEADO_AE2.csv` tiene dos columnas: `medio_en_packet_tracer` y `medio_real_instalado`.

Para ver de verdad la fibra hay dos caminos, y **ninguno es el que se lee primero en la
paleta**: el `3560-24PS` del kit *no admite módulos agregables* y el módulo `PT-SWITCH-NM-1F`
que se mencionaba en versiones anteriores de este kit no existe en Packet Tracer. Los caminos
correctos, con los nombres exactos de la paleta:

| Camino | Modelo | Módulo | Dónde |
|---|---|---|---|
| **recomendado** | `3650-24PS` en lugar de `3560-24PS` | `GLC-LH-SMD` (SFP 1000BASE-LX/LH, óptico) | *Physical → Modules* |
| alterno | `Switch-PT` | `PT-SWITCH-NM-1FGE` (o `-1FFE` a FastEthernet) | *Physical → Modules* |

Después se usa un cable **Fiber** entre esos puertos. Los dos pares con traza separada
(`D-05`/`D-06` y `D-08`/`D-09`) son los más claros para la demostración. El detalle completo,
incluido el cambio de nombre de puertos del `3650-24PS`, está en `14_ADAPTADOR_PT9.md`.

> Atención: el `3650-24PS` numera sus uplinks distinto (`GigabitEthernet1/0/1` en vez de `Gi0/1`).
> Si elegís ese camino, tenés que adaptar los archivos de configuración con el procedimiento de
> la sección 5 de `14_ADAPTADOR_PT9.md`.

### Nota 3 — El "servidor de VoIP" es el Call Agent

El informe proyecta una central Grandstream UCM6304. Packet Tracer no emula centralanas IP de
mercado, así que el **Call Agent** de la librería cumple ese rol: es quien registra los
teléfonos, asigna números y permite llamadas entre edificios. Queda documentado en
`configs/CALL_AGENT.md`.

### Nota 4 — Cámaras, APs e impresoras con IP estática

El router entrega por DHCP sólo las VLANs 10, 11, 20 y 40 (datos y voz). Las 33 cámaras
(10.10.30.11–43), los 14 AP (10.10.50.11–24) y las 8 impresoras llevan IP estática, porque los
clientes DHCP de `PT-Camera` y `AccessPoint-PT` no son confiables.

### Nota 5 — El archivo `.pkt` no se puede generar por script

Es un formato binario propietario y comprimido, sin importador de texto. Por eso el kit te da
todo lo demás y vos armás la topología en la interfaz: es la parte manual, pero con estas tablas
cada conexión es un número de puerto exacto, no una búsqueda a ciegas entre 159 cables.

### Nota 6 — Nombres de puerto

Con los modelos que usa el kit (`3560-24PS` y `2911`) en Packet Tracer 9.0.0, **no hay que
adaptar nada**: los archivos usan los nombres de puerto que muestra la herramienta. Si elegís
otro modelo, el procedimiento está en `14_ADAPTADOR_PT9.md` §5, y cada configuración lo avisa
también al principio.

---

## 7. Si tenés que resumir en un párrafo

> AE2 reutiliza íntegramente la topología física y la segmentación de AE1 — 11 switches, 135
> puestos de trabajo, 7 VLANs, 8 edificios — y agrega tres cosas. Primero, mueve el ruteo entre
> VLANs desde el switch core a un router nuevo, el `R1-INTERVLAN`, que entra al core con un solo
> trunk y crea una subinterfaz 802.1Q por VLAN: el core queda como conmutador de capa 2 puro y
> los 135 equipos finales no cambian ni una dirección. Segundo, amplía la tolerancia a fallos de
> un enlace de respaldo a cuatro — dos anillos dentro del rack del MDF y un segundo ducto de
> fibra para Básculas por traza separada —, y configura RSTP con la raíz en el core y costos
> 40000 en los enlaces de respaldo, que quedan bloqueados y conmutan solos si se corta el
> principal. Y tercero, implementa el etiquetado con una nomenclatura que repite el mismo código
> en los tres puntos de cada interconexión: la roseta o el periscopio del puesto, el puerto de la
> patchera y la descripción del puerto del switch, con un color por VLAN.

---

## 8. Números de control

Si algo no cuadra con estas cifras, el kit está mal regenerado:

| Concepto | Cantidad |
|---|---|
| Equipos de red | 19 (4 routers + 1 firewall + 11 switches + 2 servidores + 1 Call Agent) |
| Equipos finales | 137 (135 activos + 2 hosts de Internet) |
| Puertos de acceso de trabajo | 135 (41 PC + 39 teléfonos + 8 impresoras + 33 cámaras + 14 AP) |
| Patcheras de cobre | 10 |
| Tomas físicas | 137 (135 en servicio + 2 de voz de reserva en Administración) |
| Troncales | 15 (12 uplinks al core + 2 internos + 1 al router) |
| Puertos de acceso a red | 138 (135 puestos + 3 servidores) |
| Conexiones | 159 (24 de red + 135 de equipo final) |
| Ductos de fibra de campo | 9 (8 de AE1 + el D-09 de AE2) |
| Enlaces de respaldo | 4 |
| VLANs de datos | 7 (+ la 999 de nativo) |
| Subinterfaz `dot1Q` del router | 7 |
| Pools de DHCP | 4 |
| Redes privadas RFC 1918 de infraestructura | 2 (`172.16.0.0/30` y `172.16.1.0/30`) |
