# Tabla de puertos y VLAN - AE2 Papel Misionero

Generado por `tools/generar_kit_ae2.py` desde las Tablas II, IV y VII del informe. Cada equipo ocupa un puerto propio: 135 equipos = 135 puertos activos (137 tomas fisicas, 2 de voz instaladas y sin equipo).

### Resumen por edificio (replica la Tabla VII del informe)

| Edificio | Switch(es) | Puertos | Rack | PC | Tel | Impr. | Cam | AP |
|---|---|---|---|---|---|---|---|---|
| Administración | SW-ADM-A, SW-ADM-B | **48** | 42U compartido con el Core | 18 | 20 | 3 | 4 | 3 |
| Acopio | SW-ACPIO | **15** | 12U de pared | 3 | 3 | 1 | 6 | 2 |
| Producción | SW-PROD-A, SW-PROD-B | **26** | 18U de pared | 6 | 5 | 1 | 10 | 4 |
| Control de Calidad | SW-CALID | **13** | 12U de pared | 6 | 3 | 1 | 2 | 1 |
| Empaque | SW-EMPAQ | **13** | 12U de pared | 3 | 3 | 1 | 4 | 2 |
| Guardias de Seguridad | SW-GUARD | **7** | 12U de pared | 2 | 2 | 0 | 2 | 1 |
| Recepción y Control de Camiones | SW-RECEP | **9** | 12U de pared | 2 | 2 | 1 | 3 | 1 |
| Básculas | SW-BASCU | **4** | 12U de pared | 1 | 1 | 0 | 2 | 0 |
| **TOTAL** | 10 switches | **135** | 1×42U + 1×18U + 6×12U | **41** | **39** | **8** | **33** | **14** |

Chequeo: la suma de puertos por edificio (135) coincide con el total de equipos de la Tabla IV (41 PCs + 39 telefonos + 8 impresoras + 33 camaras + 14 AP = 135).

### VLAN de la red (Tabla II del informe)

El gateway de cada VLAN es la subinterfaz `Gi0/0.<id>` del `R1-INTERVLAN` (consigna 6). Es la misma direccion que en AE1 tenia la SVI del core, asi que ningun equipo final cambio de IP ni de gateway.

| VLAN | Nombre | Subnet | Gateway (R1-INTERVLAN) | DHCP | Observacion |
|---|---|---|---|---|---|
| 10 | Datos/Administración | 10.10.10.0/24 | 10.10.10.1 | sí (pool .100-.199) | Exclusiva de Administración: no se asigna a ningún otro edificio. |
| 11 | Datos Generales | 10.10.11.0/24 | 10.10.11.1 | sí (pool .100-.199) | Datos generales de los 6 edificios remotos con PCs. |
| 20 | Producción | 10.10.20.0/24 | 10.10.20.1 | sí (pool .100-.199) | Tráfico de PCs y sistemas del área de Producción. |
| 30 | CCTV | 10.10.30.0/24 | 10.10.30.1 | no (estáticos) | Las 33 cámaras IP; trunkeada en los 8 switches de acceso. |
| 40 | VoIP | 10.10.40.0/24 | 10.10.40.1 | sí (pool .100-.199) | 39 teléfonos IP por PoE + central UCM6304. |
| 50 | Wi-Fi | 10.10.50.0/24 | 10.10.50.1 | no (estáticos) | 14 AP Wi-Fi por PoE. |
| 99 | Gestión | 10.10.99.0/24 | 10.10.99.1 | no (estáticos) | Gestión: servidores, central IP, SVI de los 10 switches y SSH. |

### Matriz de trunks (que VLAN viaja por cada uplink de backbone)

Consignas 2 y 5. La columna de rol es la que RSTP tiene que dar en `show spanning-tree`.

| Switch | Puerto | Extremo remoto | Ducto | Longitud | VLANs permitidas | Rol RSTP |
|---|---|---|---|---|---|---|
| `SW-ADM-A` | Gi0/1 | core Gi0/1 | in-rack | in-rack | 10, 30, 40, 50, 99 | root port |
| `SW-ADM-A` | Gi0/2 | SW-ADM-B Gi0/1 | in-rack | in-rack | 10, 30, 40, 50, 99 | root port |
| `SW-ADM-B` | Gi0/2 | core Fa0/13 | NF-03 | in-rack | 10, 30, 40, 50, 99 | **alternate (bloqueado)**, cost 40000 |
| `SW-ACPIO` | Gi0/1 | core Fa0/1 | D-02 | 242 m | 11, 30, 40, 50, 99 | root port |
| `SW-PROD-A` | Gi0/1 | core Fa0/2 | D-01 | 245 m | 11, 20, 30, 40, 50, 99 | root port |
| `SW-PROD-A` | Gi0/2 | SW-PROD-B Gi0/1 | in-rack | in-rack | 11, 20, 30, 40, 50, 99 | root port |
| `SW-PROD-B` | Gi0/2 | core Fa0/14 | NF-04 | in-rack | 11, 20, 30, 40, 50, 99 | **alternate (bloqueado)**, cost 40000 |
| `SW-CALID` | Gi0/1 | core Fa0/3 | D-03 | 111 m | 11, 30, 40, 50, 99 | root port |
| `SW-EMPAQ` | Gi0/1 | core Fa0/4 | D-04 | 117 m | 11, 30, 40, 50, 99 | root port |
| `SW-GUARD` | Gi0/1 | core Fa0/5 | D-05 | 236 m | 11, 30, 40, 50, 99 | root port |
| `SW-GUARD` | Gi0/2 | core Fa0/6 | D-06-R | 80 m | 11, 30, 40, 50, 99 | **alternate (bloqueado)**, cost 40000 |
| `SW-RECEP` | Gi0/1 | core Fa0/7 | D-07 | 176 m | 11, 30, 40, 50, 99 | root port |
| `SW-BASCU` | Gi0/1 | core Fa0/8 | D-08 | 165 m | 11, 30, 40, 50, 99 | root port |
| `SW-BASCU` | Gi0/2 | core Fa0/15 | D-09-R | 165 m | 11, 30, 40, 50, 99 | **alternate (bloqueado)**, cost 40000 |
| `SW-CORE-MDF` | `Gi0/2` | `R1-INTERVLAN Gi0/0` | NF-01 | 1 m | 10, 11, 20, 30, 40, 50, 99 | designated (enlace único, no hay loop) |

Native VLAN 999 en todos los enlaces, excluida de la lista de VLANs permitidas de cada trunk. La última fila es la de la consigna 6: por ese trunk suben las 7 VLANs al router.

### Detalle de los 135 puertos

#### Administración - `SW-ADM-A` (24 puertos) - Administracion (MDF, mismo rack que el Core)

| Puerto | VLAN | Tipo | Dispositivo PT | Puesto | Descripcion | Alim. | Modo IP |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | 10 (Datos/Administración) | PC | `PC-ADM-01` | 1 | Puesto 1 - datos | never | DHCP |
| `Fa0/2` | 10 (Datos/Administración) | PC | `PC-ADM-02` | 2 | Puesto 2 - datos | never | DHCP |
| `Fa0/3` | 10 (Datos/Administración) | PC | `PC-ADM-03` | 3 | Puesto 3 - datos | never | DHCP |
| `Fa0/4` | 10 (Datos/Administración) | PC | `PC-ADM-04` | 4 | Puesto 4 - datos | never | DHCP |
| `Fa0/5` | 10 (Datos/Administración) | PC | `PC-ADM-05` | 5 | Puesto 5 - datos | never | DHCP |
| `Fa0/6` | 10 (Datos/Administración) | PC | `PC-ADM-06` | 6 | Puesto 6 - datos | never | DHCP |
| `Fa0/7` | 10 (Datos/Administración) | PC | `PC-ADM-07` | 7 | Puesto 7 - datos | never | DHCP |
| `Fa0/8` | 10 (Datos/Administración) | PC | `PC-ADM-08` | 8 | Puesto 8 - datos | never | DHCP |
| `Fa0/9` | 10 (Datos/Administración) | PC | `PC-ADM-09` | 9 | Puesto 9 - datos | never | DHCP |
| `Fa0/10` | 10 (Datos/Administración) | PC | `PC-ADM-10` | 10 | Puesto 10 - datos | never | DHCP |
| `Fa0/11` | 10 (Datos/Administración) | PC | `PC-ADM-11` | 11 | Puesto 11 - datos | never | DHCP |
| `Fa0/12` | 10 (Datos/Administración) | PC | `PC-ADM-12` | 12 | Puesto 12 - datos | never | DHCP |
| `Fa0/13` | 10 (Datos/Administración) | PC | `PC-ADM-13` | 13 | Puesto 13 - datos | never | DHCP |
| `Fa0/14` | 10 (Datos/Administración) | PC | `PC-ADM-14` | 14 | Puesto 14 - datos | never | DHCP |
| `Fa0/15` | 10 (Datos/Administración) | PC | `PC-ADM-15` | 15 | Puesto 15 - datos | never | DHCP |
| `Fa0/16` | 10 (Datos/Administración) | PC | `PC-ADM-16` | 16 | Puesto 16 - datos | never | DHCP |
| `Fa0/17` | 10 (Datos/Administración) | PC | `PC-ADM-17` | 17 | Puesto 17 - datos | never | DHCP |
| `Fa0/18` | 10 (Datos/Administración) | PC | `PC-ADM-18` | 18 | Puesto 18 - datos | never | DHCP |
| `Fa0/19` | 40 (VoIP) | TEL | `TEL-ADM-01` | 1 | Teléfono IP puesto 1 - voz | auto | DHCP |
| `Fa0/20` | 40 (VoIP) | TEL | `TEL-ADM-02` | 2 | Teléfono IP puesto 2 - voz | auto | DHCP |
| `Fa0/21` | 40 (VoIP) | TEL | `TEL-ADM-03` | 3 | Teléfono IP puesto 3 - voz | auto | DHCP |
| `Fa0/22` | 40 (VoIP) | TEL | `TEL-ADM-04` | 4 | Teléfono IP puesto 4 - voz | auto | DHCP |
| `Fa0/23` | 40 (VoIP) | TEL | `TEL-ADM-05` | 5 | Teléfono IP puesto 5 - voz | auto | DHCP |
| `Fa0/24` | 40 (VoIP) | TEL | `TEL-ADM-06` | 6 | Teléfono IP puesto 6 - voz | auto | DHCP |

#### Administración - `SW-ADM-B` (24 puertos) - Administracion (MDF, mismo rack que el Core)

| Puerto | VLAN | Tipo | Dispositivo PT | Puesto | Descripcion | Alim. | Modo IP |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | 40 (VoIP) | TEL | `TEL-ADM-07` | 7 | Teléfono IP puesto 7 - voz | auto | DHCP |
| `Fa0/2` | 40 (VoIP) | TEL | `TEL-ADM-08` | 8 | Teléfono IP puesto 8 - voz | auto | DHCP |
| `Fa0/3` | 40 (VoIP) | TEL | `TEL-ADM-09` | 9 | Teléfono IP puesto 9 - voz | auto | DHCP |
| `Fa0/4` | 40 (VoIP) | TEL | `TEL-ADM-10` | 10 | Teléfono IP puesto 10 - voz | auto | DHCP |
| `Fa0/5` | 40 (VoIP) | TEL | `TEL-ADM-11` | 11 | Teléfono IP puesto 11 - voz | auto | DHCP |
| `Fa0/6` | 40 (VoIP) | TEL | `TEL-ADM-12` | 12 | Teléfono IP puesto 12 - voz | auto | DHCP |
| `Fa0/7` | 40 (VoIP) | TEL | `TEL-ADM-13` | 13 | Teléfono IP puesto 13 - voz | auto | DHCP |
| `Fa0/8` | 40 (VoIP) | TEL | `TEL-ADM-14` | 14 | Teléfono IP puesto 14 - voz | auto | DHCP |
| `Fa0/9` | 40 (VoIP) | TEL | `TEL-ADM-15` | 15 | Teléfono IP puesto 15 - voz | auto | DHCP |
| `Fa0/10` | 40 (VoIP) | TEL | `TEL-ADM-16` | 16 | Teléfono IP puesto 16 - voz | auto | DHCP |
| `Fa0/11` | 40 (VoIP) | TEL | `TEL-ADM-17` | 17 | Teléfono IP puesto 17 - voz | auto | DHCP |
| `Fa0/12` | 40 (VoIP) | TEL | `TEL-ADM-18` | 18 | Teléfono IP puesto 18 - voz | auto | DHCP |
| `Fa0/13` | 40 (VoIP) | TEL | `TEL-ADM-19` | 18 | Teléfono IP puesto 19 - voz | auto | DHCP |
| `Fa0/14` | 40 (VoIP) | TEL | `TEL-ADM-20` | 18 | Teléfono IP puesto 20 - voz | auto | DHCP |
| `Fa0/15` | 10 (Datos/Administración) | IMPR | `IMPR-ADM-01` | - | Impresora / fotocopiadora 1 | never | estatica |
| `Fa0/16` | 10 (Datos/Administración) | IMPR | `IMPR-ADM-02` | - | Impresora / fotocopiadora 2 | never | estatica |
| `Fa0/17` | 10 (Datos/Administración) | IMPR | `IMPR-ADM-03` | - | Impresora / fotocopiadora 3 | never | estatica |
| `Fa0/18` | 30 (CCTV) | CAM | `CAM-ADM-01` | - | Cámara IP 1 - CCTV | auto | estatica |
| `Fa0/19` | 30 (CCTV) | CAM | `CAM-ADM-02` | - | Cámara IP 2 - CCTV | auto | estatica |
| `Fa0/20` | 30 (CCTV) | CAM | `CAM-ADM-03` | - | Cámara IP 3 - CCTV | auto | estatica |
| `Fa0/21` | 30 (CCTV) | CAM | `CAM-ADM-04` | - | Cámara IP 4 - CCTV | auto | estatica |
| `Fa0/22` | 50 (Wi-Fi) | AP | `AP-ADM-01` | - | Punto de acceso Wi-Fi 1 | auto | estatica |
| `Fa0/23` | 50 (Wi-Fi) | AP | `AP-ADM-02` | - | Punto de acceso Wi-Fi 2 | auto | estatica |
| `Fa0/24` | 50 (Wi-Fi) | AP | `AP-ADM-03` | - | Punto de acceso Wi-Fi 3 | auto | estatica |

#### Acopio - `SW-ACPIO` (15 puertos) - trunk VLAN 11, 30, 40, 50, 99

| Puerto | VLAN | Tipo | Dispositivo PT | Puesto | Descripcion | Alim. | Modo IP |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | 11 (Datos Generales) | PC | `PC-ACPIO-01` | 1 | Puesto 1 - datos | never | DHCP |
| `Fa0/2` | 11 (Datos Generales) | PC | `PC-ACPIO-02` | 2 | Puesto 2 - datos | never | DHCP |
| `Fa0/3` | 11 (Datos Generales) | PC | `PC-ACPIO-03` | 3 | Puesto 3 - datos | never | DHCP |
| `Fa0/4` | 40 (VoIP) | TEL | `TEL-ACPIO-01` | 1 | Teléfono IP puesto 1 - voz | auto | DHCP |
| `Fa0/5` | 40 (VoIP) | TEL | `TEL-ACPIO-02` | 2 | Teléfono IP puesto 2 - voz | auto | DHCP |
| `Fa0/6` | 40 (VoIP) | TEL | `TEL-ACPIO-03` | 3 | Teléfono IP puesto 3 - voz | auto | DHCP |
| `Fa0/7` | 11 (Datos Generales) | IMPR | `IMPR-ACPIO-01` | - | Impresora / fotocopiadora 1 | never | estatica |
| `Fa0/8` | 30 (CCTV) | CAM | `CAM-ACPIO-01` | - | Cámara IP 1 - CCTV | auto | estatica |
| `Fa0/9` | 30 (CCTV) | CAM | `CAM-ACPIO-02` | - | Cámara IP 2 - CCTV | auto | estatica |
| `Fa0/10` | 30 (CCTV) | CAM | `CAM-ACPIO-03` | - | Cámara IP 3 - CCTV | auto | estatica |
| `Fa0/11` | 30 (CCTV) | CAM | `CAM-ACPIO-04` | - | Cámara IP 4 - CCTV | auto | estatica |
| `Fa0/12` | 30 (CCTV) | CAM | `CAM-ACPIO-05` | - | Cámara IP 5 - CCTV | auto | estatica |
| `Fa0/13` | 30 (CCTV) | CAM | `CAM-ACPIO-06` | - | Cámara IP 6 - CCTV | auto | estatica |
| `Fa0/14` | 50 (Wi-Fi) | AP | `AP-ACPIO-01` | - | Punto de acceso Wi-Fi 1 | auto | estatica |
| `Fa0/15` | 50 (Wi-Fi) | AP | `AP-ACPIO-02` | - | Punto de acceso Wi-Fi 2 | auto | estatica |

#### Producción - `SW-PROD-A` (13 puertos) - IDF Produccion

| Puerto | VLAN | Tipo | Dispositivo PT | Puesto | Descripcion | Alim. | Modo IP |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | 20 (Producción) | PC | `PC-PROD-01` | 1 | Puesto 1 - datos | never | DHCP |
| `Fa0/2` | 20 (Producción) | PC | `PC-PROD-02` | 2 | Puesto 2 - datos | never | DHCP |
| `Fa0/3` | 20 (Producción) | PC | `PC-PROD-03` | 3 | Puesto 3 - datos | never | DHCP |
| `Fa0/4` | 20 (Producción) | PC | `PC-PROD-04` | 4 | Puesto 4 - datos | never | DHCP |
| `Fa0/5` | 20 (Producción) | PC | `PC-PROD-05` | 5 | Puesto 5 - datos | never | DHCP |
| `Fa0/6` | 20 (Producción) | PC | `PC-PROD-06` | 6 | Puesto 6 - datos | never | DHCP |
| `Fa0/7` | 40 (VoIP) | TEL | `TEL-PROD-01` | 1 | Teléfono IP puesto 1 - voz | auto | DHCP |
| `Fa0/8` | 40 (VoIP) | TEL | `TEL-PROD-02` | 2 | Teléfono IP puesto 2 - voz | auto | DHCP |
| `Fa0/9` | 40 (VoIP) | TEL | `TEL-PROD-03` | 3 | Teléfono IP puesto 3 - voz | auto | DHCP |
| `Fa0/10` | 40 (VoIP) | TEL | `TEL-PROD-04` | 4 | Teléfono IP puesto 4 - voz | auto | DHCP |
| `Fa0/11` | 40 (VoIP) | TEL | `TEL-PROD-05` | 5 | Teléfono IP puesto 5 - voz | auto | DHCP |
| `Fa0/12` | 20 (Producción) | IMPR | `IMPR-PROD-01` | - | Impresora / fotocopiadora 1 | never | estatica |
| `Fa0/13` | 30 (CCTV) | CAM | `CAM-PROD-01` | - | Cámara IP 1 - CCTV | auto | estatica |

#### Producción - `SW-PROD-B` (13 puertos) - IDF Produccion

| Puerto | VLAN | Tipo | Dispositivo PT | Puesto | Descripcion | Alim. | Modo IP |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | 30 (CCTV) | CAM | `CAM-PROD-02` | - | Cámara IP 2 - CCTV | auto | estatica |
| `Fa0/2` | 30 (CCTV) | CAM | `CAM-PROD-03` | - | Cámara IP 3 - CCTV | auto | estatica |
| `Fa0/3` | 30 (CCTV) | CAM | `CAM-PROD-04` | - | Cámara IP 4 - CCTV | auto | estatica |
| `Fa0/4` | 30 (CCTV) | CAM | `CAM-PROD-05` | - | Cámara IP 5 - CCTV | auto | estatica |
| `Fa0/5` | 30 (CCTV) | CAM | `CAM-PROD-06` | - | Cámara IP 6 - CCTV | auto | estatica |
| `Fa0/6` | 30 (CCTV) | CAM | `CAM-PROD-07` | - | Cámara IP 7 - CCTV | auto | estatica |
| `Fa0/7` | 30 (CCTV) | CAM | `CAM-PROD-08` | - | Cámara IP 8 - CCTV | auto | estatica |
| `Fa0/8` | 30 (CCTV) | CAM | `CAM-PROD-09` | - | Cámara IP 9 - CCTV | auto | estatica |
| `Fa0/9` | 30 (CCTV) | CAM | `CAM-PROD-10` | - | Cámara IP 10 - CCTV | auto | estatica |
| `Fa0/10` | 50 (Wi-Fi) | AP | `AP-PROD-01` | - | Punto de acceso Wi-Fi 1 | auto | estatica |
| `Fa0/11` | 50 (Wi-Fi) | AP | `AP-PROD-02` | - | Punto de acceso Wi-Fi 2 | auto | estatica |
| `Fa0/12` | 50 (Wi-Fi) | AP | `AP-PROD-03` | - | Punto de acceso Wi-Fi 3 | auto | estatica |
| `Fa0/13` | 50 (Wi-Fi) | AP | `AP-PROD-04` | - | Punto de acceso Wi-Fi 4 | auto | estatica |

#### Control de Calidad - `SW-CALID` (13 puertos) - trunk VLAN 11, 30, 40, 50, 99

| Puerto | VLAN | Tipo | Dispositivo PT | Puesto | Descripcion | Alim. | Modo IP |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | 11 (Datos Generales) | PC | `PC-CALID-01` | 1 | Puesto 1 - datos | never | DHCP |
| `Fa0/2` | 11 (Datos Generales) | PC | `PC-CALID-02` | 2 | Puesto 2 - datos | never | DHCP |
| `Fa0/3` | 11 (Datos Generales) | PC | `PC-CALID-03` | 3 | Puesto 3 - datos | never | DHCP |
| `Fa0/4` | 11 (Datos Generales) | PC | `PC-CALID-04` | 4 | Puesto 4 - datos | never | DHCP |
| `Fa0/5` | 11 (Datos Generales) | PC | `PC-CALID-05` | 5 | Puesto 5 - datos | never | DHCP |
| `Fa0/6` | 11 (Datos Generales) | PC | `PC-CALID-06` | 6 | Puesto 6 - datos | never | DHCP |
| `Fa0/7` | 40 (VoIP) | TEL | `TEL-CALID-01` | 1 | Teléfono IP puesto 1 - voz | auto | DHCP |
| `Fa0/8` | 40 (VoIP) | TEL | `TEL-CALID-02` | 2 | Teléfono IP puesto 2 - voz | auto | DHCP |
| `Fa0/9` | 40 (VoIP) | TEL | `TEL-CALID-03` | 3 | Teléfono IP puesto 3 - voz | auto | DHCP |
| `Fa0/10` | 11 (Datos Generales) | IMPR | `IMPR-CALID-01` | - | Impresora / fotocopiadora 1 | never | estatica |
| `Fa0/11` | 30 (CCTV) | CAM | `CAM-CALID-01` | - | Cámara IP 1 - CCTV | auto | estatica |
| `Fa0/12` | 30 (CCTV) | CAM | `CAM-CALID-02` | - | Cámara IP 2 - CCTV | auto | estatica |
| `Fa0/13` | 50 (Wi-Fi) | AP | `AP-CALID-01` | - | Punto de acceso Wi-Fi 1 | auto | estatica |

#### Empaque - `SW-EMPAQ` (13 puertos) - trunk VLAN 11, 30, 40, 50, 99

| Puerto | VLAN | Tipo | Dispositivo PT | Puesto | Descripcion | Alim. | Modo IP |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | 11 (Datos Generales) | PC | `PC-EMPAQ-01` | 1 | Puesto 1 - datos | never | DHCP |
| `Fa0/2` | 11 (Datos Generales) | PC | `PC-EMPAQ-02` | 2 | Puesto 2 - datos | never | DHCP |
| `Fa0/3` | 11 (Datos Generales) | PC | `PC-EMPAQ-03` | 3 | Puesto 3 - datos | never | DHCP |
| `Fa0/4` | 40 (VoIP) | TEL | `TEL-EMPAQ-01` | 1 | Teléfono IP puesto 1 - voz | auto | DHCP |
| `Fa0/5` | 40 (VoIP) | TEL | `TEL-EMPAQ-02` | 2 | Teléfono IP puesto 2 - voz | auto | DHCP |
| `Fa0/6` | 40 (VoIP) | TEL | `TEL-EMPAQ-03` | 3 | Teléfono IP puesto 3 - voz | auto | DHCP |
| `Fa0/7` | 11 (Datos Generales) | IMPR | `IMPR-EMPAQ-01` | - | Impresora / fotocopiadora 1 | never | estatica |
| `Fa0/8` | 30 (CCTV) | CAM | `CAM-EMPAQ-01` | - | Cámara IP 1 - CCTV | auto | estatica |
| `Fa0/9` | 30 (CCTV) | CAM | `CAM-EMPAQ-02` | - | Cámara IP 2 - CCTV | auto | estatica |
| `Fa0/10` | 30 (CCTV) | CAM | `CAM-EMPAQ-03` | - | Cámara IP 3 - CCTV | auto | estatica |
| `Fa0/11` | 30 (CCTV) | CAM | `CAM-EMPAQ-04` | - | Cámara IP 4 - CCTV | auto | estatica |
| `Fa0/12` | 50 (Wi-Fi) | AP | `AP-EMPAQ-01` | - | Punto de acceso Wi-Fi 1 | auto | estatica |
| `Fa0/13` | 50 (Wi-Fi) | AP | `AP-EMPAQ-02` | - | Punto de acceso Wi-Fi 2 | auto | estatica |

#### Guardias de Seguridad - `SW-GUARD` (7 puertos) - trunk VLAN 11, 30, 40, 50, 99

| Puerto | VLAN | Tipo | Dispositivo PT | Puesto | Descripcion | Alim. | Modo IP |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | 11 (Datos Generales) | PC | `PC-GUARD-01` | 1 | Puesto 1 - datos | never | DHCP |
| `Fa0/2` | 11 (Datos Generales) | PC | `PC-GUARD-02` | 2 | Puesto 2 - datos | never | DHCP |
| `Fa0/3` | 40 (VoIP) | TEL | `TEL-GUARD-01` | 1 | Teléfono IP puesto 1 - voz | auto | DHCP |
| `Fa0/4` | 40 (VoIP) | TEL | `TEL-GUARD-02` | 2 | Teléfono IP puesto 2 - voz | auto | DHCP |
| `Fa0/5` | 30 (CCTV) | CAM | `CAM-GUARD-01` | - | Cámara IP 1 - CCTV | auto | estatica |
| `Fa0/6` | 30 (CCTV) | CAM | `CAM-GUARD-02` | - | Cámara IP 2 - CCTV | auto | estatica |
| `Fa0/7` | 50 (Wi-Fi) | AP | `AP-GUARD-01` | - | Punto de acceso Wi-Fi 1 | auto | estatica |

#### Recepción y Control de Camiones - `SW-RECEP` (9 puertos) - trunk VLAN 11, 30, 40, 50, 99

| Puerto | VLAN | Tipo | Dispositivo PT | Puesto | Descripcion | Alim. | Modo IP |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | 11 (Datos Generales) | PC | `PC-RECEP-01` | 1 | Puesto 1 - datos | never | DHCP |
| `Fa0/2` | 11 (Datos Generales) | PC | `PC-RECEP-02` | 2 | Puesto 2 - datos | never | DHCP |
| `Fa0/3` | 40 (VoIP) | TEL | `TEL-RECEP-01` | 1 | Teléfono IP puesto 1 - voz | auto | DHCP |
| `Fa0/4` | 40 (VoIP) | TEL | `TEL-RECEP-02` | 2 | Teléfono IP puesto 2 - voz | auto | DHCP |
| `Fa0/5` | 11 (Datos Generales) | IMPR | `IMPR-RECEP-01` | - | Impresora / fotocopiadora 1 | never | estatica |
| `Fa0/6` | 30 (CCTV) | CAM | `CAM-RECEP-01` | - | Cámara IP 1 - CCTV | auto | estatica |
| `Fa0/7` | 30 (CCTV) | CAM | `CAM-RECEP-02` | - | Cámara IP 2 - CCTV | auto | estatica |
| `Fa0/8` | 30 (CCTV) | CAM | `CAM-RECEP-03` | - | Cámara IP 3 - CCTV | auto | estatica |
| `Fa0/9` | 50 (Wi-Fi) | AP | `AP-RECEP-01` | - | Punto de acceso Wi-Fi 1 | auto | estatica |

#### Básculas - `SW-BASCU` (4 puertos) - trunk VLAN 11, 30, 40, 50, 99

| Puerto | VLAN | Tipo | Dispositivo PT | Puesto | Descripcion | Alim. | Modo IP |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | 11 (Datos Generales) | PC | `PC-BASCU-01` | 1 | Puesto 1 - datos | never | DHCP |
| `Fa0/2` | 40 (VoIP) | TEL | `TEL-BASCU-01` | 1 | Teléfono IP puesto 1 - voz | auto | DHCP |
| `Fa0/3` | 30 (CCTV) | CAM | `CAM-BASCU-01` | - | Cámara IP 1 - CCTV | auto | estatica |
| `Fa0/4` | 30 (CCTV) | CAM | `CAM-BASCU-02` | - | Cámara IP 2 - CCTV | auto | estatica |
