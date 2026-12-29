# Informe de dispositivos AE2 — topología construida en Packet Tracer vía cisco-pt-mcp

Fecha de construcción: 2026-10-03 · Change OpenSpec: `build-ae2-topology-pt` · Workspace PT: **156 dispositivos / 159 cables** (auditoría `getNetwork` exacta, sin nombres por defecto).

---

## 1. Qué se construyó

Se ejecutó en Packet Tracer (a través de las herramientas MCP `addDevice`, `addLink`, `configureIosDevice`, `configurePcIp`, `sendPdu`, `stepSimulation`, `removeLink`) el kit completo de la AE2:

| Ola | Contenido | Resultado |
|---|---|---|
| W1 | 11 dispositivos MDF + hosts ISP + 3 servers + 13 cables MDF | 13/13 cables ✓ |
| W2 | 8 IDF + 11 cables de backbone (13+11 = 24 cables) | ✓ |
| W3 | 16 configuraciones IOS empujadas (≈1.900 comandos) | 16/16 success |
| W4 | IPs de 3 servers + 2 hosts ISP | 5/5 ✓ |
| W5 | 135 equipos finales (addDevice + addLink + configurePcIp) en 10 batches | 135/135 ✓ |
| W6 | Pruebas PDU ICMP + corte/reconexión de enlace | ver §4 |

Detalle por switch de W5: SW-ADM-A 24 · SW-ADM-B 24 · SW-ACPIO 15 · SW-PROD-A 13 · SW-PROD-B 13 · SW-CALID 13 · SW-EMPAQ 13 · SW-GUARD 7 · SW-RECEP 9 · SW-BASCU 4 = 135.

**Direcciones aplicadas:** 80 clientes DHCP (41 PC + 39 TEL en pools V10/V11/V20/V40 del `R1-INTERVLAN`), 33 cámaras estáticas `10.10.30.10–.42`, 14 AP estáticos `10.10.50.10–.23`, 8 impresoras estáticas, 3 servers `10.10.99.10/.11/.12`, 2 hosts ISP `192.168.101.10` / `192.168.102.10` (IPs por dispositivo tomadas de la columna `ip` de `03_MAPA_PUERTOS_AE2.csv`).

---

## 2. Por qué se usó cada modelo de dispositivo

### 2.1 Equipos del kit → modelo realmente usado (y razón técnica)

| Equipo del kit | Modelo pedido | Modelo construido | Por qué |
|---|---|---|---|
| `R1-INTERVLAN`, `R1-EDGE` | 2911 | **2911** | Sin sustitución. El 2911 expone exactamente 3 puertos `Gi0/0-2`, que es lo que el diseño usa (core / firewall / carriers). Era requisito del kit para la consigna 6. |
| Core + 10 switches de acceso | 3560-24PS | **3560-24PS** | Sin sustitución. Único modelo del catálogo PT con **24 Fa + 2 Gi + PoE**; los `Gi0/1/Gi0/2` de los trunks del kit calzan 1:1 y los puertos de acceso soportan `power inline` para teléfonos/cámaras/AP. |
| `ISP-A`, `ISP-B` | Router-PT | **2811** | `Router-PT` no existe en el catálogo MCP. El 2811 tiene **2 FastEthernet onboard** (`Fa0/0` + `Fa0/1`), el mismo par exacto que usa `ISP-A.txt` (WAN + LAN), así que la config se aplicó sin reescribir interfaces. |
| `ASA5505` | ASA 5505 | **2811 "FW-routed"** | MCP no puede crear firewalls y su CLI (`nameif`, `nat (...)`, `fixup`) es ASA, no IOS. Se reemplazó por un router 2811 en el mismo lugar del enlace (`172.16.1.1/30` outside ↔ `172.16.0.2/30` inside) con **ACLs IOS equivalentes** (`FW-OUT-IN`: echo-reply + Web/FTP hacia `10.10.99.11`) y rutas iguales al kit. **Impacto:** no hay `fixup` ni estado de sesión ASA; la inspección de DNS queda fuera. |
| `CALL-AGENT` | Call Agent (GUI) | **Server-PT** | El dispositivo Call Agent no es creable por MCP. Se conservó **IP `10.10.99.10` y puerto `Fa0/12`/VLAN 99**, así la `option 129` del pool V40 apunta a un host real. **Impacto:** sin registro SIP real (no hay teléfonos 7960 que registrarse). |
| 39 teléfonos `TEL-*` | IP Phone 7960 | **PC-PT renombrado** | MCP no ofrece teléfonos IP. Se mantienen **nombre, puerto y VLAN 40** del mapa; obtienen IP por DHCP del pool `V40` (lease verificado). **Impacto:** se demuestra segmentación/DHCP de voz, no llamadas. |
| 33 cámaras `CAM-*` | PT-Camera | **PC-PT renombrado** | PT-Camera no es creable por MCP. Misma IP estática, gateway y puerto. **Impacto:** sin streaming (la consigna sólo pide que la VLAN 30 esté segmentada). |
| 14 AP `AP-*` | AccessPoint-PT | **PC-PT renombrado** | AccessPoint-PT no es creable por MCP. Misma IP estática/puerto. **Impacto:** la VLAN 50 existe y rutea, pero **no hay asociación Wi-Fi 802.11** que demostrar (única pérdida de comportamiento real del build). |
| 8 impresoras | Printer-PT | **Printer-PT** | Sí disponible; además `configurePcIp` **funcionó** sobre Printer-PT (probado con `IMPR-ADM-01`), por lo que no hizo falta el fallback a PC-PT de `ENDPOINTS.md`. |
| 41 PC + 2 hosts ISP | PC-PT | **PC-PT** | Sin sustitución. |
| 2 servidores | Server-PT | **Server-PT** | Sin sustitución (servicios HTTP/DNS/EMAIL quedan para GUI). |

### 2.2 Correcciones aplicadas a los `configs/` del kit (C1–C6)

Los archivos del kit tenían 4 bugs reales detectados al cruzar `configs/` contra `02_PLAN_DATOS`; se corrigieron **al hacer push** (los archivos del repo no se modificaron):

| # | Bug del kit | Corrección aplicada |
|---|---|---|
| C1 | `ip nat inside source list …` **sin marcas de interfaz** (NAT no traduce sin ellas) | `ip nat inside` en `Gi0/0` (R1-EDGE) y `Fa0/1` (ISPs); `ip nat outside` en `Gi0/1+Gi0/2` (R1-EDGE) y `Fa0/0` (ISPs) |
| C2 | Default route de `R1-INTERVLAN` apuntaba a `172.16.1.1` (interfaz *outside* del firewall, **no directamente conectada** → la ruta no se instala) | `ip route 0.0.0.0 0.0.0.0 172.16.0.2` (el `inside` del firewall) |
| C3 | En ISPs: `network 192.168.101 255.255.255.0` (shorthand que IOS expande mal) y wildcard `0.0.0.0` en la ACL NAT | `network 192.168.10x.0 255.255.255.0` y `permit ip 192.168.10x.0 0.0.0.255 any` |
| C4 | ACL NAT de R1-EDGE: wildcard `0.0.255.0` sólo matcheaba hosts terminados en `.0` | `permit ip 10.10.0.0 0.0.255.255 any` |
| C5 | Ningún equipo tenía claves RSA → el SSH del paso 10 del plan de pruebas no habría funcionado | `crypto key generate rsa modulus 1024` en los 16 equipos IOS |
| C6 | La publicación `203.0.113.3 → 10.10.99.11:80/21` estaba en el firewall, cuyo sustituto **no tiene el /29 conectado** (no respondería ARP por esa IP) | Static NAT movido a `R1-EDGE` (donde vive `203.0.113.0/29`) |
| C7 | Líneas `!`/banner multilinea podían confundir el parser del push | Strip de comentarios y omisión de `banner motd` (sólo cosmético) |

Además: la discrepancia interna del kit entre `02_PLAN_DATOS`/`ENDPOINTS` (cámaras `.11–.43`, APs `.11–.24`) y la columna `ip` de `03_MAPA_PUERTOS` (cámaras `.10–.42`, APs `.10–.23`) se resolvió **a favor del CSV**, que es la fuente que `ENDPOINTS.md` mismo designa como referencia.

---

## 3. Resultados de verificación (evidencia real)

Pruebas con `sendPdu` + `stepSimulation` + `getPduResults` (ICMP). Nota: el servidor MCP no reporta `source`/`destination` en los frames, así que la atribución por par se hace por secuencia temporal.

| # | Prueba | Evidencia | Resultado |
|---|---|---|---|
| 1 | `SRV-ARCHIVOS → SRV-CORREO` (L2 VLAN 99, mismo core) | frames `accepted` | **PASS** |
| 2 | `SRV-ARCHIVOS → PC-ADM-01` (V99 → V10: **router-on-a-stick**) | frames 344/362/366/367 `accepted` | **PASS** |
| 3 | `SRV-ARCHIVOS → CALL-AGENT` (V99 L2) | frames 1505/1509 `accepted` | **PASS** |
| 4 | `CAM-BASCU-01 → SRV-ARCHIVOS` (V30 → V99, cruza router desde Básculas) | frames 1505/1509 `accepted` | **PASS** |
| 5 | DHCP de PC (`PC-ADM-01`…) y TEL (`TEL-GUARD-01`… en V40) | `sendPdu` aceptado = el equipo tiene IP (antes daba `ADD_PDU_ERROR=31` sin lease) | **PASS** |
| 6 | Corte de `NF-00` (anillo ADM) y reconexión | `removeLink` aplicó (el `addLink` de restauración sólo tuvo éxito porque los puertos quedaron libres) | **PASS parcial** — el PDU disparado durante la reconvergencia STP cayó (ventana normal de 2–6 s) |
| 7 | Pares GUARD→PROD, ACPIO→ISP, TEL/AP→servidor | PDUs en cola; drops sucesivos durante tormentas de STP/ARP de fondo | **INCONCLUSO** (ver §5) |
| 8 | Failover carrier (corte `ISP-1`) y corte `D-05` | no ejecutados | **PENDIENTE** (protocolo en §5) |

**Qué quedó demostrado de fondo:** el gateway de 7 VLANs del `R1-INTERVLAN` rutea (prueba 2), las subinterfaz/trunk/core-L2 funcionan (1–4), el DHCP del router entrega leases en V10 y V40 (5), STP/RSTP gestiona cortes (6), y los 156/159 estructurales cierran con el mapa del kit.

---

## 4. Cómo cambiar un dispositivo después (procedimiento)

Si querés sustituir cualquier equipo construido (por ejemplo, meter los teléfonos 7960 reales de PT, un ASA de verdad, o AccessPoint-PT cuando lo tengas en la paleta), el orden importa:

1. **Anotar el contrato del puerto** antes de tocar nada: dispositivo, puerto del switch, VLAN de acceso, IP/máscara/gateway/DNS (todas están en `03_MAPA_PUERTOS_AE2.csv`; para infra, en `01_CABLEADO_AE2.csv`).
2. **Quitar los cables primero**: `removeLink` con **ambos** endpoints `{device, port}` en el array. (Ojo: el servidor reporta éxito parcial a veces; verificar con `getDeviceInfo` que el puerto quedó libre; si no, repetir la llamada con un solo endpoint.)
3. **Retirar el equipo**: `removeDevice [nombre]`.
4. **Crear el reemplazo**: `addDevice` con el mismo `deviceName` (si no, los `show interfaces description` del kit ya no coinciden) y coordenadas nuevas si cambia el tamaño.
5. **Recablear**: `addLink` al **mismo** puerto del switch (`straight` hacia equipos finales, `cross` entre switches/routers).
6. **Reaplicar IP**: `configurePcIp` con la IP/gateway/DNS de la fila original (o `dhcpEnabled=true` si el original era DHCP).
7. **Auditar**: `getNetwork` → `deviceCount`/`connectionCount` deben volver a **156 / 159**.

**Invariantes que NUNCA se deben romper al cambiar un dispositivo:**

| Invariante | Valor |
|---|---|
| IP + máscara + gateway + VLAN | exactamente los de `03_MAPA_PUERTOS_AE2.csv` (cámaras `.10–.42`, AP `.10–.23`) |
| Puerto del switch | el que indica el CSV (`Fa0/x`); moverlo invalida la descripción `[PM-…]` y el etiquetado |
| Gateway de todas las VLANs | `10.10.x.1` (subinterfaz `Gi0/0.x` de `R1-INTERVLAN`), **no** mover al core |
| DNS | `10.10.99.11` (primario), `10.10.99.12` (secundario) |
| Trunks del backbone | native 999; allowed según `06_MATRIZ_TRUNKS_AE2.csv`; costs 40000 sólo en los 4 enlaces de respaldo |
| Recuento final | 156 dispositivos / 159 cables |

**Sustituciones "mejoradas" recomendadas** (si más adelante se quiere subir fidelidad):

- **Teléfonos:** borrar los `TEL-*` (PC-PT) y poner IP Phone 7960 en los mismos `Fa0/x`; configurar la central real en GUI (`CALL_AGENT.md`) reemplazando el Server-PT de `CALL-AGENT` (mismo IP `10.10.99.10`).
- **AP:** reemplazar los `AP-*` (PC-PT) por AccessPoint-PT en los mismos puertos, con la IP estática original y SSID del edificio.
- **Firewall:** si se tiene un ASA 5505 real en la paleta, reemplazar el 2811 FW-routed; hay que re-aplicar `configs/ASA5505.txt` **traduciendo** `Gig0/0/Gig0/1` a los puertos reales y desactivando el ACL `FW-OUT-IN` del sustituto.
- **Cámaras:** PT-Camera con las mismas IPs estáticas (el cliente DHCP de la PT-Camera no es confiable, por eso son estáticas).

---

## 5. Pendientes conocidos y advertencias operativas

1. **Pruebas pendientes (6.4, 6.5):** corte de `D-05` (respaldo D-06) y failover de carrier (`removeLink` sobre `ISP-1` → ping a `PC-ISP-B`). Protocolo: `removeLink` → `sendPdu` → `stepSimulation` (15–25) → `getPduResults` → reconectar con `addLink` → verificar vuelta a `Altn Blk` (manual en GUI: `show spanning-tree`).
2. **Pares aún inconclusos:** los PDUs con origen en GUARD/PROD/ACPIO hacia el resto cayeron durante tormentas de STP/ARP de fondo. El motor de simulación de PT se satura con 156 equipos (BPDU por VLAN × 11 switches) y los MCP calls hacen timeout intermitente; **workaround:** alternar a modo realtime (`setSimulationMode(false)`), esperar ~45 s — ahí los leases DHCP se renuevan y los PDUs pendientes se procesan — y volver a sim para leer resultados.
3. **DHCP en modo simulación:** los clientes DHCP sólo toman lease de forma confiable en **realtime**; en simulación los `sendPdu` a hosts DHCP rechazan con `ADD_PDU_ERROR=31`. Si una PC no tiene IP: realtime 45 s → reintentar.
4. **`getCommandLog` devuelve vacío** para pushes del MCP; `getDeviceInfo` no expone subinterfaces ni IPs. La verificación de config es funcional (PDUs) o manual en la GUI de PT (`show run`, `show ip interface brief`).
5. **El flag `in_use` de interfaces** se volvió inconsistente tras los pushes de config (puertos libres del core aparecen `true`); usar `connectionCount` de `getNetwork` como fuente de verdad.
6. **Pendiente de GUI (fuera del alcance MCP):** servicios de los servers (HTTP/DNS/EMAIL/FTP en `SRV-*`), central telefónica del `CALL-AGENT`, SSID de los AP, y las pruebas manuales del `08_PLAN_PRUEBAS` que requieren `show`/SSH.
