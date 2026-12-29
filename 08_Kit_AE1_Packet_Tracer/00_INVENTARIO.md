# 00 — Inventario de equipos y guía de armado en Packet Tracer

Generado por `tools/generar_kit.py`. Las cantidades salen de la Tabla IV y la Tabla VII del informe. Los nombres de dispositivo son los que tenés que poner en Packet Tracer (*Config → Global Settings → Display Name*).

## 1. Equipos de red

| # | Nombre en PT | Modelo en PT | Cant. | Ubicación sugerida (x,y) | Archivo de config |
|---|---|---|---|---|---|
| 1 | `ISP-A` | Router-PT | 1 | (120, 240) | `configs/ISP-A.txt` |
| 2 | `ISP-B` | Router-PT | 1 | (120, 340) | `configs/ISP-B.txt` |
| 3 | `R1-EDGE` | Cisco 2911 | 1 | (300, 290) | `configs/R1-EDGE.txt` |
| 4 | `ASA5505` | Cisco ASA 5505 | 1 | (440, 290) | `configs/ASA5505.txt` |
| 5 | `SW-CORE-MDF` | Cisco 3560-24PS | 1 | (560, 220) | `configs/SW-CORE-MDF.txt` |
| 6 | `SW-ADM-A` | Cisco 3560-24PS PoE+ | 1 | (560, 300) | `configs/SW-ADM-A.txt` |
| 7 | `SW-ADM-B` | Cisco 3560-24PS PoE+ | 1 | (330, 300) | `configs/SW-ADM-B.txt` |
| 8 | `SW-ACPIO` | Cisco 3560-24PS PoE+ | 1 | (1000, 100) | `configs/SW-ACPIO.txt` |
| 9 | `SW-PROD-A` | Cisco 3560-24PS PoE+ | 1 | (1000, 240) | `configs/SW-PROD-A.txt` |
| 10 | `SW-PROD-B` | Cisco 3560-24PS PoE+ | 1 | (770, 240) | `configs/SW-PROD-B.txt` |
| 11 | `SW-CALID` | Cisco 3560-24PS PoE+ | 1 | (1000, 380) | `configs/SW-CALID.txt` |
| 12 | `SW-EMPAQ` | Cisco 3560-24PS PoE+ | 1 | (1000, 520) | `configs/SW-EMPAQ.txt` |
| 13 | `SW-GUARD` | Cisco 3560-24PS PoE+ | 1 | (1000, 660) | `configs/SW-GUARD.txt` |
| 14 | `SW-RECEP` | Cisco 3560-24PS PoE+ | 1 | (1000, 800) | `configs/SW-RECEP.txt` |
| 15 | `SW-BASCU` | Cisco 3560-24PS PoE+ | 1 | (1000, 940) | `configs/SW-BASCU.txt` |
| 16 | `SRV-ARCHIVOS` | Server-PT | 1 | (500, 470) | — (se configuran por GUI) |
| 17 | `SRV-CORREO` | Server-PT | 1 | (620, 470) | — (se configuran por GUI) |
| 18 | `CALL-AGENT` | Call Agent | 1 | (740, 470) | — (se configuran por GUI) |

**Total de equipos de red: 18** — 1 router de borde, 1 firewall, 1 switch core, 10 switches de acceso, 2 carriers modelados, 2 servidores y 1 central IP emulada. A esto se le suman los 137 equipos finales de la sección 2.

## 2. Equipos finales

| Tipo | Dispositivo en PT | Cant. | Nombre en PT | VLAN | Direccionamiento |
|---|---|---|---|---|---|
| PC | PC-PT (*End Devices*) | 41 | `PC-ADM-01`, `PC-ACPIO-01`, … | V10 / V11 / V20 | por DHCP |
| Teléfono IP | IP Phone 7960 (*End Devices*) | 39 | `TEL-ADM-01`, `TEL-PROD-01`, … | V40 | por DHCP + Call Agent |
| Cámara IP | PT-Camera (*End Devices*) | 33 | `CAM-ADM-01`, `CAM-PROD-01`, … | V30 | IP estática 10.10.30.11–43 |
| AP Wi-Fi | AccessPoint-PT (*Wireless Devices*) | 14 | `AP-ADM-01`, `AP-PROD-01`, … | V50 | IP estática 10.10.50.11–24 |
| Impresora | Printer-PT (*End Devices*) | 8 | `IMPR-ADM-01`, `IMPR-PROD-01`, … | V10 / V11 / V20 | IP estática |
| Host de Internet | PC-PT | 2 | `PC-ISP-A`, `PC-ISP-B` | — | 192.168.101.10 / 192.168.102.10 |

**Total de equipos finales: 137** (135 activos + 2 de prueba de Internet).

## 3. Orden de armado sugerido

1. Arrancá por el **MDF**: `R1-EDGE`, `ASA5505`, `SW-CORE-MDF`, `SW-ADM-A`, `SW-ADM-B`, los dos servidores y el Call Agent. Cableá entre ellos con las filas `NF-*` de `01_CABLEADO.csv`.
2. Sumá los dos carriers (`ISP-A` e `ISP-B`) y sus PCs de prueba (filas `ISP-*`).
3. Agregá los **7 IDF** con su enlace de fibra al core (filas `D-01` a `D-08`) y los troncales internos `NF-00B` (SW-ADM-A↔SW-ADM-B y SW-PROD-A↔SW-PROD-B).
4. Recién entonces cableá los 135 equipos finales, switch por switch y en el orden de `03_MAPA_PUERTOS.csv` (todas las PC de un switch, después los teléfonos, luego impresoras, cámaras y AP).
5. Pegá las configuraciones: primero `SW-CORE-MDF.txt`, después los 10 switches de acceso, luego `R1-EDGE.txt` y `ASA5505.txt`, y por último los carriers.
6. Configurá por GUI los servidores, el Call Agent, los AP, las cámaras y los teléfonos siguiendo `configs/ENDPOINTS.md` y `configs/CALL_AGENT.md`.
7. Ejecutá `04_PLAN_PRUEBAS.md` de punta a punta.

## 4. Nota sobre Administración y Producción (48 y 26 puertos)

La Tabla VII del informe asigna un switch de **48 puertos** a Administración (18 PC + 20 teléfonos + 3 impresoras + 4 cámaras + 3 AP = 48 exactos) y otro de 48 a Producción (26 puertos usados). El modelo `Cisco 3560-24PS` de Packet Tracer tiene 24 puertos, así que el kit implementa cada uno con **dos bancos de 24p** unidos por un troncal dentro del mismo rack:

| Switch | Puertos | Contenido |
|---|---|---|
| `SW-ADM-A` | 24 | 18 PC, 6 TEL |
| `SW-ADM-B` | 24 | 14 TEL, 3 IMPR, 4 CAM, 3 AP |
| `SW-PROD-A` | 13 | 6 PC, 5 TEL, 1 IMPR, 1 CAM |
| `SW-PROD-B` | 13 | 9 CAM, 4 AP |

Si tu Packet Tracer tiene un modelo de 48p con PoE+ (por ejemplo `Cisco 3560-48PS`), podés reemplazar los dos bancos por un solo switch: los puertos `Fa0/1..Fa0/24` de un banco más los del otro pasan a ser `Fa0/1..Fa0/48`, y el troncal interno desaparece. El resto de la configuración no cambia.
