# 02 — Plan de datos: direccionamiento, VLANs, DHCP y rutas

Todo lo que está acá está configurado en `configs/` y es verificable con `04_PLAN_PRUEBAS.md`.
Los prefijos son `/24` salvo los enlaces punto a punto, que son `/30` y `/29`.

---

## 1. VLANs y subredes (Tabla II del informe)

| VLAN | Nombre | Subnet | Gateway (en el core) | Trunk en | DHCP | Quién la usa |
|---|---|---|---|---|---|---|
| 10 | Datos/Administración | 10.10.10.0/24 | 10.10.10.1 | sólo `SW-ADM-A` y `SW-ADM-B` | .100–.199 | 18 PC, 20 teléfonos, 3 impresoras, 4 cámaras, 3 AP |
| 11 | Datos Generales | 10.10.11.0/24 | 10.10.11.1 | los 6 IDF con PC | .100–.199 | 17 PC, 19 teléfonos, 5 impresoras, 11 cámaras, 6 AP |
| 20 | Producción | 10.10.20.0/24 | 10.10.20.1 | `SW-PROD-A`, `SW-PROD-B` | .100–.199 | 6 PC, 5 teléfonos, 1 impresora, 10 cámaras, 4 AP |
| 30 | CCTV | 10.10.30.0/24 | 10.10.30.1 | los 10 switches | no (estáticas) | las 33 cámaras IP |
| 40 | VoIP | 10.10.40.0/24 | 10.10.40.1 | los 10 switches | .100–.199 | 39 teléfonos IP + central |
| 50 | Wi-Fi | 10.10.50.0/24 | 10.10.50.1 | 6 IDF | no (estáticas) | 14 AP Wi-Fi |
| 99 | Gestión | 10.10.99.0/24 | 10.10.99.1 | los 10 switches | no | servidores, central IP, SVI de los switches, SSH |
| 999 | `native` de trunk | — | — | todos los enlaces | no | no se usa, es el nativo de los trunks |

**Puntos de consistencia que hay que sostener en la defensa:**

- La VLAN 10 identifica **exclusivamente** a Administración. Los edificios remotos con PC usan
  la VLAN 11. Por eso `SW-ADM-A` y `SW-ADM-B` trunkean 10, 30, 40, 50 y 99, **sin** la 11.
- La VLAN 30 (CCTV) está trunkeada en **todos** los switches de acceso, porque hay cámaras en
  los 7 IDF y también en Administración.
- La VLAN 40 (voz) está trunkeada en todos los switches: los puertos de voz se declaran con
  `switchport voice vlan 40` sobre los puertos de datos de cada puesto de trabajo.
- La VLAN 99 está en los 10 switches: es la red de administración remota y la que permite
  hacer SSH a todos los equipos.
- La VLAN 20 (Producción) existe **sólo** en los dos bancos de Producción.

---

## 2. Puertos reales de cada equipo

### 2.1 VLAN de gestión (99) — equipos de infraestructura

| Equipo | Interfaz | Dirección | Rol |
|---|---|---|---|
| `SW-CORE-MDF` | `Vlan99` | 10.10.99.1 | gateway de las 7 VLANs + servidor DHCP |
| `SW-ADM-A` | `Vlan99` | 10.10.99.21 | banco 1 de Administración |
| `SW-ADM-B` | `Vlan99` | 10.10.99.22 | banco 2 de Administración |
| `SW-ACPIO` | `Vlan99` | 10.10.99.23 | IDF Acopio |
| `SW-PROD-A` | `Vlan99` | 10.10.99.24 | banco 1 de Producción |
| `SW-PROD-B` | `Vlan99` | 10.10.99.25 | banco 2 de Producción |
| `SW-CALID` | `Vlan99` | 10.10.99.26 | IDF Control de Calidad |
| `SW-EMPAQ` | `Vlan99` | 10.10.99.27 | IDF Empaque |
| `SW-GUARD` | `Vlan99` | 10.10.99.28 | IDF Guardias de Seguridad |
| `SW-RECEP` | `Vlan99` | 10.10.99.29 | IDF Recepción y Camiones |
| `SW-BASCU` | `Vlan99` | 10.10.99.30 | IDF Básculas |
| `SRV-ARCHIVOS` | `Fa0` (core `Fa0/10`) | 10.10.99.11 | FTP, HTTP y DNS |
| `SRV-CORREO` | `Fa0` (core `Fa0/11`) | 10.10.99.12 | SMTP, POP3 |
| `CALL-AGENT` | `Fa0` (core `Fa0/12`) | 10.10.99.10 | central IP emulada (VLAN 40) |

### 2.2 Enlaces punto a punto

| Enlace | Extremo A | Extremo B | Subred |
|---|---|---|---|
| core ↔ firewall | `SW-CORE-MDF` `Fa0/9` = 172.16.0.2/30 | `ASA5505` `Gig0/1` (inside) = 172.16.0.1/30 | 172.16.0.0/30 |
| firewall ↔ router | `ASA5505` `Gig0/0` (outside) = 172.16.1.1/30 | `R1-EDGE` `Gi0/0` = 172.16.1.2/30 | 172.16.1.0/30 |
| router ↔ carrier A | `R1-EDGE` `Gi0/1` = 203.0.113.2/29 | `ISP-A` `Fa0/0` = 203.0.113.1/29 | 203.0.113.0/29 |
| router ↔ carrier B | `R1-EDGE` `Gi0/2` = 198.51.100.2/29 | `ISP-B` `Fa0/0` = 198.51.100.1/29 | 198.51.100.0/29 |
| carrier A ↔ host | `ISP-A` `Fa0/1` = 192.168.101.1/24 | `PC-ISP-A` = 192.168.101.10/24 | 192.168.101.0/24 |
| carrier B ↔ host | `ISP-B` `Fa0/1` = 192.168.102.1/24 | `PC-ISP-B` = 192.168.102.10/24 | 192.168.102.0/24 |

Los rangos `203.0.113.0/24` y `198.51.100.0/24` son los bloques de documentación de la RFC 5737:
no se routan en Internet, así que el laboratorio es seguro.

### 2.3 Estáticos de acceso

| Rango | Equipos | Modo |
|---|---|---|
| 10.10.30.11 – 10.10.30.43 | 33 cámaras IP | estática, una por puerto según `03_MAPA_PUERTOS.csv` |
| 10.10.50.11 – 10.10.50.24 | 14 AP Wi-Fi | estática |
| 10.10.10.51 – 10.10.10.53 | 3 impresoras de Administración | estática |
| 10.10.11.31 / .41 / .51 / .61 | 1 impresora por edificio | estática |
| 10.10.20.51 | 1 impresora de Producción | estática |

Dentro de cada VLAN, los estáticos se dejan después de la .50 para no pisar el rango de DHCP
(`.100–.199`) ni el gateway (`.1`) ni las SVI de los switches (`.21–.30`).

---

## 3. DHCP

El servidor DHCP es el **switch core** (`SW-CORE-MDF`), que ya es el gateway de todas las VLANs:
así el teléfono IP obtiene su dirección en el mismo switch que le entrega la configuración de la
central, sin un salto extra.

| Pool | Subred | Rango | Excluidos | Opciones |
|---|---|---|---|---|
| `V10` | 10.10.10.0/24 | .100 – .199 | .1 – .59 | gw 10.10.10.1, DNS 10.10.99.11 / .12, dominio `papelmisionero.local` |
| `V11` | 10.10.11.0/24 | .100 – .199 | .1 – .59 | gw 10.10.11.1, mismo DNS y dominio |
| `V20` | 10.10.20.0/24 | .100 – .199 | .1 – .59 | gw 10.10.20.1, mismo DNS y dominio |
| `V40` | 10.10.40.0/24 | .100 – .199 | .1 – .59 | gw 10.10.40.1, **más `option 129 ip 10.10.99.10`** |

`option 129` es lo que hace que los teléfonos IP se registren solos contra la central: es el
mecanismo real de Cisco (auto-registro por DHCP) y el que permite probar la telefonía sin tocar
la configuración de cada teléfono.

---

## 4. Tabla de rutas

| Equipo | Destino | Siguiente salto | Interfaz de salida | Motivo |
|---|---|---|---|---|
| `SW-CORE-MDF` | 0.0.0.0/0 | 172.16.0.1 | `Fa0/9` | default hacia el firewall perimetral |
| `ASA5505` | 10.10.0.0/16 | 172.16.0.2 | `Gig0/1` | la red interna vive detrás del core, que rutea entre VLANs |
| `R1-EDGE` | 10.10.0.0/16 | 172.16.1.1 | `Gi0/0` | toda la planta 10.10.0.0/16 detrás del firewall |
| `R1-EDGE` | 0.0.0.0/0 | 203.0.113.1 | `Gi0/1` | carrier A, ruta principal |
| `R1-EDGE` | 0.0.0.0/0 | 198.51.100.1 | `Gi0/2` | carrier B, **distancia administrativa 20** (respaldo) |
| `ISP-A` / `ISP-B` | 0.0.0.0/0 | 203.0.113.2 / 198.51.100.2 | `Fa0/0` | volver a la planta |

El core no tiene rutas por VLAN: son redes directamente conectadas a través de sus SVI, y las
7 subredes se rutean entre sí con `ip routing`.

---

## 5. NAT y servicios publicados

| Equipo | Regla | Efecto |
|---|---|---|
| `R1-EDGE` | `ip nat inside source list RED-LOCAL overload` sobre `Gi0/1` y `Gi0/2` | toda la planta sale a Internet por el carrier que esté activo, con PAT |
| `ASA5505` | `nat (inside,outside) source dynamic NAT-OUT interface outside` | salida de la red interna al carrier |
| `ASA5505` | `static (inside,outside) tcp 10.10.99.11 80 203.0.113.3 80` | publica el servidor de archivos por web |
| `ASA5505` | `static (inside,outside) tcp 10.10.99.11 21 203.0.113.3 21` | publica el servidor de archivos por FTP |
| `ASA5505` | `fixup protocol dns maximum 512` | inspección de DNS (en un ASA 9.x real sería un `policy-map type inspect`) |
| `ISP-A` / `ISP-B` | PAT en el carrier | permite que el host externo responda y sea alcanzable desde la planta |

Las políticas de seguridad del ASA salen de los **niveles de seguridad** (`outside` = 0,
`inside` = 100) más las dos reglas `PUB-WEB`: el único servicio expuesto hacia afuera es el
servidor de archivos. Los servidores de correo y la central IP **no** se publican.

---

## 6. Spanning Tree

| Ajuste | Dónde | Por qué |
|---|---|---|
| `spanning-tree mode rapid-pvst` | los 11 switches | convergencia rápida en la topología con el enlace redundante |
| `spanning-tree vlan 10-99 priority 4096` | `SW-CORE-MDF` | el core es la raíz de toda la red: los uplinks son root ports, nunca alternate |
| `spanning-tree cost 20000` | `SW-GUARD` `Gi0/2` | fuerza que el enlace redundante sea el alternate (bloqueado) |
| `spanning-tree portfast` | los 135 puertos de acceso | los equipos finales no generan STP |
| `spanning-tree bpduguard` | los 135 puertos de acceso | si alguien enchufa un switch donde va una PC, el puerto se bloquea en lugar de arrastrar a la red |

---

## 7. Seguridad de la administración

- Los 11 switches y el router tienen `enable secret` (hash tipo 5) y `username netadmin privilege 15`.
- La consola y las vty exigen clave; las vty **sólo aceptan SSH** (`transport input ssh`).
- El firewall deja la administración por SSH únicamente desde la red 10.10.99.0/24
  (`ssh 10.10.99.0 255.255.255.0 management`) y desactiva el servidor HTTP de administración.
- El acceso remoto es por VLAN 99: es la única forma de administrar los switches sin exponer
  nada a la red de datos de los usuarios.
