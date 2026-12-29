# AE1 «Papel Misionero» — kit de topología y configuración para Cisco Packet Tracer

Generado para la Actividad de Evaluación 1 de **Redes de Datos** (Tecnicatura / Ingeniería en
Redes y Telecomunicaciones, Universidad de la Cuenca del Plata).

Este kit modela en Packet Tracer la red descrita en `../AE1_Redes_de_Datos.pdf`:
jerarquía MDF/IDF, 7 VLANs, 10 switches de acceso, 135 puertos activos y 8 enlaces de backbone.

> **Por dónde empezar:** `07_GUIA_ARMADO.md`. Son 43 pasos en 11 fases, y **cada paso tiene su
> verificación obligatoria antes de pasar al siguiente**. Después de armar, `04_PLAN_PRUEBAS.md`
> es la batería de pruebas de extremo a extremo.

---

## 0. Lo primero que tenés que saber

**El archivo `.pkt` no se puede generar por script.** Es un formato binario propietario y
comprimido (verificable con `xxd` sobre cualquier `.pkt`), sin importador de texto. Por eso el
kit te da todo lo demás y vos armás la topología en la interfaz: es la parte unavoidablemente
manual, pero con las tablas de este kit cada conexión es un número de puerto exacto, no una
búsqueda a ciegas de 135 cables.

**Tiempo estimado de armado: 2 h 30**, más 40 min de pruebas (ver la guía).

> **Atajo disponible, si querés automatizar el armado:** Packet Tracer 9 trae un módulo de
> *scripting* propio (Extensions → Scripting, JavaScript) cuya API documentada incluye
> `LogicalWorkspace.addDevice(tipo, modelo, x, y)` y `LogicalWorkspace.createLink(d1,p1,d2,p2,tipoDeCable)`.
> Se podría generar un script que arme los 155 cables solo. Está disponibles si lo querés, pero
> **no está probado**: requiere que vos ejecutes 3 pasos en la GUI (crear el módulo de script, pegar
> el código, tildar `PRIV_CHANGE_NETWORK`) y primero habría que validar la sintaxis con una sonda
> corta, porque la documentación de la API no expone cómo se accede a los enums desde JavaScript.

---

## 1. Contenido de la carpeta

| Archivo | Qué es | Origen |
|---|---|---|
| `07_GUIA_ARMADO.md` | **La guía principal**: 43 pasos en 11 fases para armar y configurar todo, con verificación obligatoria en cada paso. | escrito |
| `00_INVENTARIO.md` | Los equipos de red y los equipos finales, con modelo de Packet Tracer, nombre a asignar y posición sugerida. | generado |
| `01_CABLEADO.csv` | Las 155 conexiones, con origen, puerto, destino, puerto y medio. Es tu lista de trabajo. | generado |
| `02_PLAN_DATOS.md` | Direccionamiento: VLAN, subredes, gateways, DHCP, estáticos, rutas y puertos reales de cada equipo. | escrito |
| `03_MAPA_PUERTOS.csv` | Los 135 puertos de acceso: switch, puerto, VLAN, tipo, equipo, descripción, alimentación e IP. | generado |
| `04_PLAN_PRUEBAS.md` | Batería de pruebas de extremo a extremo, con el resultado que esperás en cada comando. | escrito |
| `05_DIAGRAMA_TOPOLOGIA.svg` / `.png` / `.pdf` | El diagrama de la topología. El SVG es el maestro (vectorial, editable). | generado |
| `05_DIAGRAMA_TOPOLOGIA.txt` | El mismo diagrama en texto plano, para consultar rápido o pegar en el informe. | escrito |
| `06_TABLA_PUERTOS.md` / `.html` / `.pdf` | La tabla de puertos completa, con subtotales, matriz de trunks y resumen que replica la Tabla VII del informe. El PDF son 6 páginas apaisadas con el texto seleccionable; el HTML es lo mismo para ver en el navegador. | generado |
| `configs/` | 15 configuraciones CLI (10 switches + router + firewall + 2 carriers) más las guías de endpoints y de telefonía. | generado / escrito |
| `tools/generar_kit.py` | El generador. Es la fuente de verdad: si cambiás un número, regenerá todo. | escrito |
| `tools/verificar.py` | Control de consistencia: cruza mapa de puertos, configuraciones y cableado. | escrito |
| `tools/pdf_min.py` | Generador de PDF mínimo que usa `generar_kit.py` (vectorial, sin dependencias). | escrito |
| `tools/render.sh` | Regenera el PNG y el PDF del diagrama desde el SVG. | escrito |

> Los archivos marcados **generado** los reescribe `tools/generar_kit.py`: no los edites a mano,
> se pisan en la próxima generación. Los marcados **escrito** son texto y se editan libremente.

---

## 2. Orden de trabajo

1. **Abrí Packet Tracer 9** y ubicá el MDF al centro-izquierda, los IDF a la derecha
   (las coordenadas sugeridas están en `00_INVENTARIO.md`; son una guía, el orden de cableado es
   el que importa).
2. **Montá el MDF** (7 cables, filas `NF-*` de `01_CABLEADO.csv`), **los carriers** (4 cables,
   filas `ISP-*`) y **los 8 IDF** (9 cables, filas `D-01` a `D-08` y `NF-00B`).
5. **Renombrá cada equipo** con el nombre de la columna *Nombre en PT* de `00_INVENTARIO.md`
   (Config → Global Settings → Display Name). Después de esto, las tablas de puertos y de
   cableado van a coincidir con lo que ves en pantalla.
6. **Cableá los 135 equipos finales** switch por switch, en el orden de `03_MAPA_PUERTOS.csv`
   (dentro de cada switch: primero las PC, después los teléfonos, luego impresoras, cámaras y AP).
7. **Pegá las configuraciones** en este orden: `SW-CORE-MDF.txt` → los 10 switches de acceso →
   `R1-EDGE.txt` → `ASA5505.txt` → los dos carriers.
8. **Configurá por GUI** servidores, cámaras, APs, impresoras y teléfonos, con
   `configs/ENDPOINTS.md` y `configs/CALL_AGENT.md`.
9. **Probá** con `04_PLAN_PRUEBAS.md`, incluida la prueba de corte del enlace a Guardias.
10. **Guardá** como `PapelMisionero.pkt` y dejá las capturas para el informe.

### Cómo pegar las configuraciones
En cada equipo: pestaña **CLI** → `enable` (pedir `enable secret`; la clave está al principio de
cada archivo) → copiá **desde la primera línea `enable secret` hasta `copy running-config
startup-config`** y pegá con Enter. Si tu Packet Tracer no acepta el pegado masivo, hacelo por
bloques (cada bloque termina en `!`).

Las configuraciones usan la forma abreviada de las interfaces, que es la que muestra Packet
Tracer en la pantalla: `Fa0/1` (FastEthernet), `Gi0/1` (GigabitEthernet) y `Gig0/0` (el ASA). El
CLI completo de IOS acepta las dos formas, así que no hay que cambiar nada.

---

## 3. Credenciales (solo para el laboratorio)

| Dato | Valor |
|---|---|
| Habilitación (`enable`) | `PapelMisionero2026` |
| Usuario SSH | `netadmin` / `N3t4dm1n` |
| Contraseña de consola y vty | `PapelMisionero2026` |

En los archivos, `enable secret` y `username ... secret` van como hash tipo 5 de Cisco, así que
el texto plano no queda expuesto en la configuración. **Son credenciales de laboratorio: no las
uses en ningún lado real.**

---

## 4. Decisiones de modelado en Packet Tracer (leé esto antes de preguntar)

### Nota 1 — Administración y Producción usan dos switches de 24p
El informe define un switch PoE+ de 48 puertos para Administración (18 PC + 20 teléfonos + 3
impresoras + 4 cámaras + 3 AP = 48 exactos) y otro de 48 para Producción (26 puertos). El
`Cisco 3560-24PS` de Packet Tracer tiene 24 puertos, así que el kit implementa cada uno con dos
bancos: `SW-ADM-A` + `SW-ADM-B` (24+24) y `SW-PROD-A` + `SW-PROD-B` (13+13), unidos por un
troncal interno en `Gi0/2`→`Gi0/1`. La lógica es idéntica y la suma de puertos se mantiene en 135.
**Si tu Packet Tracer tiene un modelo de 48p con PoE+** (por ejemplo `Cisco 3560-48PS`),
reemplazá los dos bancos por un solo switch: `Fa0/1..Fa0/24` de la A más `Fa0/1..Fa0/24` de la B
pasan a ser `Fa0/1..Fa0/48`, y el troncal interno desaparece. La configuración restante no cambia.

### Nota 2 — El backbone se modela con cobre, pero es fibra
En el PAPER el medio real de los 8 enlaces de backbone es **fibra óptica monomodo OS2 de 12
hilos en ducto subterráneo HDPE** (Tablas I, VI y X del informe). Packet Tracer sólo permite
instalar 1 o 2 módulos SFP de fibra por switch, así que con 8 enlaces saliendo del core es
imposible representarlos todos en fibra. Por eso:

- los cables de la tabla se conectan con **cobre directo**;
- la `description` de **cada interfaz de los dos extremos** declara el ducto, la longitud y el
  medio real (`BACKBONE D-01 -> SW-PROD (245 m) - fibra OS2 12 hilos en ducto HDPE`);
- `01_CABLEADO.csv` tiene dos columnas: `medio_en_packet_tracer` y `medio_real_instalado`.

El medio físico no cambia el comportamiento lógico: mismas VLANs, mismos trunks, mismo
Spanning Tree, mismo resultado en las pruebas. Para ver de verdad la fibra en Packet Tracer:
agregá el módulo **PT-SWITCH-NM-1F** desde *Physical → Modules* y usá un cable *Fiber* en los
enlaces que quieras ver en fibra (por ejemplo los dos de Guardias, que son los del diseño
redundante).

### Nota 3 — El "Servidor de VoIP" es el Call Agent
El informe proyecta una central Grandstream UCM6304. Packet Tracer no emula centralanas IP de
mercado, así que el **Call Agent** de la librería cumple ese rol: es quien registra los
teléfonos, asigna números y permite llamadas entre edificios. Queda documentado en
`configs/CALL_AGENT.md`, que incluye el paso a paso de la planilla de extensiones y qué hacer si
tu versión no trae Call Agent.

### Nota 4 — Cámaras, APs e impresoras con IP estática
El core entrega por DHCP sólo las VLANs 10, 11, 20 y 40 (datos y voz). Las 33 cámaras
(10.10.30.11–43), los 14 AP (10.10.50.11–24) y las 8 impresoras llevan IP estática, porque los
clientes DHCP de `PT-Camera` y `AccessPoint-PT` no son confiables. Las direcciones están en
`03_MAPA_PUERTOS.csv` y en `02_PLAN_DATOS.md`.

### Nota 5 — Las 137 tomas
La Sección III-A del informe calcula 137 tomas físicas (82 de voz/datos + 33 cámaras + 14 AP +
8 impresoras) y dice que 135 se pondrán en servicio. En el kit hay 135 puertos activos, uno por
equipo, y las 2 tomas de voz de reserva (Administración tiene 20 teléfonos para 18 PCs) figuran
en la tabla de puertos marcadas como `toma de voz instalada sin equipo (reserva)`: en
Packet Tracer no se cablean porque no hay equipo detrás. Si preferís verlas, liberá `Fa0/23` y
`Fa0/24` de `SW-ADM-B` y poné dos puertos de voz sin conectar.

### Nota 6 — Nombres de puerto
Si tu modelo de switch rotula los uplinks distinto de `Gi0/1` y `Gi0/2` (por ejemplo
`Fa0/23` y `Fa0/24`), reemplazá el prefijo en bloque dentro del archivo antes de pegarlo; está
avisado al principio de cada configuración.

---

## 5. Regenerar y verificar el kit

```bash
python3 tools/generar_kit.py   # CSVs, tablas, inventario, 15 configs, SVG y PDF de puertos
bash    tools/render.sh        # PNG y PDF del diagrama, a partir del SVG
python3 tools/verificar.py     # control de consistencia entre las tablas y las configs
```

No hace falta instalar nada: el PDF de la tabla de puertos lo escribe `tools/pdf_min.py`, que
genera el PDF a mano. Los convertidores HTML→PDF del sistema no respetan los anchos de columna y
las tablas quedaban ilegibles.

El generador se autovalida y falla si algo no cuadra: 135 puertos con 41 PC + 39 teléfonos +
8 impresoras + 33 cámaras + 14 AP; ningún switch por encima de 24 puertos; Administración = 48,
Producción = 26; 10 switches de acceso; ninguna interfaz definida dos veces en una misma
configuración; ninguna IP de gestión repetida.

Si cambiás la dotación de algún edificio en el diccionario `EDIFICIOS` (el modelo de datos del
informe), el mapa de puertos, los CSV, las configuraciones, las tablas y el diagrama se actualizan
juntos.

---

## 6. Si tenés que resumir en un párrafo

> La topología de Packet Tracer replica la arquitectura MDF/IDF del informe: un switch core L3
> en el Centro de Cómputo (Administración) con 7 VLANs 802.1Q y ruteo entre ellas, 10 switches
> de acceso PoE+ distribuidos en los 8 edificios, 8 enlaces de backbone con redundancia en un
> caso (Guardias de Seguridad), y 135 equipos finales cableados según el mapa de puertos, con
> verificación de trunks, DHCP, PoE, conmutación por RSTP y registro de extensiones IP.
