---
title: "Informe Técnico y de Diseño (As-Built)"
subtitle: "Red de Datos y Cableado Estructurado — Proyecto «Papel Misionero» · Actividad de Evaluación 2"
author: "Lucio Amarilla"
date: "7 de octubre de 2026"
---

# Control de versiones

| Versión | Estado | Fecha | Autor | Alcance |
|---|---|---|---|---|
| 1.0 | Aprobado | 7 de octubre de 2026 | Lucio Amarilla | Documento inicial de entrega |

| Dato | Valor |
|---|---|
| Cliente / organismo | Papel Misionero — Centro de Cómputo y planta industrial |
| Materia | Redes de Datos — Ingeniería en Sistemas |
| Herramienta de modelado | Cisco Packet Tracer 9.x |
| Fuente técnica | Las 16 configuraciones de `04_Configuraciones/` de esta entrega |

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

[[INDICE]]

# Introducción y alcance técnico

## Objeto del documento

Este Informe Técnico y de Diseño (As-Built) documenta la red de datos y el cableado estructurado del proyecto «Papel Misionero» **tal como quedó diseñada y configurada**. Es la fuente técnica de la entrega: los demás documentos de este paquete (Informe Ejecutivo, Manual de Operación e Informe Académico) derivan de las tablas, diagramas y configuraciones que se registran acá.

## Alcance de la documentación

El documento cubre:

- la arquitectura física y lógica de la red (topología, redundancia, segmentación en VLANs);
- el inventario de hardware y el mapeo de puertos, switch por switch;
- el direccionamiento IP completo y el plan DHCP;
- la configuración íntegra de los 16 equipos de red;
- la seguridad perimetral y el enrutamiento, incluida la salida dual-carrier;
- los hallazgos detectados en las configuraciones originales y las correcciones aplicadas.

## Fuente de verdad de las configuraciones

Las configuraciones que aparecen en la sección [Configuración de los equipos](#configuración-de-los-equipos) y en la carpeta `04_Configuraciones/` de esta entrega corresponden a la **versión de entrega del proyecto: sin credenciales, con acceso vty sin autenticación (`no login`)**. Durante la revisión de las configuraciones originales se detectaron tres inconsistencias, que quedan registradas y corregidas en la sección [Hallazgos e inconsistencias](#hallazgos-e-inconsistencias-detectadas):

1. `R1-INTERVLAN`: `line vty 0 4` con `login` → corregido a `no login`.
2. `SW-CORE-MDF`: `line vty 0 4` con `login` → corregido a `no login`.
3. `R1-EDGE`: faltaba el `ip nat inside source list RED-LOCAL interface GigabitEthernet0/1 overload` → agregado para completar el NAT dual-carrier.

> **Nota sobre credenciales.** Este paquete entrega las configuraciones en su variante sin credenciales, por criterio del proyecto. Las tablas, VLANs, direcciones y rutas son idénticas en cualquier variante; lo único que cambia es el bloque `line vty` y la existencia de `enable secret`/`username`.

## Aclaración de alcance: Packet Tracer y dispositivos físicos

**El caso se modela y verifica en Cisco Packet Tracer, pero la configuración final se aplica sobre los dispositivos físicos definidos al inicio del proyecto.** Los running-config documentados acá están pensados para ser pegados, sin tipear nada, sobre los equipos reales de la planta (routers, switches y firewall de la instalación). Las sustituciones propias del simulador (ASA5505 modelado con un router 2811 IOS, central telefónica UCM6304 emulada por un servidor, switch de 48 puertos modelado por dos bancos de 24) se detallan en la sección [Inventario de hardware](#inventario-de-hardware) y no alteran el direccionamiento ni la lógica de la red física.

# Arquitectura lógica y física

## Diagrama general de la topología

![Figura 1. Topología general de la red «Papel Misionero»: centro de cómputo en el MDF, ocho IDF en planta y doble acometida de carriers. Fuente: `12_DIAGRAMA_TOPOLOGIA_AE2.svg` (vectorial, re-render a 300 dpi).](fig/topologia.png)

La red tiene cuatro planos claramente separados:

- **Plano de acceso**: 10 switches de acceso (11 contando el core) con 135 puertos de terminales, segmentados en 7 VLANs.
- **Plano de distribución/core**: `SW-CORE-MDF` (3560, L2 puro) concentra los backbones de fibra OS2 de los ocho IDF y el router de interconexión.
- **Plano de inter-VLAN**: `R1-INTERVLAN` (2911, router-on-a-stick con 7 subinterfaz 802.1Q) es el gateway de las 7 VLANs y servidor DHCP.
- **Plano de borde**: `ASA-MDF` (firewall perimetral) y `R1-EDGE` (NAT, publicación de servicios y doble acometida a `ISP-A`/`ISP-B`).

## Redundancia física: anillos RSTP y enlaces de respaldo

La red monta **dos anillos y dos pares de enlaces paralelos**, todos bloqueados por RSTP (Rapid-PVST) en estado *alternate* hasta que hace falta:

| # | Etiqueta | Enlace | Medio y largo | Traza |
|---|---|---|---|---|
| 1 | `D-06` | `SW-GUARD Gi0/2` ↔ `SW-CORE-MDF Fa0/6` | fibra OS2 12 hilos, 80 m | separada del D-05 |
| 2 | `D-09` | `SW-BASCU Gi0/2` ↔ `SW-CORE-MDF Fa0/15` | fibra OS2 12 hilos, 165 m | separada del D-08 |
| 3 | `NF-03` | `SW-ADM-B Gi0/2` ↔ `SW-CORE-MDF Fa0/13` | cobre UTP Cat6A, in-rack | anillo 1 del MDF |
| 4 | `NF-04` | `SW-PROD-B Gi0/2` ↔ `SW-CORE-MDF Fa0/14` | cobre UTP Cat6A, in-rack | anillo 2 del MDF |

```text
   ANILLO 1 (Administración)              ANILLO 2 (Producción)

   SW-CORE ◄──Gi0/1──► SW-ADM-A           SW-CORE ◄──Fa0/2──► SW-PROD-A
      ▲                    │                 ▲                    │
      │ Fa0/13             │ Gi0/2           │ Fa0/14             │ Gi0/2
      └──── bloqueado ◄──── SW-ADM-B         └──── bloqueado ◄──── SW-PROD-B

   PAR 1 (Guardias)                        PAR 2 (Básculas)
   SW-CORE Fa0/5 ◄── D-05 236 m ──► SW-GUARD Gi0/1 (principal)
   SW-CORE Fa0/6 ◄── D-06  80 m ──► SW-GUARD Gi0/2 (bloqueado)
   SW-CORE Fa0/8 ◄── D-08 165 m ──► SW-BASCU Gi0/1 (principal)
   SW-CORE Fa0/15 ◄─ D-09 165 m ──► SW-BASCU Gi0/2 (bloqueado)
```

### Raíz, costos y roles

- **Raíz**: `SW-CORE-MDF` declara `spanning-tree vlan 10-99 priority 4096`; todos los uplinks de acceso son *root port* directo y los únicos *alternate* son los cuatro enlaces de respaldo.
- **Costos**: los enlaces de respaldo llevan `spanning-tree cost 40000` en **ambos extremos** (el default de 1 Gb es 20000). Con costos iguales, STP decidiría por desempate de bridge/port ID (dependiente de MACs, impredecible); con costos distintos la elección es determinística.
- **Puertos de acceso**: los 135 puertos de terminales llevan `portfast` + `bpduguard` (paso a forwarding inmediato, y bloqueo si se enchufa un switch donde va un equipo final).

| Switch | Puerto | Extremo | Rol RSTP esperado |
|---|---|---|---|
| `SW-CORE-MDF` | `Gi0/1`, `Fa0/13`, `Fa0/14`, `Fa0/15`, `Fa0/6` | respaldos y anillos | designated forwarding (es la raíz) |
| `SW-ADM-A` | `Gi0/1` | core `Gi0/1` | root port |
| `SW-ADM-B` | `Gi0/1` | `SW-ADM-A Gi0/2` | root port (vía ADM-A: costo 40000 contra 80000 del directo) |
| `SW-ADM-B` | `Gi0/2` | core `Fa0/13` | **alternate / blocking** (costo 40000) |
| `SW-PROD-B` | `Gi0/2` | core `Fa0/14` | **alternate / blocking** (costo 40000) |
| `SW-GUARD` | `Gi0/2` | core `Fa0/6` | **alternate / blocking** (costo 40000) |
| `SW-BASCU` | `Gi0/2` | core `Fa0/15` | **alternate / blocking** (costo 40000) |
| los otros IDF | `Gi0/1` | su puerto del core | root port (un solo camino) |

Comportamiento ante cortes (convergencia RSTP de 2 a 6 s, servicio sin caída):

| Se corta | Consecuencia |
|---|---|
| `D-05` o `D-08` (principal de campo) | RSTP desbloquea el respaldo (`Gi0/2`), el tráfico pasa por `D-06` / `D-09` |
| `Fa0/13` / `Fa0/14` (anillo del MDF) | nada: ya estaba bloqueado |
| `Gi0/1` core ↔ `SW-ADM-A` | RSTP desbloquea `SW-ADM-B Gi0/2` hacia `Fa0/13` |
| enlace core ↔ `R1-INTERVLAN` | **sin redundancia**: cae el ruteo inter-VLAN (ver nota) |

> **Límite declarado del diseño.** El enlace core ↔ `R1-INTERVLAN` no tiene respaldo; el core tiene `Fa0/9` libre y el router `Gi0/2` libre, y ahí cabría un segundo enlace con STP bloqueándolo. Lo que no resuelve ningún protocolo de capa 3 (HSRP/VRRP) es la falla simultánea de los dos equipos: haría falta un segundo router, fuera del alcance.

El segundo bloque de redundancia es la **salida dual-carrier** (ver [Enrutamiento y salida dual-carrier](#enrutamiento-y-salida-dual-carrier)): dos rutas por defecto, la principal con distancia administrativa 1 y la de respaldo con 20, y NAT overload declarado sobre las dos interfaces de carrier.

## Enlaces punto a punto y direccionamiento de enlaces

| Enlace | Extremo A | Extremo B | Subred |
|---|---|---|---|
| core ↔ router inter-VLAN | `SW-CORE-MDF Gi0/2` (trunk, 7 VLANs) | `R1-INTERVLAN Gi0/0` | sin IP (trunk 802.1Q) |
| router inter-VLAN ↔ firewall | `R1-INTERVLAN Gi0/1` = 172.16.0.1/30 | `ASA-MDF Fa0/1` (inside) = 172.16.0.2/30 | 172.16.0.0/30 |
| firewall ↔ router de borde | `ASA-MDF Fa0/0` (outside) = 172.16.1.1/30 | `R1-EDGE Gi0/0` = 172.16.1.2/30 | 172.16.1.0/30 |
| router de borde ↔ carrier A | `R1-EDGE Gi0/1` = 203.0.113.2/29 | `ISP-A Fa0/0` = 203.0.113.1/29 | 203.0.113.0/29 |
| router de borde ↔ carrier B | `R1-EDGE Gi0/2` = 198.51.100.2/29 | `ISP-B Fa0/0` = 198.51.100.1/29 | 198.51.100.0/29 |
| carrier A ↔ host de prueba | `ISP-A Fa0/1` = 192.168.101.1/24 | `PC-ISP-A` = 192.168.101.10/24 | 192.168.101.0/24 |
| carrier B ↔ host de prueba | `ISP-B Fa0/1` = 192.168.102.1/24 | `PC-ISP-B` = 192.168.102.10/24 | 192.168.102.0/24 |

Los rangos `203.0.113.0/29` y `198.51.100.0/29` son bloques de documentación de la RFC 5737: no se rutean en Internet, por lo que el laboratorio es seguro y a la vez realista.

## Segmentación en VLANs

| VLAN | Nombre | Subred | Uso principal |
|---|---|---|---|
| 10 | Datos / Administración | 10.10.10.0/24 | exclusiva de Administración (18 PC y 3 impresoras; los teléfonos del área van en la 40) |
| 11 | Datos generales | 10.10.11.0/24 | PC e impresoras de los 6 IDF remotos |
| 20 | Producción | 10.10.20.0/24 | solo los dos bancos de Producción |
| 30 | CCTV | 10.10.30.0/24 | las 33 cámaras IP, direcciones estáticas |
| 40 | VoIP | 10.10.40.0/24 | 39 teléfonos IP + central emulada |
| 50 | Wi-Fi | 10.10.50.0/24 | los 14 AP, direcciones estáticas |
| 99 | Gestión | 10.10.99.0/24 | servidores, SVI de los switches, administración |
| 999 | native de trunks | — | no transporta tráfico, es el VLAN nativo |

Criterios de consistencia que sostienen las tablas de este documento:

- la VLAN 10 es exclusiva de Administración; los IDF remotos usan la 11 (por eso `SW-ADM-A`/`SW-ADM-B` trunkean 10, 30, 40, 50 y 99, **sin** la 11);
- la 30 (CCTV) está trunkeada en los 10 switches: hay cámaras en los 7 IDF y en Administración;
- la 40 (voz) está en todos los switches vía `switchport voice vlan 40` sobre los puertos de datos;
- el trunk `SW-CORE-MDF Gi0/2 → R1-INTERVLAN Gi0/0` es el **único** que lleva las 7 VLANs: es el que habilita al router como gateway de todas.

# Inventario de hardware

## Equipos de red

| # | Equipo | Modelo (entrega) | Cant. | Rol | Config |
|---|---|---|---|---|---|
| 1 | `ISP-A` | Router 2811 | 1 | carrier ISP-A (modelado) | `ISP-A.txt` |
| 2 | `ISP-B` | Router 2811 | 1 | carrier ISP-B (modelado) | `ISP-B.txt` |
| 3 | `R1-EDGE` | Router 2911 | 1 | borde + NAT + publicación | `R1-EDGE.txt` |
| 4 | `ASA-MDF` | Router 2811 (sustituye ASA5505) | 1 | firewall perimetral | `ASA-MDF.txt` |
| 5 | `R1-INTERVLAN` | Router 2911 | 1 | gateway de las 7 VLANs + DHCP | `R1-INTERVLAN.txt` |
| 6 | `SW-CORE-MDF` | Switch 3560 | 1 | core L2, raíz RSTP | `SW-CORE-MDF.txt` |
| 7 | `SW-ADM-A` | Switch 2960 | 1 | 24 puertos (18 PC + 6 TEL) | `SW-ADM-A.txt` |
| 8 | `SW-ADM-B` | Switch 2960 | 1 | 24 puertos + respaldo anillo | `SW-ADM-B.txt` |
| 9 | `SW-ACPIO` | Switch 2960 | 1 | IDF Acopio, 15 puertos | `SW-ACPIO.txt` |
| 10 | `SW-PROD-A` | Switch 2960 | 1 | IDF Producción A, 13 puertos | `SW-PROD-A.txt` |
| 11 | `SW-PROD-B` | Switch 2960 | 1 | IDF Producción B + respaldo | `SW-PROD-B.txt` |
| 12 | `SW-CALID` | Switch 2960 | 1 | IDF Control de Calidad | `SW-CALID.txt` |
| 13 | `SW-EMPAQ` | Switch 2960 | 1 | IDF Empaque | `SW-EMPAQ.txt` |
| 14 | `SW-GUARD` | Switch 2960 | 1 | IDF Guardias + respaldo | `SW-GUARD.txt` |
| 15 | `SW-RECEP` | Switch 2960 | 1 | IDF Recepción | `SW-RECEP.txt` |
| 16 | `SW-BASCU` | Switch 2960 | 1 | IDF Básculas + respaldo | `SW-BASCU.txt` |
| 17 | `SRV-ARCHIVOS` | Server-PT | 1 | FTP/HTTP + DNS, 10.10.99.11 | por GUI |
| 18 | `SRV-CORREO` | Server-PT | 1 | SMTP/POP3, 10.10.99.12 | por GUI |
| 19 | `CALL-AGENT` | Server-PT (central IP emulada) | 1 | sustituye a la UCM6304, 10.10.99.10 | por GUI |

**Total: 19 equipos de red** — 16 configurados por CLI (los archivos de esta entrega) y 3 servidores por GUI.

## Equipos finales

| Tipo | Modelo en PT | Cant. | VLAN | Direccionamiento |
|---|---|---|---|---|
| PC | PC-PT | 41 | 10 / 11 / 20 | DHCP (10.10.x.100–199) |
| Teléfono IP | IP Phone 7960 | 39 | 40 | DHCP + call agent |
| Cámara IP | PT-Camera | 33 | 30 | estática 10.10.30.11–43 |
| AP Wi-Fi | AccessPoint-PT | 14 | 50 | estática 10.10.50.11–24 |
| Impresora | Printer-PT | 8 | 10 / 11 / 20 | estática |
| Host de Internet | PC-PT | 2 | — | 192.168.101.10 / 192.168.102.10 |

**Total: 137 equipos finales** (135 activos en planta + 2 hosts de prueba de los carriers).

## Sustituciones por limitaciones del simulador

| Equipo real del proyecto | Modelado en Packet Tracer | Motivo |
|---|---|---|
| Cisco ASA 5505 (firewall) | Router 2811 con ACLs IOS (`ASA-MDF`) | el ASA de PT no se presta a la topología; la función (filtro + publicación) se replica con ACL y NAT estático |
| UCM6304 (central IP) | Server-PT `CALL-AGENT` en 10.10.99.10 | central emulada; los teléfonos registran vía DHCP option |
| Switch de 48 puertos (ADM, PROD) | Dos bancos de 24 (`SW-ADM-A/B`, `SW-PROD-A/B`) | PT 9 no tiene switches de 48 puertos; los dos bancos se unen por troncal in-rack |
| Fibra OS2 en el backbone | Cable cobre en PT + `description` con ducto y largo | PT permite pocos SFP por switch; el medio real está declarado en las descripciones y en `01_CABLEADO_AE2.csv` |

Ninguna sustitución altera el direccionamiento, las VLAN ni los puertos descritos en este informe.

# Mapeo de puertos por switch

## Resumen por switch de acceso

| Switch | Puertos de acceso (rango → contenido) | Uplinks |
|---|---|---|
| `SW-ADM-A` | `Fa0/1–18` PC (V10) · `Fa0/19–24` TEL (V40) | `Gi0/1` → core `Gi0/1` · `Gi0/2` → `SW-ADM-B Gi0/1` |
| `SW-ADM-B` | `Fa0/1–14` TEL (V40) · `Fa0/15–17` IMPR (V10) · `Fa0/18–21` CAM (V30) · `Fa0/22–24` AP (V50) | `Gi0/1` → `SW-ADM-A Gi0/2` · `Gi0/2` → core `Fa0/13` (respaldo) |
| `SW-ACPIO` | `Fa0/1–3` PC (V11) · `Fa0/4–6` TEL (V40) · `Fa0/7` IMPR · `Fa0/8–13` CAM · `Fa0/14–15` AP | `Gi0/1` → core `Fa0/1` (D-02) |
| `SW-PROD-A` | `Fa0/1–6` PC (V20) · `Fa0/7–11` TEL · `Fa0/12` IMPR · `Fa0/13` CAM | `Gi0/1` → core `Fa0/2` (D-01) · `Gi0/2` → `SW-PROD-B Gi0/1` |
| `SW-PROD-B` | `Fa0/1–9` CAM (V30) · `Fa0/10–13` AP (V50) | `Gi0/1` → `SW-PROD-A Gi0/2` · `Gi0/2` → core `Fa0/14` (respaldo) |
| `SW-CALID` | `Fa0/1–6` PC (V11) · `Fa0/7–9` TEL · `Fa0/10` IMPR · `Fa0/11–12` CAM · `Fa0/13` AP | `Gi0/1` → core `Fa0/3` (D-03) |
| `SW-EMPAQ` | `Fa0/1–3` PC (V11) · `Fa0/4–6` TEL · `Fa0/7` IMPR · `Fa0/8–11` CAM · `Fa0/12–13` AP | `Gi0/1` → core `Fa0/4` (D-04) |
| `SW-GUARD` | `Fa0/1–2` PC (V11) · `Fa0/3–4` TEL · `Fa0/5–6` CAM · `Fa0/7` AP | `Gi0/1` → core `Fa0/5` (D-05) · `Gi0/2` → core `Fa0/6` (D-06, respaldo) |
| `SW-RECEP` | `Fa0/1–2` PC (V11) · `Fa0/3–4` TEL · `Fa0/5` IMPR · `Fa0/6–8` CAM · `Fa0/9` AP | `Gi0/1` → core `Fa0/7` (D-07) |
| `SW-BASCU` | `Fa0/1` PC (V11) · `Fa0/2` TEL · `Fa0/3–4` CAM | `Gi0/1` → core `Fa0/8` (D-08) · `Gi0/2` → core `Fa0/15` (D-09, respaldo) |

Dentro de cada switch los puertos se asignan por bloques en este orden: PC → teléfonos → impresoras → cámaras → AP. Cada puerto de acceso lleva `spanning-tree portfast` y `spanning-tree bpduguard enable`; los puertos de PC e impresora llevan además `power inline never` y, donde hay teléfono, `switchport voice vlan 40`.

## Puerto por puerto del core

| Puerto | Destino | Tipo |
|---|---|---|
| `Fa0/1` | `SW-ACPIO Gi0/1` — D-02, 242 m | trunk (11,30,40,50,99) |
| `Fa0/2` | `SW-PROD-A Gi0/1` — D-01, 245 m | trunk (11,20,30,40,50,99) |
| `Fa0/3` | `SW-CALID Gi0/1` — D-03, 111 m | trunk |
| `Fa0/4` | `SW-EMPAQ Gi0/1` — D-04, 117 m | trunk |
| `Fa0/5` | `SW-GUARD Gi0/1` — D-05, 236 m | trunk |
| `Fa0/6` | `SW-GUARD Gi0/2` — D-06, 80 m | trunk, **costo 40000 (respaldo)** |
| `Fa0/7` | `SW-RECEP Gi0/1` — D-07, 176 m | trunk |
| `Fa0/8` | `SW-BASCU Gi0/1` — D-08, 165 m | trunk |
| `Fa0/9` | libre — reservado para un futuro enlace al router | — |
| `Fa0/10` | `SRV-ARCHIVOS` (FTP/HTTP/DNS, 10.10.99.11) | access V99 + portfast/bpduguard |
| `Fa0/11` | `SRV-CORREO` (SMTP/POP3, 10.10.99.12) | access V99 |
| `Fa0/12` | `CALL-AGENT` (central IP emulada, 10.10.99.10) | access V99 |
| `Fa0/13` | `SW-ADM-B Gi0/2` — anillo 1 MDF | trunk, **costo 40000 (respaldo)** |
| `Fa0/14` | `SW-PROD-B Gi0/2` — anillo 2 MDF | trunk, **costo 40000 (respaldo)** |
| `Fa0/15` | `SW-BASCU Gi0/2` — D-09, 165 m | trunk, **costo 40000 (respaldo)** |
| `Gi0/1` | `SW-ADM-A Gi0/1` — in-rack | trunk (10,30,40,50,99) |
| `Gi0/2` | `R1-INTERVLAN Gi0/0` — router-on-a-stick | trunk **con las 7 VLANs** (10-11,20,30,40,50,99) |

El detalle puerto a puerto de los 135 terminales (equipo, etiqueta, patchera, VLAN, IP) está en `05_Anexos/Etiquetas_Datos.csv`, que es la misma fuente que alimenta las etiquetas imprimibles.

# Direccionamiento IP y VLANs

## VLANs, subredes y gateways

| VLAN | Nombre | Subred | Gateway | Subinterfaz del gateway | Rango DHCP | Exclusiones DHCP |
|---|---|---|---|---|---|---|
| 10 | Datos/Administración | 10.10.10.0/24 | 10.10.10.1 | `R1-INTERVLAN Gi0/0.10` | .100 – .199 | .1 – .99 y .200 – .254 |
| 11 | Datos generales | 10.10.11.0/24 | 10.10.11.1 | `Gi0/0.11` | .100 – .199 | .1 – .99 y .200 – .254 |
| 20 | Producción | 10.10.20.0/24 | 10.10.20.1 | `Gi0/0.20` | .100 – .199 | .1 – .99 y .200 – .254 |
| 30 | CCTV | 10.10.30.0/24 | 10.10.30.1 | `Gi0/0.30` | — (estáticas .11–.43) | — |
| 40 | VoIP | 10.10.40.0/24 | 10.10.40.1 | `Gi0/0.40` | .100 – .199 | .1 – .99 y .200 – .254 |
| 50 | Wi-Fi | 10.10.50.0/24 | 10.10.50.1 | `Gi0/0.50` | — (estáticas .11–.24) | — |
| 99 | Gestión | 10.10.99.0/24 | 10.10.99.1 | `Gi0/0.99` | — | — |

Reglas de numeración dentro de cada subred: `.1` es siempre el gateway (subinterfaz del router); `.11–.50` están reservadas para estáticos (cámaras, AP, impresoras); `.21–.30` son las SVI de gestión de los switches en la VLAN 99; `.100–.199` es el rango efectivo de DHCP (las exclusiones `.1–.99` y `.200–.254` dejan exactamente ese tramo); `.10–.12` en la VLAN 99 son los tres servidores.

## VLAN de gestión (99): infraestructura

| Equipo | Interfaz | Dirección | Rol |
|---|---|---|---|
| `R1-INTERVLAN` | `Gi0/0.99` | 10.10.99.1 | gateway de las 7 VLANs + servidor DHCP |
| `SW-CORE-MDF` | `Vlan99` | 10.10.99.2 | SVI del core |
| `SW-ADM-A` | `Vlan99` | 10.10.99.21 | SVI banco A de Administración |
| `SW-ADM-B` | `Vlan99` | 10.10.99.22 | SVI banco B de Administración |
| `SW-ACPIO` | `Vlan99` | 10.10.99.23 | IDF Acopio |
| `SW-PROD-A` | `Vlan99` | 10.10.99.24 | banco A de Producción |
| `SW-PROD-B` | `Vlan99` | 10.10.99.25 | banco B de Producción |
| `SW-CALID` | `Vlan99` | 10.10.99.26 | IDF Control de Calidad |
| `SW-EMPAQ` | `Vlan99` | 10.10.99.27 | IDF Empaque |
| `SW-GUARD` | `Vlan99` | 10.10.99.28 | IDF Guardias |
| `SW-RECEP` | `Vlan99` | 10.10.99.29 | IDF Recepción |
| `SW-BASCU` | `Vlan99` | 10.10.99.30 | IDF Básculas |
| `SRV-ARCHIVOS` | `Fa0` (core `Fa0/10`) | 10.10.99.11 | FTP, HTTP y DNS |
| `SRV-CORREO` | `Fa0` (core `Fa0/11`) | 10.10.99.12 | SMTP, POP3 |
| `CALL-AGENT` | `Fa0` (core `Fa0/12`) | 10.10.99.10 | central IP emulada |

Los 11 switches (core + 10 de acceso) declaran `ip default-gateway 10.10.99.1`: sin esa línea el equipo no responde al ping de control ni acepta administración, aunque su SVI tenga la IP correcta.

## DHCP

El servidor DHCP es el propio `R1-INTERVLAN`: al tener una subinterfaz dentro de cada VLAN, cada cliente recibe su respuesta directamente por esa subinterfaz, sin `ip helper-address` (relay innecesario por diseño).

| Pool | Subred | Rango efectivo | Exclusiones | Opciones |
|---|---|---|---|---|
| `V10` | 10.10.10.0/24 | .100 – .199 | .1 – .99, .200 – .254 | gw .1 · DNS 10.10.99.11 · dominio `papelmisionero.local` |
| `V11` | 10.10.11.0/24 | .100 – .199 | .1 – .99, .200 – .254 | gw .1 · mismo DNS y dominio |
| `V20` | 10.10.20.0/24 | .100 – .199 | .1 – .99, .200 – .254 | gw .1 · mismo DNS y dominio |
| `V40` | 10.10.40.0/24 | .100 – .199 | .1 – .99, .200 – .254 | gw .1 · mismo DNS y dominio |

Las VLANs 30 (CCTV), 50 (Wi-Fi) y 99 (gestión) no tienen pool: sus equipos son estáticos.

## Rutas estáticas

| Equipo | Destino | Siguiente salto / salida | Nota |
|---|---|---|---|
| `R1-INTERVLAN` | 10.10.10.0/24 … 10.10.99.0/24 | directamente conectadas en `Gi0/0.x` | las 7 VLANs no necesitan ruta |
| `R1-INTERVLAN` | 0.0.0.0/0 | 172.16.0.2 (`ASA-MDF`, inside) | default hacia el firewall |
| `ASA-MDF` | 10.10.0.0/16 | 172.16.0.1 (`R1-INTERVLAN`) | la planta vive detrás del router inter-VLAN |
| `R1-EDGE` | 10.10.0.0/16 | 172.16.1.1 (`ASA-MDF`) | toda la planta detrás del firewall |
| `R1-EDGE` | 172.16.0.0/30 | 172.16.1.1 | red de enlace firewall ↔ router inter-VLAN |
| `R1-EDGE` | 0.0.0.0/0 | 203.0.113.1 (`ISP-A`) | **principal** (distancia administrativa 1) |
| `R1-EDGE` | 0.0.0.0/0 | 198.51.100.1 (`ISP-B`) | **respaldo** (distancia administrativa 20) |
| `ISP-A` | 0.0.0.0/0 | 203.0.113.2 (`R1-EDGE`) | vuelta a la planta |
| `ISP-B` | 0.0.0.0/0 | 198.51.100.2 (`R1-EDGE`) | vuelta a la planta |
| `SW-CORE-MDF` y switches de acceso | — | — | L2 puros: solo `ip default-gateway 10.10.99.1` |

## Estáticos de equipos finales

| Rango | Equipos | Modo |
|---|---|---|
| 10.10.30.11 – 10.10.30.43 | 33 cámaras IP | estática, una por puerto |
| 10.10.50.11 – 10.10.50.24 | 14 AP Wi-Fi | estática |
| 10.10.10.51 – 10.10.10.53 | 3 impresoras de Administración | estática |
| 10.10.11.31 / .41 / .51 / .61 | una impresora por IDF | estática |
| 10.10.20.51 | impresora de Producción | estática |

# Configuración de los equipos

Los 16 bloques siguientes son la configuración íntegra de cada equipo, en la misma versión entregada en `04_Configuraciones/`. Cada bloque lleva hostname, rol y archivo fuente. El orden es el mismo de la carpeta de entrega, de borde hacia acceso.

## ISP-A

| Dato | Valor |
|---|---|
| Rol | carrier ISP-A (modelado) |
| Modelo | Router 2811 |
| Archivo fuente | `04_Configuraciones/ISP-A.txt` |

{{inc:configs/ISP-A.txt}}

## ISP-B

| Dato | Valor |
|---|---|
| Rol | carrier ISP-B (modelado) |
| Modelo | Router 2811 |
| Archivo fuente | `04_Configuraciones/ISP-B.txt` |

{{inc:configs/ISP-B.txt}}

## R1-EDGE

| Dato | Valor |
|---|---|
| Rol | router de borde: NAT dual-carrier y publicación de servicios |
| Modelo | Router 2911 |
| Archivo fuente | `04_Configuraciones/R1-EDGE.txt` |

{{inc:configs/R1-EDGE.txt}}

## ASA-MDF

| Dato | Valor |
|---|---|
| Rol | firewall perimetral (sustituto 2811 IOS del ASA5505) |
| Modelo | Router 2811 |
| Archivo fuente | `04_Configuraciones/ASA-MDF.txt` |

{{inc:configs/ASA-MDF.txt}}

## R1-INTERVLAN

| Dato | Valor |
|---|---|
| Rol | gateway de las 7 VLANs + servidor DHCP (router-on-a-stick) |
| Modelo | Router 2911 |
| Archivo fuente | `04_Configuraciones/R1-INTERVLAN.txt` |

{{inc:configs/R1-INTERVLAN.txt}}

## SW-CORE-MDF

| Dato | Valor |
|---|---|
| Rol | switch core L2, raíz RSTP (prioridad 4096) |
| Modelo | Switch 3560 |
| Archivo fuente | `04_Configuraciones/SW-CORE-MDF.txt` |

{{inc:configs/SW-CORE-MDF.txt}}

## SW-ADM-A

| Dato | Valor |
|---|---|
| Rol | banco A de Administración: 18 PC + 6 TEL |
| Modelo | Switch 2960 |
| Archivo fuente | `04_Configuraciones/SW-ADM-A.txt` |

{{inc:configs/SW-ADM-A.txt}}

## SW-ADM-B

| Dato | Valor |
|---|---|
| Rol | banco B de Administración: 14 TEL + 3 IMPR + 4 CAM + 3 AP; respaldo del anillo del MDF |
| Modelo | Switch 2960 |
| Archivo fuente | `04_Configuraciones/SW-ADM-B.txt` |

{{inc:configs/SW-ADM-B.txt}}

## SW-ACPIO

| Dato | Valor |
|---|---|
| Rol | IDF Acopio: 3 PC + 3 TEL + 1 IMPR + 6 CAM + 2 AP |
| Modelo | Switch 2960 |
| Archivo fuente | `04_Configuraciones/SW-ACPIO.txt` |

{{inc:configs/SW-ACPIO.txt}}

## SW-PROD-A

| Dato | Valor |
|---|---|
| Rol | banco A de Producción: 6 PC + 5 TEL + 1 IMPR + 1 CAM |
| Modelo | Switch 2960 |
| Archivo fuente | `04_Configuraciones/SW-PROD-A.txt` |

{{inc:configs/SW-PROD-A.txt}}

## SW-PROD-B

| Dato | Valor |
|---|---|
| Rol | banco B de Producción: 9 CAM + 4 AP; respaldo del anillo del MDF |
| Modelo | Switch 2960 |
| Archivo fuente | `04_Configuraciones/SW-PROD-B.txt` |

{{inc:configs/SW-PROD-B.txt}}

## SW-CALID

| Dato | Valor |
|---|---|
| Rol | IDF Control de Calidad: 6 PC + 3 TEL + 1 IMPR + 2 CAM + 1 AP |
| Modelo | Switch 2960 |
| Archivo fuente | `04_Configuraciones/SW-CALID.txt` |

{{inc:configs/SW-CALID.txt}}

## SW-EMPAQ

| Dato | Valor |
|---|---|
| Rol | IDF Empaque: 3 PC + 3 TEL + 1 IMPR + 4 CAM + 2 AP |
| Modelo | Switch 2960 |
| Archivo fuente | `04_Configuraciones/SW-EMPAQ.txt` |

{{inc:configs/SW-EMPAQ.txt}}

## SW-GUARD

| Dato | Valor |
|---|---|
| Rol | IDF Guardias: 2 PC + 2 TEL + 2 CAM + 1 AP; enlace de respaldo D-06 |
| Modelo | Switch 2960 |
| Archivo fuente | `04_Configuraciones/SW-GUARD.txt` |

{{inc:configs/SW-GUARD.txt}}

## SW-RECEP

| Dato | Valor |
|---|---|
| Rol | IDF Recepción: 2 PC + 2 TEL + 1 IMPR + 3 CAM + 1 AP |
| Modelo | Switch 2960 |
| Archivo fuente | `04_Configuraciones/SW-RECEP.txt` |

{{inc:configs/SW-RECEP.txt}}

## SW-BASCU

| Dato | Valor |
|---|---|
| Rol | IDF Básculas: 1 PC + 1 TEL + 2 CAM; enlace de respaldo D-09 |
| Modelo | Switch 2960 |
| Archivo fuente | `04_Configuraciones/SW-BASCU.txt` |

{{inc:configs/SW-BASCU.txt}}

# Seguridad perimetral

## Firewall `ASA-MDF`

El firewall es un router 2811 que cumple la función perimetral (sustituto del ASA5505, ver [Sustituciones](#sustituciones-por-limitaciones-del-simulador)). Su interfaz `Fa0/0` (hacia el router de borde, 172.16.1.1/30) aplica la ACL extendida `FW-OUT-IN` **inbound**:

```text
ip access-list extended FW-OUT-IN
 permit icmp any any echo-reply
 permit tcp any host 10.10.99.11 eq www
 permit tcp any host 10.10.99.11 eq ftp
 deny ip any any
```

| Regla | Efecto |
|---|---|
| `permit icmp any any echo-reply` | deja volver las respuestas de los ping de control |
| `permit tcp any host 10.10.99.11 eq www` | publica el servidor de archivos por HTTP |
| `permit tcp any host 10.10.99.11 eq ftp` | publica el servidor de archivos por FTP |
| `deny ip any any` | todo lo demás, cortado en el perímetro |

## Publicación de servicios

La publicación se resuelve en `R1-EDGE` con NAT estático hacia la IP pública `203.0.113.3` (host libre del /29 del carrier A):

```text
ip nat inside source static tcp 10.10.99.11 80 203.0.113.3 80
ip nat inside source static tcp 10.10.99.11 21 203.0.113.3 21
```

El tráfico entrante recorre: `ISP-A` → `R1-EDGE` (des-NAT a 10.10.99.11) → `ASA-MDF` (la ACL `FW-OUT-IN` permite `www`/`ftp` a ese host) → `R1-INTERVLAN` → servidor. En el firewall, la ACL es la segunda puerta: aun si el NAT publicara otro host, el `deny ip any any` lo frenaría.

## Acceso de administración

La versión de entrega de este paquete **no incluye credenciales** (criterio del proyecto). El estado de las líneas de acceso es:

| Línea | Configuración | Efecto |
|---|---|---|
| `line vty 0 4` (los 16 equipos) | `no login` | acceso remoto sin autenticación, coherente con la ausencia de usuarios/secretos |
| `line con 0` | sin contraseña | consola abierta |
| `banner motd` | presente en `R1-EDGE`, `ASA-MDF`, `R1-INTERVLAN` y los switches | identificación del equipo al conectarse |

> Si esta red se llevara a producción con la variante endurecida (habilitada con `enable secret` + `username netadmin` + `transport input ssh`), el cambio se reduce a reemplazar el bloque `line vty` de cada equipo; ninguna otra sección de este informe cambia.

# Enrutamiento y salida dual-carrier

## Funcionamiento del NAT de salida

`R1-EDGE` traduce toda la planta (10.10.0.0/16) hacia las dos interfaces de carrier con overload (PAT):

```text
ip nat inside source list RED-LOCAL interface GigabitEthernet0/1 overload   ! carrier A (principal)
ip nat inside source list RED-LOCAL interface GigabitEthernet0/2 overload   ! carrier B (respaldo)
ip access-list extended RED-LOCAL
 permit ip 10.10.0.0 0.0.255.255 any
 deny ip any any
```

La ACL `RED-LOCAL` coincide exactamente con la red privada de la planta (`/16` con wildcard `0.0.255.255`); cualquier otro origen no se traduce. Al estar declaradas **las dos** interfaces, la salida sigue funcionando cuando se pasa al carrier de respaldo: la conmutación la resuelve la distancia administrativa (principal 1, respaldo 20), y el PAT la hereda de la interfaz por la que sale la ruta.

## Ruta de fallo de carrier

| Situación | Comportamiento |
|---|---|
| `ISP-A` activo (normal) | default por `Gi0/1` (AD 1) → NAT por `Gi0/1` |
| cae `ISP-A` | la default de `Gi0/2` (AD 20) pasa a ser la mejor → NAT por `Gi0/2`, sin intervención |
| vuelve `ISP-A` | la AD 1 recupera la ruta principal |

## Camino completo de una PC a Internet

```text
PC-GUA-01 (V11, 10.10.11.x)
  → SW-GUARD Fa0/x → Gi0/1 (D-05) → SW-CORE-MDF Fa0/5
  → Gi0/2 (trunk) → R1-INTERVLAN Gi0/0.11
  → default 0.0.0.0/0 vía 172.16.0.2 → ASA-MDF Fa0/1 → Fa0/0
  → R1-EDGE Gi0/0 (inside) → Gi0/1 (outside, NAT overload) → ISP-A → Internet
```

Con `ISP-A` caído, el último salto cambia a `Gi0/2 → ISP-B`; el resto del camino es idéntico.

# Hallazgos e inconsistencias detectadas

Durante la revisión de las configuraciones originales se detectaron tres inconsistencias. Las tres quedan **corregidas** en esta entrega y documentadas acá para trazabilidad:

| # | Equipo | Línea | Estado detectado | Corrección aplicada |
|---|---|---|---|---|
| 1 | `R1-INTERVLAN` | `line vty 0 4` | `login` (exigía contraseña que no existe en la versión sin credenciales; bloqueaba el acceso remoto) | `no login` |
| 2 | `SW-CORE-MDF` | `line vty 0 4` | `login` (mismo criterio que el hallazgo 1) | `no login` |
| 3 | `R1-EDGE` | NAT overload | solo `GigabitEthernet0/2` (un solo carrier; con el principal activo la salida se hacía por el respaldo) | agregado `ip nat inside source list RED-LOCAL interface GigabitEthernet0/1 overload` |

Verificación de que las correcciones están aplicadas:

```text
# grep de los fixes en la carpeta de entrega
$ grep -A1 "line vty 0 4" 04_Configuraciones/R1-INTERVLAN.txt 04_Configuraciones/SW-CORE-MDF.txt
04_Configuraciones/R1-INTERVLAN.txt:line vty 0 4
04_Configuraciones/R1-INTERVLAN.txt- no login
04_Configuraciones/SW-CORE-MDF.txt:line vty 0 4
04_Configuraciones/SW-CORE-MDF.txt- no login

$ grep "RED-LOCAL interface" 04_Configuraciones/R1-EDGE.txt
ip nat inside source list RED-LOCAL interface GigabitEthernet0/1 overload
ip nat inside source list RED-LOCAL interface GigabitEthernet0/2 overload
```

Ninguna otra discrepancia afecta el direccionamiento, las VLANs, los puertos o las rutas: esas tablas son 1:1 con los archivos entregados.

# Anexos

## Checklist de verificación

El checklist de puesta a marcha (bloques de prueba con comando, salida esperada y criterio de no-avance) se entrega aparte para poder usarlo en campo, impreso:

- `05_Anexos/Checklist_Verificacion.docx` (editable)
- `05_Anexos/Checklist_Verificacion.pdf` (impresión)

Está adaptado a la versión de entrega de este paquete: verifica conectividad, STP, DHCP, rutas y salida a Internet **sin** pasos de autenticación.

## Nomenclatura de etiquetado

Apéndice con la convención de etiquetas del proyecto (consigna 3), tal como se aplica en la instalación y en la carpeta de etiquetas imprimible.

### El circuito de tres puntos

En este proyecto un puesto de trabajo no es un cable suelto: es un circuito con tres puntos identificables (roseta/periscopio, patchera, switch), y los tres llevan el mismo código:

```text
   LADO TERMINAL                     LADO RACK
 ┌───────────────────┐  patch cord  ┌──────────────┐  patch cord  ┌──────────────┐
 │  ROSETA /         │ ═════════►  │  PATCHERA    │ ═════════►  │   SWITCH     │
 │  PERISCOPIO       │             │  PP-xxx-y    │             │  SW-xxx      │
 │  PM-GUA-1-001-D   │             │ PM-GUA-1-001 │             │ Fa0/1        │
 └───────────────────┘             └──────────────┘             └──────────────┘
   etiqueta en la roseta            etiqueta en el puerto       description del
                                                          puerto del switch
```

Con el mismo código en los tres puntos se encuentra un extremo mirando el otro sin planilla: se lee la etiqueta y se sabe dónde va el otro extremo.

### Estructura del código

```text
   PM - <EDIF> - <BANCO> - <TOMA> - <TIPO>
   │     │        │        │        └── Letra del servicio (D, V, I, C, W)
   │     │        │        └─────────── Número de toma = puerto del switch, 3 dígitos
   │     │        └──────────────────── Banco: A/B (doble banco 24p) o 1 (IDF único)
   │     └───────────────────────────── Edificio (tabla 1)
   └────────────────────────────────── Proyecto: Papel Misionero
```

**Tabla 1 — Código de edificio**

| Código | Edificio | VLAN de datos | Patchera | Switch(es) |
|---|---|---|---|---|
| `ADM` | Administración (MDF) | 10 | `PP-ADM-A`, `PP-ADM-B` | `SW-ADM-A`, `SW-ADM-B` |
| `PRD` | Producción | 20 | `PP-PRD-A`, `PP-PRD-B` | `SW-PROD-A`, `SW-PROD-B` |
| `ACO` | Acopio | 11 | `PP-ACO-1` | `SW-ACPIO` |
| `CAL` | Control de Calidad | 11 | `PP-CAL-1` | `SW-CALID` |
| `EMP` | Empaque | 11 | `PP-EMP-1` | `SW-EMPAQ` |
| `GUA` | Guardias de Seguridad | 11 | `PP-GUA-1` | `SW-GUARD` |
| `REC` | Recepción y Control de Camiones | 11 | `PP-REC-1` | `SW-RECEP` |
| `BAS` | Básculas | 11 | `PP-BAS-1` | `SW-BASCU` |

**Tabla 2 — Sufijo del tipo de servicio**

| Sufijo | Servicio | VLAN | Equipos |
|---|---|---|---|
| `D` | Datos (jack RJ45 de la roseta) | 10 / 11 / 20 | 41 PC |
| `V` | Voz (jack RJ11 del periscopio) | 40 | 39 teléfonos IP |
| `I` | Impresora / fotocopiadora | 10 / 11 / 20 | 8 impresoras |
| `C` | CCTV | 30 | 33 cámaras IP |
| `W` | Wi-Fi | 50 | 14 AP |

**Tabla 3 — Color de etiqueta por VLAN**

| VLAN | Servicio | Color | Código |
|---|---|---|---|
| 10 | Datos / Administración | azul | `#1f4e9c` |
| 11 | Datos generales | celeste | `#2e9bd6` |
| 20 | Producción | verde | `#1f7a3d` |
| 30 | CCTV | negro | `#111111` |
| 40 | VoIP | blanco | `#f2f2f2` |
| 50 | Wi-Fi | violeta | `#7a3fa0` |
| 99 | Gestión | amarillo | `#d9a400` |

El color no reemplaza al código: sirve para encontrar rápido de qué VLAN es un cable; el código identifica el circuito completo.

### Numeración de tomas

**El número de toma es el número de puerto del switch, en su banco, con 3 dígitos.** Son 10 patcheras y 135 puertos: `PP-ADM-A` 001–024 → `SW-ADM-A Fa0/1–24`, `PP-GUA-1` 001–007 → `SW-GUARD Fa0/1–7`, y así con cada patchera. El detalle de los 135, uno por uno, está en `05_Anexos/Etiquetas_Datos.csv`.

Dentro de cada banco los puertos se asignan por bloques: PC → teléfonos → impresoras → cámaras → AP. La regla de oro: **el código está también en la `description` de cada puerto del switch**, de modo que `show interfaces description` devuelve la identificación del otro extremo del cable.

### Procedimiento de aplicación

1. **Antes de cablear:** rotular las 135 tomas del lado terminal (una por jack).
2. **Antes de patchear:** rotular los 135 puertos de las 10 patcheras, con `05_Anexos/Etiquetas_Imprimibles.pdf` (24 stickers por hoja A4, 25 × 18 mm, adhesivo mate).
3. **Al cablear:** seguir el orden de `05_Anexos/Etiquetas_Datos.csv`; cada patch cord va de un número de patchera al mismo número.
4. **Al terminar:** `show interfaces description | include PM-` tiene que devolver 135 líneas.
5. **Los enlaces de red** se rotulan aparte (formato con ducto y longitud para fibra), después de cablear el backbone.
