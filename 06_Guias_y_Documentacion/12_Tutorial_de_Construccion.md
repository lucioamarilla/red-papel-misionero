---
title: "Tutorial de configuración AE2 — topología construida en Packet Tracer"
subtitle: "Qué hay en cada parte, qué configurar y qué dispositivos hay que cambiar"
author: "Generado a partir del build real (change OpenSpec `build-ae2-topology-pt`)"
date: "2026-10-03"
---

# Cómo usar este documento

Este tutorial documenta **la topología tal como quedó realmente construida** (156 dispositivos, 159 cables, 16 configuraciones IOS empujadas). Difiere del `00_TUTORIAL_MAESTRO_AE2.md` del kit en un punto: los modelos que Packet Tracer no permite crear por la vía utilizada fueron **sustituidos**, y las configuraciones llevan aplicadas las correcciones C1–C6 (Anexo A).

- **Si vas a replicar a mano en la GUI de PT**: seguí los pasos 1 al 8 en orden; cada parte indica qué arrastrar, qué cablear y qué configurar (CLI o GUI).
- **Si el workspace ya está armado**: usá este documento como referencia de qué configuración vive en cada equipo y para verificar (paso 8).
- Credenciales: `enable` = `PapelMisionero2026` · SSH `netadmin` / `N3t4dm1n`.
- Al terminar: guardar como `PapelMisionero_AE2.pkt`.

# §0 — Quick reference

## 0.1 Modelos a elegir de la paleta

| Equipo | Modelo exacto en PT | Menú |
|---|---|---|
| `R1-INTERVLAN`, `R1-EDGE` | **2911** | Network Devices -> Routers |
| `ISP-A`, `ISP-B` | **2811** (sustituye al Router-PT) | Network Devices -> Routers |
| `ASA5505` | **2811** (sustituye al firewall ASA) | Network Devices -> Routers |
| `SW-CORE-MDF` + los 10 de acceso | **3560-24PS** | Network Devices -> Switches |
| `SRV-ARCHIVOS`, `SRV-CORREO`, `CALL-AGENT` | **Server-PT** | End Devices |
| PCs, hosts ISP | **PC-PT** | End Devices |
| `TEL-*` (39) | **PC-PT** renombrado | End Devices |
| `CAM-*` (33) | **PC-PT** renombrado | End Devices |
| `AP-*` (14) | **PC-PT** renombrado | End Devices |
| `IMPR-*` (8) | **Printer-PT** | End Devices |

**No se cambian jamás:** 2911 (los dos routers), 3560-24PS (los 11 switches) y PC-PT/Server-PT: calzan 1:1 con el diseño del kit (2911 = 3 puertos Gigabit exactos; 3560 = 24 Fa + 2 Gi + PoE).

## 0.2 Direcciones de referencia

| Dato | Valor |
|---|---|
| Gateway de las 7 VLANs | `10.10.10.1` … `10.10.99.1` (subinterfaz `Gi0/0.x` de `R1-INTERVLAN`) |
| SVI del core | `10.10.99.2` · SVIs de acceso `10.10.99.21`–`.30` |
| Servidores | `SRV-ARCHIVOS` .11 · `SRV-CORREO` .12 · `CALL-AGENT` .10 (VLAN 99) |
| DHCP (4 pools en el router) | V10/V11/V20/V40, rango `.100–.199`, DNS `10.10.99.11/.12` |
| Cámaras (estáticas) | `10.10.30.10`–`.42` (V30) |
| AP (estáticos) | `10.10.50.10`–`.23` (V50) |
| Enlaces punto a punto | 172.16.0.0/30 (router<->fw) · 172.16.1.0/30 (fw<->edge) · 203.0.113.0/29 y 198.51.100.0/29 (carriers) |
| Hosts ISP | 192.168.101.10 gw .1 · 192.168.102.10 gw .1 |

# §1 — Los dispositivos que hay que cambiar (y por qué)

Este es el punto que más conviene tener claro antes de tocar la paleta: **el kit original pide equipos que esta vía de construcción no puede crear**. En cada caso se sustituye manteniendo el **nombre, el puerto del switch, la VLAN y la IP**; sólo cambia el hardware representado.

## 1.1 Tabla de cambios

| # | Equipo del kit | Cambiar por | Motivo | Impacto funcional |
|---|---|---|---|---|
| 1 | `ASA5505` (Security -> Firewalls) | **Router 2811** con la CLI en IOS (§4.4) | El catálogo de construcción no ofrece firewalls; además el CLI del ASA (`nameif`, `nat (…)`, `fixup`) no es IOS y no se podría cargar | Sin inspección de estado/`fixup`; la política se replica con ACL `FW-OUT-IN` (sólo Web/FTP al servidor y ICMP de retorno) |
| 2 | `ISP-A`, `ISP-B` (Router-PT) | **Router 2811** | `Router-PT` no está en el catálogo | Ninguno: el 2811 tiene los mismos 2 FastEthernet (`Fa0/0` WAN + `Fa0/1` LAN) y la config calza 1:1 |
| 3 | `CALL-AGENT` (End Devices -> Phone) | **Server-PT** con IP `10.10.99.10` | El dispositivo Call Agent no es creable por esta vía | Misma IP y puerto `Fa0/12`/VLAN 99; **sin registro SIP** de teléfonos |
| 4 | 39 teléfonos `7960` | **PC-PT renombrado `TEL-*`** | No hay teléfonos IP en el catálogo | IP por DHCP en la VLAN 40 [x]; **sin llamadas** (la segmentación de voz sí se demuestra) |
| 5 | 33 cámaras `PT-Camera` | **PC-PT renombrado `CAM-*`** | No existe PT-Camera | Misma IP estática en V30 [x]; sin streaming de vídeo |
| 6 | 14 AP `AccessPoint-PT` | **PC-PT renombrado `AP-*`** | No existe AccessPoint-PT | Misma IP estática en V50 [x]; **sin asociación Wi-Fi 802.11** (única pérdida real de comportamiento) |
| 7 | 8 impresoras `Printer-PT` | **Printer-PT (sin cambio)** | Sí existe y acepta IP estática vía configuración | Ninguno (probado con `IMPR-ADM-01`) |

## 1.2 Qué NO se cambia

- **`R1-INTERVLAN` y `R1-EDGE` -> 2911**: requisito del diseño (3 puertos Gigabit: `Gi0/0` core, `Gi0/1` fw/carrier A, `Gi0/2` carrier B).
- **Core + 10 switches -> 3560-24PS**: el único con 24 Fa + 2 Gi + PoE; los uplinks `Gi0/1/Gi0/2` y el `power inline` de los puertos de voz/cámara/AP dependen de este modelo.
- **Servers -> Server-PT**, **PCs -> PC-PT**: modelos exactos del kit.

## 1.3 Cómo revertir cada cambio más adelante

Si más adelante tenés el equipo real en la paleta (ASA, 7960, PT-Camera, AccessPoint-PT, Call Agent):

1. Anotar el contrato del dispositivo: puerto del switch, VLAN, IP/máscara/gateway (todo está en `03_MAPA_PUERTOS_AE2.csv`).
2. Quitar **primero** los cables del equipo viejo (clic en el cable -> Delete, o quitar por puerto).
3. Borrar el sustituto y arrastrar el equipo real, **con el mismo nombre**.
4. Conectar al **mismo** puerto del switch.
5. Reaplicar la IP (los estáticos de cámara/AP/impresora según la tabla del §6; los `TEL-*` quedan en DHCP).
6. Verificar que el recuento sigue en **156 dispositivos / 159 cables** y repetir las pruebas del §8.

Invariantes que ningún cambio debe romper: IP/gateway/VLAN del CSV, puerto del switch, native 999 en los trunks, `spanning-tree cost 40000` sólo en los 4 respaldos (`Fa0/13`, `Fa0/14`, `Fa0/6`, `Fa0/15` del core y sus pares).

# §2 — Paso 1: los 12 equipos del MDF

Arrastrá en este orden y renombrá con *Display Name* (el nombre debe ser exacto: los comandos de verificación y las descripciones lo cruzan):

| # | Nombre | Modelo | Posición sugerida |
|---|---|---|---|
| 1 | `ISP-A` | 2811 | (100, 240) |
| 2 | `ISP-B` | 2811 | (100, 350) |
| 3 | `R1-EDGE` | 2911 | (260, 295) |
| 4 | `R1-INTERVLAN` | 2911 | (260, 175) |
| 5 | `ASA5505` | 2811 | (440, 175) |
| 6 | `SW-CORE-MDF` | 3560-24PS | (560, 220) |
| 7 | `SW-ADM-A` | 3560-24PS | (560, 300) |
| 8 | `SW-ADM-B` | 3560-24PS | (330, 300) |
| 9 | `SRV-ARCHIVOS` | Server-PT | (500, 470) |
| 10 | `SRV-CORREO` | Server-PT | (620, 470) |
| 11 | `CALL-AGENT` | Server-PT | (740, 470) |
| 12 | `PC-ISP-A`, `PC-ISP-B` | PC-PT | (60, 240) y (60, 350) |

## 2.1 Los 13 cables del MDF

| Etiqueta | De | A | Cable |
|---|---|---|---|
| NF-00 | `SW-ADM-A Gi0/1` | `SW-CORE-MDF Gi0/1` | cross |
| NF-00B1 | `SW-ADM-A Gi0/2` | `SW-ADM-B Gi0/1` | cross |
| NF-03 | `SW-ADM-B Gi0/2` | `SW-CORE-MDF Fa0/13` | cross |
| NF-01 | `SW-CORE-MDF Gi0/2` | `R1-INTERVLAN Gi0/0` | straight |
| NF-01B | `R1-INTERVLAN Gi0/1` | `ASA5505 Fa0/1` (inside) | cross |
| NF-02 | `ASA5505 Fa0/0` (outside) | `R1-EDGE Gi0/0` | cross |
| ISP-1 | `R1-EDGE Gi0/1` | `ISP-A Fa0/0` | cross |
| ISP-2 | `R1-EDGE Gi0/2` | `ISP-B Fa0/0` | cross |
| ISP-1T | `ISP-A Fa0/1` | `PC-ISP-A Fa0` | straight |
| ISP-2T | `ISP-B Fa0/1` | `PC-ISP-B Fa0` | straight |
| NF-SRV-ARCHIVOS | `SW-CORE-MDF Fa0/10` | `SRV-ARCHIVOS Fa0` | straight |
| NF-SRV-CORREO | `SW-CORE-MDF Fa0/11` | `SRV-CORREO Fa0` | straight |
| NF-CALL-AGENT | `SW-CORE-MDF Fa0/12` | `CALL-AGENT Fa0` | straight |

Regla: **switch<->switch y router<->router = cross; switch<->equipo final y router<->switch = straight.**

# §3 — Paso 2: los 8 IDF y el backbone

## 3.1 Dispositivos

| Nombre | Modelo | Posición |
|---|---|---|
| `SW-ACPIO` | 3560-24PS | (1000, 100) |
| `SW-PROD-A` | 3560-24PS | (1000, 240) |
| `SW-PROD-B` | 3560-24PS | (770, 240) |
| `SW-CALID` | 3560-24PS | (1000, 380) |
| `SW-EMPAQ` | 3560-24PS | (1000, 520) |
| `SW-GUARD` | 3560-24PS | (1000, 660) |
| `SW-RECEP` | 3560-24PS | (1000, 800) |
| `SW-BASCU` | 3560-24PS | (1000, 940) |

## 3.2 Los 11 cables de backbone

| Etiqueta | De | A | Observación |
|---|---|---|---|
| D-02 | `SW-ACPIO Gi0/1` | `core Fa0/1` | principal |
| D-01 | `SW-PROD-A Gi0/1` | `core Fa0/2` | principal |
| NF-00B2 | `SW-PROD-A Gi0/2` | `SW-PROD-B Gi0/1` | troncal interno PROD |
| NF-04 | `SW-PROD-B Gi0/2` | `core Fa0/14` | **respaldo** (cost 40000) |
| D-03 | `SW-CALID Gi0/1` | `core Fa0/3` | principal |
| D-04 | `SW-EMPAQ Gi0/1` | `core Fa0/4` | principal |
| D-05 | `SW-GUARD Gi0/1` | `core Fa0/5` | principal |
| D-06-R | `SW-GUARD Gi0/2` | `core Fa0/6` | **respaldo** (cost 40000) |
| D-07 | `SW-RECEP Gi0/1` | `core Fa0/7` | principal |
| D-08 | `SW-BASCU Gi0/1` | `core Fa0/8` | principal |
| D-09-R | `SW-BASCU Gi0/2` | `core Fa0/15` | **respaldo** (cost 40000) |

Total tras este paso: **24 cables**. Verificación: en `SW-CORE-MDF` deben estar ocupados `Gi0/1`, `Gi0/2`, `Fa0/1`–`Fa0/8`, `Fa0/13`, `Fa0/14`, `Fa0/15`, `Fa0/10`–`Fa0/12` (`Fa0/9` queda libre a propósito) y los `Fa0/1` de los 8 IDF.

# §4 — Paso 3: las 16 configuraciones IOS (las que realmente quedaron aplicadas)

> **Orden:** `R1-INTERVLAN` -> `SW-CORE-MDF` -> los 10 switches de acceso -> `ASA5505` -> `R1-EDGE` -> `ISP-A` -> `ISP-B`. Los bloques de abajo ya incluyen las correcciones C1–C6 (Anexo A): si los comparás con los archivos de `configs/`, ver esas diferencias. Pegá cada bloque entero en la CLI del equipo (abre en `configure terminal` y cierra con `end`).

## 4.1 R1-INTERVLAN (2911) — el gateway de las 7 VLANs

Corrección aplicada: la ruta por defecto va a **`172.16.0.2`** (el *inside* del firewall), no a `172.16.1.1` como decía el kit (ese next-hop no está conectado y la ruta no se instalaría).

```
enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
service password-encryption
hostname R1-INTERVLAN
no ip domain-lookup
username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
ip routing
interface Gi0/0
 no ip address
 no shutdown
interface Gi0/0.10
 encapsulation dot1Q 10
 ip address 10.10.10.1 255.255.255.0
 no shutdown
interface Gi0/0.11
 encapsulation dot1Q 11
 ip address 10.10.11.1 255.255.255.0
 no shutdown
interface Gi0/0.20
 encapsulation dot1Q 20
 ip address 10.10.20.1 255.255.255.0
 no shutdown
interface Gi0/0.30
 encapsulation dot1Q 30
 ip address 10.10.30.1 255.255.255.0
 no shutdown
interface Gi0/0.40
 encapsulation dot1Q 40
 ip address 10.10.40.1 255.255.255.0
 no shutdown
interface Gi0/0.50
 encapsulation dot1Q 50
 ip address 10.10.50.1 255.255.255.0
 no shutdown
interface Gi0/0.99
 encapsulation dot1Q 99
 ip address 10.10.99.1 255.255.255.0
 no shutdown
interface Gi0/1
 ip address 172.16.0.1 255.255.255.252
 no shutdown
ip route 0.0.0.0 0.0.0.0 172.16.0.2
ip dhcp excluded-address 10.10.10.1 10.10.10.59
ip dhcp pool V10
 network 10.10.10.0 255.255.255.0
 default-router 10.10.10.1
 dns-server 10.10.99.11 10.10.99.12
 domain-name papelmisionero.local
 range 10.10.10.100 10.10.10.199
 exit
ip dhcp excluded-address 10.10.11.1 10.10.11.59
ip dhcp pool V11
 network 10.10.11.0 255.255.255.0
 default-router 10.10.11.1
 dns-server 10.10.99.11 10.10.99.12
 domain-name papelmisionero.local
 range 10.10.11.100 10.10.11.199
 exit
ip dhcp excluded-address 10.10.20.1 10.10.20.59
ip dhcp pool V20
 network 10.10.20.0 255.255.255.0
 default-router 10.10.20.1
 dns-server 10.10.99.11 10.10.99.12
 domain-name papelmisionero.local
 range 10.10.20.100 10.10.20.199
 exit
ip dhcp excluded-address 10.10.40.1 10.10.40.59
ip dhcp pool V40
 network 10.10.40.0 255.255.255.0
 default-router 10.10.40.1
 dns-server 10.10.99.11 10.10.99.12
 domain-name papelmisionero.local
 range 10.10.40.100 10.10.40.199
 option 129 ip 10.10.99.10
 exit
ip ssh version 2
crypto key generate rsa modulus 1024
line con 0
 password PapelMisionero2026
 logging synchronous
line vty 0 4
 password PapelMisionero2026
 transport input ssh
 login local
```

**Verificación:** `show ip interface brief` -> `Gi0/0` con IP `unassigned` y las 7 subinterfaz `up/up` con `10.10.x.1`.

## 4.2 SW-CORE-MDF (3560-24PS) — L2 puro, raíz RSTP

```
enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
service password-encryption
hostname SW-CORE-MDF
no ip domain-lookup
username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
vlan 10
 name DATOS/ADMINISTRACION
vlan 11
 name DATOS GENERALES
vlan 20
 name PRODUCCION
vlan 30
 name CCTV
vlan 40
 name VOIP
vlan 50
 name WI-FI
vlan 99
 name GESTION
vlan 999
 name SIN-USO (NATIVE DE TRUNK)
no ip routing
interface Gi0/1
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,30,40,50,99
 no shutdown
interface Fa0/13
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,30,40,50,99
 no shutdown
 spanning-tree cost 40000
interface Fa0/1
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 11,30,40,50,99
 no shutdown
interface Fa0/2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 11,20,30,40,50,99
 no shutdown
interface Fa0/14
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 11,20,30,40,50,99
 no shutdown
 spanning-tree cost 40000
interface Fa0/3
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 11,30,40,50,99
 no shutdown
interface Fa0/4
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 11,30,40,50,99
 no shutdown
interface Fa0/5
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 11,30,40,50,99
 no shutdown
interface Fa0/6
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 11,30,40,50,99
 no shutdown
 spanning-tree cost 40000
interface Fa0/7
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 11,30,40,50,99
 no shutdown
interface Fa0/8
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 11,30,40,50,99
 no shutdown
interface Fa0/15
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 11,30,40,50,99
 no shutdown
 spanning-tree cost 40000
interface Gi0/2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,11,20,30,40,50,99
 no shutdown
interface Fa0/10
 switchport mode access
 switchport access vlan 99
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
interface Fa0/11
 switchport mode access
 switchport access vlan 99
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
interface Fa0/12
 switchport mode access
 switchport access vlan 99
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
interface Vlan99
 ip address 10.10.99.2 255.255.255.0
 no shutdown
ip default-gateway 10.10.99.1
spanning-tree mode rapid-pvst
spanning-tree vlan 10-99 priority 4096
ip ssh version 2
crypto key generate rsa modulus 1024
line con 0
 password PapelMisionero2026
line vty 0 4
 password PapelMisionero2026
 transport input ssh
 login local
```

**Verificación:** `show ip interface brief` -> **una sola** IP (`Vlan99 10.10.99.2`). Si aparece otra SVI o una ruta, quedó configuración de AE1.

## 4.3 Los 10 switches de acceso — plantilla + deltas

Todos comparten **la misma plantilla**. Sólo cambian: hostname, SVI, lista de VLANs, uplinks y el bloque de puertos de acceso. Plantilla base:

```
enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
service password-encryption
hostname <NOMBRE>
no ip domain-lookup
username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
spanning-tree mode rapid-pvst
vlan <lista según la tabla 4.3.1>
 name <nombre>
vlan 999
 name SIN-USO (NATIVE DE TRUNK)
interface Gi0/1
 description <uplink principal - ver tabla>
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan <lista>
 no shutdown
interface Vlan99
 ip address 10.10.99.<N> 255.255.255.0
 no shutdown
ip default-gateway 10.10.99.1
ip ssh version 2
crypto key generate rsa modulus 1024
line con 0
 password PapelMisionero2026
line vty 0 4
 password PapelMisionero2026
 transport input ssh
 login local
```

Puerto de acceso estándar (repetir por puerto, cambiando `vlan <X>` y la descripción):

```
interface Fa0/<n>
 description [PM-<ETIQUETA>] <tipo> - <dispositivo>
 switchport mode access
 switchport access vlan <X>
 switchport voice vlan 40
 spanning-tree portfast
 spanning-tree bpduguard enable
 power inline never
 no shutdown
```

Notas: los puertos de **PC e impresora** llevan `power inline never`; de **teléfono, cámara y AP**, `power inline auto`; los puertos de **cámara, AP e impresora NO llevan `switchport voice vlan 40`** (no son puestos de trabajo). Las descripciones usan la etiqueta `[PM-…]` de `06_TABLA_PUERTOS` (consigna 3).

### 4.3.1 Deltas por switch

| Switch | SVI | VLANs del switch | Uplink principal | Uplink respaldo (cost 40000) |
|---|---|---|---|---|
| SW-ADM-A | .21 | 10,30,40,50,99 | Gi0/1->core Gi0/1 | — (troncal a ADM-B: Gi0/2->ADM-B Gi0/1) |
| SW-ADM-B | .22 | 10,30,40,50,99 | Gi0/1->ADM-A Gi0/2 | Gi0/2->core Fa0/13 |
| SW-ACPIO | .23 | 11,30,40,50,99 | Gi0/1->core Fa0/1 | — |
| SW-PROD-A | .24 | 11,20,30,40,50,99 | Gi0/1->core Fa0/2 | — (troncal a PROD-B: Gi0/2->PROD-B Gi0/1) |
| SW-PROD-B | .25 | 11,20,30,40,50,99 | Gi0/1->PROD-A Gi0/2 | Gi0/2->core Fa0/14 |
| SW-CALID | .26 | 11,30,40,50,99 | Gi0/1->core Fa0/3 | — |
| SW-EMPAQ | .27 | 11,30,40,50,99 | Gi0/1->core Fa0/4 | — |
| SW-GUARD | .28 | 11,30,40,50,99 | Gi0/1->core Fa0/5 | Gi0/2->core Fa0/6 |
| SW-RECEP | .29 | 11,30,40,50,99 | Gi0/1->core Fa0/7 | — |
| SW-BASCU | .30 | 11,30,40,50,99 | Gi0/1->core Fa0/8 | Gi0/2->core Fa0/15 |

`allowed vlan` del trunk = la lista de VLANs de la tabla, **siempre sin la 999** (sólo es la nativa).

### 4.3.2 Puertos de acceso por switch

| Switch | Fa0/1–… | Contenido y VLAN |
|---|---|---|
| SW-ADM-A | 1–18 | 18 PC -> **V10** · 19–24: 6 teléfonos -> **V40** |
| SW-ADM-B | 1–14 | 14 teléfonos -> **V40** · 15–17: 3 impresoras -> **V10** · 18–21: 4 cámaras -> **V30** · 22–24: 3 AP -> **V50** |
| SW-ACPIO | 1–3 | 3 PC -> V11 · 4–6: 3 teléfonos -> V40 · 7: impresora -> V11 · 8–13: 6 cámaras -> V30 · 14–15: 2 AP -> V50 |
| SW-PROD-A | 1–6 | 6 PC -> **V20** · 7–11: 5 teléfonos -> V40 · 12: impresora -> V20 · 13: cámara -> V30 |
| SW-PROD-B | 1–9 | 9 cámaras -> V30 · 10–13: 4 AP -> V50 |
| SW-CALID | 1–6 | 6 PC -> V11 · 7–9: 3 teléfonos -> V40 · 10: impresora -> V11 · 11–12: cámaras -> V30 · 13: AP -> V50 |
| SW-EMPAQ | 1–3 | 3 PC -> V11 · 4–6: 3 teléfonos -> V40 · 7: impresora -> V11 · 8–11: 4 cámaras -> V30 · 12–13: 2 AP -> V50 |
| SW-GUARD | 1–2 | 2 PC -> V11 · 3–4: 2 teléfonos -> V40 · 5–6: cámaras -> V30 · 7: AP -> V50 |
| SW-RECEP | 1–2 | 2 PC -> V11 · 3–4: 2 teléfonos -> V40 · 5: impresora -> V11 · 6–8: cámaras -> V30 · 9: AP -> V50 |
| SW-BASCU | 1 | PC -> V11 · 2: teléfono -> V40 · 3–4: cámaras -> V30 |

Los nombres exactos de cada puerto están en `03_MAPA_PUERTOS_AE2.csv` (puerto, nombre, etiqueta, IP).

## 4.4 ASA5505 -> Router 2811 con política de firewall en IOS

> Sustituto del ASA (§1.1-1). Reemplaza el `configs/ASA5505.txt` (CLI ASA) por su equivalente IOS. **No hacer NAT acá**: el NAT de salida lo hace `R1-EDGE` (consigna 8) y la publicación también quedó en el edge (C6).

```
enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
service password-encryption
hostname ASA-MDF
no ip domain-lookup
username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
ip routing
ip access-list extended FW-OUT-IN
 permit icmp any any echo-reply
 permit icmp any any unreachable
 permit tcp any host 10.10.99.11 eq www
 permit tcp any host 10.10.99.11 eq ftp
 deny ip any any
interface FastEthernet0/0
 ip address 172.16.1.1 255.255.255.252
 ip access-group FW-OUT-IN in
 no shutdown
interface FastEthernet0/1
 ip address 172.16.0.2 255.255.255.252
 no shutdown
ip route 10.10.0.0 255.255.0.0 172.16.0.1
ip route 0.0.0.0 0.0.0.0 172.16.1.2
ip ssh version 2
crypto key generate rsa modulus 1024
line con 0
 password PapelMisionero2026
line vty 0 4
 password PapelMisionero2026
 transport input ssh
 login local
```

`Fa0/0` = outside (hacia `R1-EDGE`), `Fa0/1` = inside (hacia `R1-INTERVLAN`). La política sólo permite el retorno de ICMP y Web/FTP al servidor de archivos: el resto lo bloquea el `deny` implícito.

## 4.5 R1-EDGE (2911) — borde, PAT y publicación

Correcciones aplicadas (C1, C4, C6): **marcas `ip nat inside/outside`** (sin ellas el NAT no traduce), **wildcard `0.0.255.255`** en la ACL (con `0.0.255.0` sólo matcheaba hosts terminados en `.0`) y la **publicación `203.0.113.3`** como static NAT en este equipo (el /29 está conectado acá; en el firewall-sustituto esa IP no respondería ARP).

```
enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
service password-encryption
hostname R1-EDGE
no ip domain-lookup
username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
interface Gi0/0
 ip nat inside
 ip address 172.16.1.2 255.255.255.252
 no shutdown
interface Gi0/1
 ip nat outside
 ip address 203.0.113.2 255.255.255.248
 no shutdown
interface Gi0/2
 ip nat outside
 ip address 198.51.100.2 255.255.255.248
 no shutdown
ip route 10.10.0.0 255.255.0.0 172.16.1.1
ip route 0.0.0.0 0.0.0.0 203.0.113.1
ip route 0.0.0.0 0.0.0.0 198.51.100.1 20
ip nat inside source list RED-LOCAL interface Gi0/1 overload
ip nat inside source list RED-LOCAL interface Gi0/2 overload
ip access-list extended RED-LOCAL
 permit ip 10.10.0.0 0.0.255.255 any
 deny ip any any
ip nat inside source static tcp 10.10.99.11 80 203.0.113.3 80
ip nat inside source static tcp 10.10.99.11 21 203.0.113.3 21
ip ssh version 2
crypto key generate rsa modulus 1024
line con 0
 password PapelMisionero2026
line vty 0 4
 password PapelMisionero2026
 transport input ssh
 login local
```

**Verificación:** `show ip nat translations` con un ping en curso -> traducción activa por `Gi0/1` (carrier A, principal); la ruta por defecto de distancia 20 queda como respaldo (`show ip route 0.0.0.0`).

## 4.6 ISP-A / ISP-B (2811) — carriers

Correcciones aplicadas (C1, C3): marcas NAT y `network`/wildcard completos (el kit escribía `network 192.168.101 255.255.255.0`, que IOS expande mal). Sólo cambian hostname y subred entre A y B:

```
enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
service password-encryption
hostname ISP-A
no ip domain-lookup
ip dhcp pool ISP-A-LAN
 network 192.168.101.0 255.255.255.0
 default-router 192.168.101.1
 dns-server 8.8.8.8
 exit
interface Fa0/0
 ip nat outside
 ip address 203.0.113.1 255.255.255.248
 no shutdown
interface Fa0/1
 ip nat inside
 ip address 192.168.101.1 255.255.255.0
 no shutdown
ip route 0.0.0.0 0.0.0.0 203.0.113.2
ip nat inside source list ISP-A-ACL interface Fa0/0 overload
ip access-list extended ISP-A-ACL
 permit ip 192.168.101.0 0.0.0.255 any
 deny ip any any
line vty 0 4
 password PapelMisionero2026
 login
```

Para **ISP-B**: `hostname ISP-B`, `network 192.168.102.0`, `default-router 192.168.102.1`, `ip address 198.51.100.1 255.255.255.248` en `Fa0/0`, `192.168.102.1` en `Fa0/1`, `ip route 0.0.0.0 0.0.0.0 198.51.100.2`, ACL `ISP-B-ACL` con `192.168.102.0 0.0.0.255`.

# §5 — Paso 4: servers e hosts ISP (configuración de escritorio)

GUI: *Config -> IP Configuration* (o la herramienta MCP `configurePcIp`):

| Equipo | IP | Máscara | Gateway | DNS |
|---|---|---|---|---|
| `SRV-ARCHIVOS` | 10.10.99.11 | 255.255.255.0 | 10.10.99.1 | 10.10.99.11 |
| `SRV-CORREO` | 10.10.99.12 | 255.255.255.0 | 10.10.99.1 | 10.10.99.11 |
| `CALL-AGENT` | 10.10.99.10 | 255.255.255.0 | 10.10.99.1 | 10.10.99.11 |
| `PC-ISP-A` | 192.168.101.10 | 255.255.255.0 | 192.168.101.1 | 8.8.8.8 |
| `PC-ISP-B` | 192.168.102.10 | 255.255.255.0 | 192.168.102.1 | 8.8.8.8 |

Los servicios de los servers (HTTP/DNS/FTP/EMAIL) se activan en *Services* (fuera del alcance del build automático, manual en GUI).

# §6 — Paso 5: los 135 equipos finales

1. **Cablear primero, configurar después**, switch por switch, en el orden `03_MAPA_PUERTOS_AE2.csv`.
2. **Orden recomendado de prueba:** en un solo switch (p. ej. `SW-EMPAQ`) probá 1 PC, 1 teléfono, 1 impresora, 1 cámara y 1 AP; cuando los 5 funcionen, repetí en los otros nueve.

| Tipo (sustitución) | Cuántos | Conexión IP | Configuración |
|---|---|---|---|
| PC `PC-*` (PC-PT) | 41 | DHCP | *Desktop -> IP Configuration -> DHCP* (pool V10/V11/V20 según edificio) |
| Teléfono `TEL-*` (**PC-PT**, §1.1-4) | 39 | DHCP | igual que PC; obtiene 10.10.40.x (pool V40 con `option 129`) |
| Impresora `IMPR-*` (Printer-PT) | 8 | Estática | `IMPR-ADM-01/02/03` = 10.10.10.51/.52/.53 · `IMPR-ACPIO-01` = 10.10.11.31 · `IMPR-CALID-01` = 10.10.11.41 · `IMPR-EMPAQ-01` = 10.10.11.51 · `IMPR-PROD-01` = 10.10.20.51 · `IMPR-RECEP-01` = 10.10.11.61 (gateway = `.1` de su VLAN, DNS 10.10.99.11) |
| Cámara `CAM-*` (**PC-PT**, §1.1-5) | 33 | Estática | `10.10.30.10`–`.42` en orden de edificio: Adm 4 · Acopio 6 · Prod 10 · Calidad 2 · Empaque 4 · Guardias 2 · Recepción 3 · Básculas 2 — gateway **10.10.30.1**, DNS 10.10.99.11 |
| AP `AP-*` (**PC-PT**, §1.1-6) | 14 | Estática | `10.10.50.10`–`.23` en orden de edificio: Adm 3 · Acopio 2 · Prod 4 · Calidad 1 · Empaque 2 · Guardias 1 · Recepción 1 — gateway **10.10.50.1**, DNS 10.10.99.11 |

Cableado: **straight** de cada equipo al `Fa0/x` que indica el CSV. Si una PC no toma IP: revisá que el puerto esté en la VLAN correcta y que el pool del router esté aplicado (§4.1).

# §7 — Paso 6: verificación

## 7.1 Comandos CLI (GUI de PT)

| Qué | Dónde | Esperado |
|---|---|---|
| `show cdp neighbors` | SW-CORE-MDF | 16 vecinos (11 uplinks + R1-INTERVLAN + 3 servers; GUARD y BASCU duplicados) |
| `show ip interface brief` | R1-INTERVLAN | `Gi0/0` unassigned + 7 subinterfaz `up/up` |
| `show ip interface brief` | SW-CORE-MDF | sólo `Vlan99 10.10.99.2` |
| `show interfaces trunk` | core, `Gi0/2` | allowed `10,11,20,30,40,50,99`, nativa 999 |
| `show spanning-tree` | SW-GUARD / SW-BASCU / SW-ADM-B / SW-PROD-B | exactamente **4 alternate** (uno por equipo), puerto de respaldo bloqueado |
| `show ip dhcp binding` | R1-INTERVLAN | una lease por equipo DHCP |
| `ping 192.168.101.10` | PC de planta | responde (NAT + carriers) |
| `ssh netadmin@10.10.99.22` | PC-ADM-01 | entra a SW-ADM-B (pasos del `08_PLAN_PRUEBAS`) |

## 7.2 Pruebas por PDU (simulación)

Protocolo establecido en el build (atribución limpia y estable):

1. `stepSimulation reset` -> 2. `sendPdu` **un solo par** -> 3. **modo realtime ~45 s** (el DHCP y el ARP de los hosts se resuelven acá; en modo simulación los hosts DHCP ni tienen IP y PT rechaza el PDU con `ADD_PDU_ERROR=31`) -> 4. volver a simulación y leer `getPduResults` filtrando ICMP: los frames nuevos son del par probado.

Pares mínimos (los que se validaron en el build): `SRV-ARCHIVOS->SRV-CORREO` (L2 V99) · `SRV-ARCHIVOS->PC-ADM-01` (V99->V10, router-on-a-stick) · `CAM-BASCU-01->SRV-ARCHIVOS` (V30->V99 desde el IDF más lejano) · corte de un principal y reenvío por el respaldo (`removeLink` -> esperar reconvergencia STP de 2–6 s -> PDU -> reconectar).

# §8 — Paso 7: si querés cambiar un dispositivo

Ver §1.3 (procedimiento) y el invariante de recuento **156/159**. En resumen: quitar cables -> borrar equipo -> crear el real con el mismo nombre -> recablear al mismo puerto -> reaplicar IP -> repetir las pruebas del §7.

# Anexo A — Correcciones aplicadas al kit (C1–C6)

| # | Bug del archivo del kit | Corrección en este tutorial | Motivo |
|---|---|---|---|
| C1 | `ip nat inside source list …` sin marcas en las interfaces | `ip nat inside/outside` agregados (R1-EDGE e ISPs) | sin las marcas el NAT no traduce |
| C2 | default route de `R1-INTERVLAN` -> `172.16.1.1` | -> **`172.16.0.2`** | `172.16.1.1` no está conectada al router: la ruta no se instala |
| C3 | `network 192.168.101 255.255.255.0` y wildcard `0.0.0.0` (ISPs) | `network 192.168.101.0 …` y `0.0.0.255` | el shorthand se expande mal; el wildcard dejaba un solo host |
| C4 | ACL NAT `10.10.0.0 0.0.255.0` (R1-EDGE) | `0.0.255.255` | sólo matcheaba hosts terminados en `.0` |
| C5 | sin claves RSA en ningún equipo | `crypto key generate rsa modulus 1024` en los 16 | sin claves no hay SSH (paso 10 del plan) |
| C6 | publicación `203.0.113.3` en el ASA | static NAT en **R1-EDGE** | el /29 vive en el edge; el sustituto del ASA no respondería ARP por esa IP |
| C7 | comentarios `!` y banner multilinea | omitidos al pegar | sólo cosmético |

Discrepancia interna del kit resuelta a favor del CSV: las IPs de cámaras/AP se toman de la columna `ip` de `03_MAPA_PUERTOS_AE2.csv` (`10.10.30.10–.42` y `10.10.50.10–.23`), como indica `ENDPOINTS.md`.
