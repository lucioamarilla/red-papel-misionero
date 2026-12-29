# 00 — Tutorial maestro: la topología AE2 completa, de cero a prueba

**Este documento alcanza por sí solo.** Tiene los 19 equipos de red, las 159 conexiones,
las 16 configuraciones de CLI completas, las 6 consignas resueltas y todos los comandos
de verificación con la salida esperada. No necesitás abrir ningún otro archivo para
armar la topología: sólo tenés que copiar y pegar los bloques de configuración.

Generado por `tools/generar_kit_ae2.py`. Los textos son fijos, pero **todas las
tablas y las 16 configuraciones se leen del mismo modelo de datos que el resto del
kit**, así que este tutorial no puede quedar viejo: si el modelo cambia, cambia con él.

| | |
|---|---|
| Versión de Packet Tracer | 9.0.0 (o superior, siguiendo `14_ADAPTADOR_PT9.md`) |
| Tiempo total estimado | **6 h 50** de trabajo, en 13 pasos |
| Verificación obligatoria | después de cada paso. Si un paso no da lo esperado, **no avances** |
| Credenciales | `enable` = `PapelMisionero2026` · SSH `netadmin` / `N3t4dm1n` |
| Al terminar | guardá como `PapelMisionero_AE2.pkt` |

---

## Cómo usar este documento

1. **Tené Packet Tracer abierto a un lado** y este documento en el otro. Son dos
   ventanas y nada más.
2. Los 13 pasos están en orden. **Cada uno termina con una verificación** escrita en
   negrita: es el punto donde tenés que mirar la pantalla antes de seguir.
3. Los bloques de configuración se copian enteros. El archivo ya empieza con
   `configure terminal` y termina con `end`, así que **no hay que tipear nada antes de
   pegar**: abrí la CLI, pegá, y esperá.
4. Si al pegar una configuración larga PT se come caracteres, **no sigas**: recargá
   el equipo y pegá de nuevo en bloques más chicos, cortando siempre en una línea `!`,
   que es donde PT no parte comandos.
5. Al final de cada verificación, anotá la hora. Los tiempos de convergencia de la
   consigna 2 se miden contra reloj, y sin anotarlos no hay evidencia.

---

## Paso 0 — Preparación (10 min)

**0.1 — Versión y modelos.** *Help → About*. Debe decir `9.0.0`.

Si tu versión es otra, andá a `14_ADAPTADOR_PT9.md` y seguí el paso 3 de ese documento:
es un `show ip interface brief` en un switch y un router de prueba, dos minutos, y te
decide si hay que adaptar algo. **Con los modelos de este tutorial no hay que adaptar
nada.**

**0.2 — Archivo de trabajo.** *File → New*, nombre `PapelMisionero_AE2.pkt`.

**0.3 — Ventana de Packet Tracer.** Packet Tracer no permite ver el catálogo de la
terminal CLI y la de Physical Workspace al mismo tiempo en pantallas chicas. Si tenés
una sola pantalla, hacé el *File → Save As* seguido de cada equipo: el respaldo de
archivo es de segundos y te salva si PT se cae a mitad de camino.

**0.4 — Ocultar lo que no usás.** *Options → Preferences* → deseleccioná *Show* →
*Network Device Labels* y *End Device Labels*. Con la pantalla llena de 137 equipos,
las etiquetas por defecto tapan los puertos y terminás haciendo zoom permanente.
Sacarlas ahora te ahorra veinte minutos después.

**0.5 — Anotá esto en un papel**, te va a servir todo el día:

| Dato | Valor |
|---|---|
| `enable` (todos los equipos) | `PapelMisionero2026` |
| usuario SSH | `netadmin` / `N3t4dm1n` |
| gateway de las 7 VLANs | `10.10.10.1` … `10.10.99.1` (los tiene el router) |
| IP de gestión del core | `10.10.99.2` |
| red de los carriers | `203.0.113.0/29` y `198.51.100.0/29` |

---

## Paso 1 — Los 19 equipos de red (30 min)

Arrastrá de la paleta, en este orden, y renombrá con *Display Name*. El nombre tiene
que ser exacto, porque los comandos de verificación y las descripciones de los puertos
lo usan para cruzarlos.

| # | Nombre | Modelo en PT | Menú | Posición sugerida |
|---|---|---|---|---|
| 1 | `ISP-A` | Router-PT | Network Devices → Routers | (80, 120) |
| 2 | `ISP-B` | Router-PT | Network Devices → Routers | (80, 220) |
| 3 | `R1-EDGE` | Cisco 2911 | Network Devices → Routers | (240, 170) |
| 4 | `R1-INTERVLAN` | Cisco 2911 | Network Devices → Routers | (240, 330) |
| 5 | `ASA5505` | Cisco ASA 5505 | Security → Firewalls | (420, 330) |
| 6 | `SW-CORE-MDF` | Cisco 3560-24PS | Network Devices → Switches | (700, 100) |
| 7 | `SW-ADM-A` | Cisco 3560-24PS | Network Devices → Switches | (700, 230) |
| 8 | `SW-ADM-B` | Cisco 3560-24PS | Network Devices → Switches | (700, 330) |
| 9 | `SW-ACPIO` | Cisco 3560-24PS | Network Devices → Switches | (1400, 40) |
| 10 | `SW-PROD-A` | Cisco 3560-24PS | Network Devices → Switches | (1050, 100) |
| 11 | `SW-PROD-B` | Cisco 3560-24PS | Network Devices → Switches | (1050, 200) |
| 12 | `SW-CALID` | Cisco 3560-24PS | Network Devices → Switches | (1400, 150) |
| 13 | `SW-EMPAQ` | Cisco 3560-24PS | Network Devices → Switches | (1400, 260) |
| 14 | `SW-GUARD` | Cisco 3560-24PS | Network Devices → Switches | (1400, 370) |
| 15 | `SW-RECEP` | Cisco 3560-24PS | Network Devices → Switches | (1400, 480) |
| 16 | `SW-BASCU` | Cisco 3560-24PS | Network Devices → Switches | (1400, 590) |
| 17 | `SRV-ARCHIVOS` | Server-PT | End Devices | (880, 450) |
| 18 | `SRV-CORREO` | Server-PT | End Devices | (880, 520) |
| 19 | `CALL-AGENT` | Call Agent | End Devices | (880, 590) |

**Verificación:** el panel de la izquierda tiene que mostrar 19 equipos de red, y ninguno
con el nombre por defecto (`Router`, `Switch-PT`, `PC`, `Server`, `ASA`). Si ves un
`Switch-PT` o un `2960-24TT` donde debía ir un `3560-24PS`, cambialo ahora: el
`2960-24TT` no tiene PoE y los 33 teléfonos, 33 cámaras y 14 AP se quedan sin
alimentación.

---

## Paso 2 — Cablear la red: 24 conexiones (25 min)

Todas con **cobre directo** (en la paleta de conexiones: *Copper Straight-Through*).
Los cables `D-*` son fibra en la instalación real y se modelan en cobre por la
limitación de PT; la `description` de cada interfaz declara el medio real.

Cizá en este orden: primero el MDF, después el backbone de campo, después los uplinks
de respaldo y por último los carriers. Es el orden en que cada grupo se puede verificar
por separado, sin tener que volver atrás.

### 2.1 — El MDF: 9 conexiones (las primeras, y las que hay que hacer primero)

Son las 9 conexiones dentro del rack 42U. Van todas con **cobre directo**. Los tres
servidores y el Call Agent también cuelgan del core, en access de la VLAN 99.

| # | Cable | Desde | Puerto | Hasta | Puerto | Ducto / medio |
|---|---|---|---|---|---|---|
| 1 | `NF-00` | `SW-ADM-A` | Gi0/1 | `SW-CORE-MDF` | Gi0/1 | in-rack |
| 2 | `NF-00B1` | `SW-ADM-A` | Gi0/2 | `SW-ADM-B` | Gi0/1 | in-rack |
| 3 | `NF-00B2` | `SW-PROD-A` | Gi0/2 | `SW-PROD-B` | Gi0/1 | in-rack |
| 4 | `NF-01` | `SW-CORE-MDF` | Gi0/2 | `R1-INTERVLAN` | Gi0/0 | 1 m |
| 5 | `NF-01B` | `R1-INTERVLAN` | Gi0/1 | `ASA5505` | Gig0/1 (inside) | 1 m |
| 6 | `NF-02` | `ASA5505` | Gig0/0 (outside) | `R1-EDGE` | Gi0/0 | 2 m |
| 7 | `NF-SRV-ARCHIVOS` | `SW-CORE-MDF` | Fa0/10 | `SRV-ARCHIVOS` | Fa0 | 1 m |
| 8 | `NF-SRV-CORREO` | `SW-CORE-MDF` | Fa0/11 | `SRV-CORREO` | Fa0 | 1 m |
| 9 | `NF-CALL-AGENT` | `SW-CORE-MDF` | Fa0/12 | `CALL-AGENT` | Fa0 | 1 m |

**Ojo con `NF-01`.** Va del `Gi0/2` del **core** al `Gi0/0` del **router**. No va al
firewall, y no es el `Fa0/9` de AE1: ese puerto queda libre y reservado. El firewall se
conecta al router con `NF-01B`, y su `Gig0/0` (outside) sigue yendo al `R1-EDGE` con
`NF-02`, igual que en AE1.

**Verificación:** en el core, `show cdp neighbors` tiene que mostrar 5 vecinos:
`SW-ADM-A`, `R1-INTERVLAN`, `SRV-ARCHIVOS`, `SRV-CORREO`, `CALL-AGENT`. Si no aparece
`R1-INTERVLAN`, el cable del router está mal.

### 2.2 — El backbone de campo: 9 ductos de fibra

Los 9 enlaces que salen del core hacia los edificios. Se cablean con **cobre directo**
porque Packet Tracer no tiene módulos de fibra para el 3560-24PS, pero el medio real es
fibra óptica y queda declarado en la `description` de las dos interfaces de cada
enlace. Para verlos en fibra de verdad: `14_ADAPTADOR_PT9.md` §6.

| # | Cable | Desde | Puerto | Hasta | Puerto | Ducto / medio |
|---|---|---|---|---|---|---|
| 1 | `D-01` | `SW-PROD-A` | Gi0/1 | `SW-CORE-MDF` | Fa0/2 | D-01 · 245 m |
| 2 | `D-02` | `SW-ACPIO` | Gi0/1 | `SW-CORE-MDF` | Fa0/1 | D-02 · 242 m |
| 3 | `D-03` | `SW-CALID` | Gi0/1 | `SW-CORE-MDF` | Fa0/3 | D-03 · 111 m |
| 4 | `D-04` | `SW-EMPAQ` | Gi0/1 | `SW-CORE-MDF` | Fa0/4 | D-04 · 117 m |
| 5 | `D-05` | `SW-GUARD` | Gi0/1 | `SW-CORE-MDF` | Fa0/5 | D-05 · 236 m |
| 6 | `D-06-R` | `SW-GUARD` | Gi0/2 | `SW-CORE-MDF` | Fa0/6 | D-06 · 80 m |
| 7 | `D-07` | `SW-RECEP` | Gi0/1 | `SW-CORE-MDF` | Fa0/7 | D-07 · 176 m |
| 8 | `D-08` | `SW-BASCU` | Gi0/1 | `SW-CORE-MDF` | Fa0/8 | D-08 · 165 m |
| 9 | `D-09-R` | `SW-BASCU` | Gi0/2 | `SW-CORE-MDF` | Fa0/15 | D-09 · 165 m |

`D-06-R` y `D-09-R` son los **dos enlaces de respaldo de campo**: el de Guardias, que
venía de AE1, y el de Básculas, que es nuevo en AE2. Son los que cierran el par con `D-05`
y `D-08` respectivamente, y RSTP los deja bloqueados.

### 2.3 — Los 2 uplinks de respaldo que cierran los anillos

Estas dos conexiones son las que hacen que Administración y Producción tengan
**redundancia de equipo**: si el banco A del switch se apaga, el banco B sigue
conectado al core por su propio cable. Son enlaces in-rack, a menos de un metro del
core, así que no suman ni un metro de fibra de campo ni un ítem de la planilla de
materiales.

| # | Cable | Desde | Puerto | Hasta | Puerto | Ducto / medio |
|---|---|---|---|---|---|---|
| 1 | `NF-03` | `SW-ADM-B` | Gi0/2 | `SW-CORE-MDF` | Fa0/13 | in-rack |
| 2 | `NF-04` | `SW-PROD-B` | Gi0/2 | `SW-CORE-MDF` | Fa0/14 | in-rack |

Si te olvidás de alguno, la red funciona igual pero no hay anillo, y el paso 11 te lo
avisa: van a aparecer 3 alternate en vez de 4.

### 2.4 — Los 2 carriers y sus 2 hosts de prueba

La salida a Internet tiene doble acometida por rutas separadas, y en AE2 no cambia.

| # | Cable | Desde | Puerto | Hasta | Puerto | Ducto / medio |
|---|---|---|---|---|---|---|
| 1 | `ISP-1` | `R1-EDGE` | Gi0/1 | `ISP-A` | Fa0/0 | - |
| 2 | `ISP-2` | `R1-EDGE` | Gi0/2 | `ISP-B` | Fa0/0 | - |
| 3 | `ISP-1T` | `ISP-A` | Fa0/1 | `PC-ISP-A` | Fa0 | 1 m |
| 4 | `ISP-2T` | `ISP-B` | Fa0/1 | `PC-ISP-B` | Fa0 | 1 m |

**Verificación del backbone:** en el core, `show cdp neighbors` tiene que dar **13
vecinos de red**: los 12 uplinks de switch más el `R1-INTERVLAN`. Con los 3 servidores
son 16 en total.

`SW-GUARD` y `SW-BASCU` tienen que aparecer **dos veces** cada uno, en puertos
distintos: son los pares redundantes. Si no aparecen duplicados, falta un cable de
respaldo.

---

## Paso 3 — Cablear los 135 equipos finales (60 min)

Es la parte más mecánica, y por eso conviene un orden fijo. El detalle puerto por puerto
está en el **Anexo A.2**; acá va el procedimiento y un ejemplo completo para que el patrón
quede claro.

**Reglas de cableado:**

- Un equipo por puerto. No hay dos equipos en un mismo puerto del switch.
- **Patch de red:** `FastEthernet0` para PC, teléfonos 7960, impresoras y cámaras.
  Para el `AccessPoint-PT` es `Port0`.
- **Orden dentro de cada switch:** primero todas las PC, después los teléfonos, luego
  impresoras, cámaras y por último los AP. Es el orden con que están numerados los
  puertos, y por eso los números de etiqueta salen correlativos.
- **Nombre en Packet Tracer:** el `Display Name` tiene que ser el del Anexo A.2, sin
  diferencias. En la defensa se cruzan con la tabla de puertos.

**Ejemplo: `SW-ADM-A`, los primeros 6 puertos.**

| Puerto | VLAN | Tipo | Nombre del equipo | Patch de red |
|---|---|---|---|---|
| `Fa0/1` | 10 (Datos/Administracion) | PC | `PC-ADM-01` | FastEthernet0 |
| `Fa0/2` | 10 (Datos/Administracion) | PC | `PC-ADM-02` | FastEthernet0 |
| `Fa0/3` | 10 (Datos/Administracion) | PC | `PC-ADM-03` | FastEthernet0 |
| `Fa0/4` | 10 (Datos/Administracion) | PC | `PC-ADM-04` | FastEthernet0 |
| `Fa0/5` | 10 (Datos/Administracion) | PC | `PC-ADM-05` | FastEthernet0 |
| `Fa0/6` | 10 (Datos/Administracion) | PC | `PC-ADM-06` | FastEthernet0 |

`SW-ADM-A` tiene 18 PC (puertos 1 a 18) y después 6 teléfonos (puertos 19 a 24).
`SW-ADM-B` sigue igual: 14 teléfonos, 3 impresoras, 4 cámaras y 3 AP.

**Reparto por edificio**, para saber cuánto cablear antes de empezar:

| Switch | Puertos | PC | Tel | Impr | Cam | AP | Patchera |
|---|---|---|---|---|---|---|---|
| `SW-ADM-A` | 24 | 18 | 6 | 0 | 0 | 0 | `PP-ADM-A` |
| `SW-ADM-B` | 24 | 0 | 14 | 3 | 4 | 3 | `PP-ADM-B` |
| `SW-ACPIO` | 15 | 3 | 3 | 1 | 6 | 2 | `PP-ACO-1` |
| `SW-PROD-A` | 13 | 6 | 5 | 1 | 1 | 0 | `PP-PRD-A` |
| `SW-PROD-B` | 13 | 0 | 0 | 0 | 9 | 4 | `PP-PRD-B` |
| `SW-CALID` | 13 | 6 | 3 | 1 | 2 | 1 | `PP-CAL-1` |
| `SW-EMPAQ` | 13 | 3 | 3 | 1 | 4 | 2 | `PP-EMP-1` |
| `SW-GUARD` | 7 | 2 | 2 | 0 | 2 | 1 | `PP-GUA-1` |
| `SW-RECEP` | 9 | 2 | 2 | 1 | 3 | 1 | `PP-REC-1` |
| `SW-BASCU` | 4 | 1 | 1 | 0 | 2 | 0 | `PP-BAS-1` |
| **TOTAL** | **135** | **41** | **39** | **8** | **33** | **14** | 10 patcheras |

**Verificación:** en cada switch, `show interfaces status` tiene que mostrar los
135 puertos con equipo conectado. Y el total entre los 10 switches tiene que dar
135. Es el número que más cuesta creer de entrada, así que contálo: son 41 PC, 39
teléfonos, 8 impresoras, 33 cámaras y 14 AP.

---

## Paso 4 — El router de interconexión (consigna 6) (25 min)

**Este es el equipo que hace la consigna 6, y el que hay que configurar primero.** Si lo
configurás más tarde, ningún paso intermedio funciona: sin él, ninguna VLAN tiene
gateway y no hay ruteo inter-VLAN que probar.

Clic derecho en `R1-INTERVLAN` → **CLI** → pegá el bloque entero:

```
  !======================================================================
  !    R1-INTERVLAN - Router de interconexion inter-VLAN (consigna 6)    !
  !   Cisco 2911 · 7 subinterfaz 802.1Q · gateway + DHCP de la planta    !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname R1-INTERVLAN
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    R1-INTERVLAN  -  Router de interconexion inter-VLAN  -  Papel Misionero
    Gateway de las 7 VLANs. Gestion: 10.10.99.1   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo rotula los puertos
  ! 'GigabitEthernet0/0', 'Gig0/0' es lo mismo. Si tenes una subinterfaz
  ! fisica ocupada, ajusta el nombre antes de pegar el archivo.
  !
  ip routing
  !
  ! ---------------------------------------------------------------
  ! Interfaz fisica hacia el core: TRUNK, sin direccion IP
  !
  ! El ruteo entre VLANs se hace con subinterfaz logicas sobre este
  ! mismo cable (router-on-a-stick). La interfaz fisica no lleva IP.
  ! El core Gi0/2 tiene que permitir las 7 VLANs en el trunk.
  ! ---------------------------------------------------------------
  interface Gi0/0
   description NF-01 -> SW-CORE-MDF Gi0/2 - trunk 802.1Q (cobre UTP Cat6A)
   no ip address
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Una subinterfaz por VLAN (dot1Q = numero de VLAN)
  !
  ! El numero de la subinterfaz .XX coincide con el ID de la VLAN, y la
  ! direccion es la que en AE1 tenia la SVI del core: los equipos finales
  ! no cambian de gateway ni de IP en AE2.
  ! ---------------------------------------------------------------
  interface Gi0/0.10
   description VLAN 10 - DATOS/ADMINISTRACION - gateway de la VLAN
   encapsulation dot1Q 10
   ip address 10.10.10.1 255.255.255.0
   no shutdown
  !
  interface Gi0/0.11
   description VLAN 11 - DATOS GENERALES - gateway de la VLAN
   encapsulation dot1Q 11
   ip address 10.10.11.1 255.255.255.0
   no shutdown
  !
  interface Gi0/0.20
   description VLAN 20 - PRODUCCION - gateway de la VLAN
   encapsulation dot1Q 20
   ip address 10.10.20.1 255.255.255.0
   no shutdown
  !
  interface Gi0/0.30
   description VLAN 30 - CCTV - gateway de la VLAN
   encapsulation dot1Q 30
   ip address 10.10.30.1 255.255.255.0
   no shutdown
  !
  interface Gi0/0.40
   description VLAN 40 - VOIP - gateway de la VLAN
   encapsulation dot1Q 40
   ip address 10.10.40.1 255.255.255.0
   no shutdown
  !
  interface Gi0/0.50
   description VLAN 50 - WI-FI - gateway de la VLAN
   encapsulation dot1Q 50
   ip address 10.10.50.1 255.255.255.0
   no shutdown
  !
  interface Gi0/0.99
   description VLAN 99 - GESTION - gateway de la VLAN
   encapsulation dot1Q 99
   ip address 10.10.99.1 255.255.255.0
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Enlace al firewall perimetral (dentro del rack 42U del MDF)
  !
  ! En AE1 el firewall estaba conectado al core; en AE2 cuelga de este
  ! router, que pasa a ser el borde interno de la planta.
  ! Gi0/2 queda libre como reserva de expansion.
  ! ---------------------------------------------------------------
  interface Gi0/1
   description NF-01B -> ASA5505 Gig0/1 (inside) - 172.16.0.0/30
   ip address 172.16.0.1 255.255.255.252
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Tabla de rutas: el default sale por el firewall hacia el borde
  !
  ! Las 7 VLANs son redes directamente conectadas a las subinterfaz, y
  ! el unico destino que falta es Internet. No hace falta ninguna ruta
  ! estatica: esa es la ventaja de mover el gateway aca.
  ! ---------------------------------------------------------------
  ip route 0.0.0.0 0.0.0.0 172.16.1.1
  !
  ! ---------------------------------------------------------------
  ! Servidor DHCP de la planta (en AE1 lo era el core)
  !
  ! El servidor esta en la VLAN 99 y los pedidos llegan por la
  ! subinterfaz Gi0/0.99, que ya esta en esa VLAN: por eso NO hace
  ! falta 'ip helper-address'. Si algun dia el DHCP se moviera a una
  ! sola maquina de la VLAN 99, se agrega en cada subinterfaz:
  !   ip helper-address 10.10.99.13
  !
  ! Las camaras (V30), los AP (V50) y las impresoras llevan IP
  ! estatica: en Packet Tracer no todos los clientes DHCP de camara y
  ! AP son confiables.
  ! ---------------------------------------------------------------
  ip dhcp excluded-address 10.10.10.1 10.10.10.59
  ip dhcp pool V10
   network 10.10.10.0 255.255.255.0
   default-router 10.10.10.1
   dns-server 10.10.99.11 10.10.99.12
   domain-name papelmisionero.local
   range 10.10.10.100 10.10.10.199
   exit
  !
  ip dhcp excluded-address 10.10.11.1 10.10.11.59
  ip dhcp pool V11
   network 10.10.11.0 255.255.255.0
   default-router 10.10.11.1
   dns-server 10.10.99.11 10.10.99.12
   domain-name papelmisionero.local
   range 10.10.11.100 10.10.11.199
   exit
  !
  ip dhcp excluded-address 10.10.20.1 10.10.20.59
  ip dhcp pool V20
   network 10.10.20.0 255.255.255.0
   default-router 10.10.20.1
   dns-server 10.10.99.11 10.10.99.12
   domain-name papelmisionero.local
   range 10.10.20.100 10.10.20.199
   exit
  !
  ip dhcp excluded-address 10.10.40.1 10.10.40.59
  ip dhcp pool V40
   network 10.10.40.0 255.255.255.0
   default-router 10.10.40.1
   dns-server 10.10.99.11 10.10.99.12
   domain-name papelmisionero.local
   range 10.10.40.100 10.10.40.199
   option 129 ip 10.10.99.10
  ! option 129 = auto-registro de los telefonos IP contra el Call
  ! Agent; en el hardware real seria la central UCM6304 (Seccion IV)
   exit
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
   logging synchronous
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

Después de pegar, escribí a mano:

```
copy running-config startup-config
```
y dos veces Enter (una para confirmar el destino, otra para confirmar el nombre).

### Qué hace este bloque, en 4 puntos

1. **`Gi0/0` queda sin IP y en trunk.** Es la interfaz física hacia el core, y su trabajo
   es sólo transportar el 802.1Q. Las IPs viven en las subinterfaz.
2. **7 subinterfaz, una por VLAN.** El número de la subinterfaz es el número de la VLAN
   (`encapsulation dot1Q 10` en `Gi0/0.10`), y la dirección es la que en AE1 tenía la SVI
   del core. Por eso los 135 equipos finales no cambian ni una IP.
3. **4 pools de DHCP** (`V10`, `V11`, `V20`, `V40`), con `option 129` en el de la VLAN
   40, que es lo que hace que los teléfonos se registren solos contra la central.
4. **`Gi0/1` hacia el firewall** (172.16.0.0/30) y **una sola ruta por defecto** hacia el
   172.16.1.1. No hay ninguna ruta estática a las VLANs: son redes directamente
   conectadas a las subinterfaz. Ese es el beneficio de haber movido el gateway acá.

**Verificación 1 — las interfaces:**

```
   R1-INTERVLAN# show ip interface brief
```

`Gi0/0` tiene que salir **`unassigned`**. Si tiene dirección, el diseño está mal: la física
que sube al core no lleva IP. Y las 7 subinterfaz tienen que estar `up/up`.

**Verificación 2 — los gateways:**

```
   R1-INTERVLAN# ping 10.10.10.1
   R1-INTERVLAN# ping 10.10.11.1
   R1-INTERVLAN# ping 10.10.20.1
   R1-INTERVLAN# ping 10.10.30.1
   R1-INTERVLAN# ping 10.10.40.1
   R1-INTERVLAN# ping 10.10.50.1
   R1-INTERVLAN# ping 10.10.99.1
```

Los 7 tienen que responder. **Si alguno queda `down` en vez de `up/up`, no es problema del
router**: es que el `SW-CORE-MDF` todavía no tiene cargada esa VLAN en el trunk `Gi0/2`,
y eso se arregla en el paso 5. Anotá cuáles fallan y seguí.

**Verificación 3 — las rutas:**

```
   R1-INTERVLAN# show ip route
```

9 rutas `C` (las 7 VLANs y los dos `/30`) y un `S*` con `0.0.0.0/0 → 172.16.1.1`.
**Si aparece alguna ruta estática hacia una VLAN, hay un error de configuración.**

---

## Paso 5 — El switch core, como conmutador de capa 2 puro (25 min)

Clic derecho en `SW-CORE-MDF` → **CLI** → pegá el bloque entero:

```
  !======================================================================
  !       SW-CORE-MDF - Switch Core L2 del MDF (Centro de Computo)       !
  !   24p + uplinks · L2 PURO · raiz RSTP · trunk al router inter-VLAN   !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname SW-CORE-MDF
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    SW-CORE-MDF  -  Centro de Computo Principal  -  Papel Misionero
    Switch Core L2 (AE2). Gestion: 10.10.99.2   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  ! ---------------------------------------------------------------
  ! VLANs (Tabla II del informe AE1, sin cambios)
  ! ---------------------------------------------------------------
  vlan 10
   name DATOS/ADMINISTRACION
  !
  vlan 11
   name DATOS GENERALES
  !
  vlan 20
   name PRODUCCION
  !
  vlan 30
   name CCTV
  !
  vlan 40
   name VOIP
  !
  vlan 50
   name WI-FI
  !
  vlan 99
   name GESTION
  !
  vlan 999
   name SIN-USO (NATIVE DE TRUNK)
  !
  ! ---------------------------------------------------------------
  ! AE2 - EL CORE YA NO RUTEA ENTRE VLANs (consigna 6)
  !
  ! En AE1 el gateway de las 7 VLANs era este switch, con una SVI por
  ! VLAN e 'ip routing'. En AE2 esa funcion pasa al router R1-INTERVLAN,
  ! que entra por Gi0/2 con 7 subinterfaz 802.1Q. Este switch queda como
  ! L2 puro: solo conmutacion, VLANs y Spanning Tree.
  !
  ! La unica IP de capa 3 que queda en el core es la de gestion (VLAN 99),
  ! que ahora es 10.10.99.2 porque el .1 lo quedo el router.
  ! ---------------------------------------------------------------
  no ip routing
  !
  ! ---------------------------------------------------------------
  ! Backbone: uplinks a los IDF y a los bancos del MDF (Tablas I, V y VI)
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo de core no expone 8 puertos
  ! de uplink, renombra en bloque las interfaces Fa0/1 .. Fa0/15 con el
  ! prefijo real que muestre el equipo antes de pegar este archivo.
  ! ---------------------------------------------------------------
  interface Gi0/1
   description UPLINK IN-RACK -> SW-ADM-A (mismo rack 42U del MDF)
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 10,30,40,50,99
   no shutdown
  !
  interface Fa0/13
   description ENLACE IN-RACK -> SW-ADM-B Gi0/2 - RESPALDO del anillo del MDF
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 10,30,40,50,99
   no shutdown
  !
  ! Enlace de respaldo (consigna 2): RSTP lo mantiene en alternate
  ! (bloqueado) y conmuta solo si se corta el principal. El costo
  ! 40000 es mayor que el default de 1 Gb (20000) para que el
  ! alternate se elija siempre, sin depender del desempate.
   spanning-tree cost 40000
  !
  interface Fa0/1
   description BACKBONE D-02 -> SW-ACPIO (242 m) - fibra OS2 12 hilos en ducto HDPE
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  interface Fa0/2
   description BACKBONE D-01 -> SW-PROD (245 m) - fibra OS2 12 hilos en ducto HDPE
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,20,30,40,50,99
   no shutdown
  !
  interface Fa0/14
   description ENLACE IN-RACK -> SW-PROD-B Gi0/2 - RESPALDO del anillo del MDF
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,20,30,40,50,99
   no shutdown
  !
  ! Enlace de respaldo (consigna 2): RSTP lo mantiene en alternate
  ! (bloqueado) y conmuta solo si se corta el principal. El costo
  ! 40000 es mayor que el default de 1 Gb (20000) para que el
  ! alternate se elija siempre, sin depender del desempate.
   spanning-tree cost 40000
  !
  interface Fa0/3
   description BACKBONE D-03 -> SW-CALID (111 m) - fibra OS2 12 hilos en ducto HDPE
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  interface Fa0/4
   description BACKBONE D-04 -> SW-EMPAQ (117 m) - fibra OS2 12 hilos en ducto HDPE
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  interface Fa0/5
   description BACKBONE D-05 -> SW-GUARD (236 m) - fibra OS2 12 hilos en ducto HDPE
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  interface Fa0/6
   description BACKBONE D-06 -> SW-GUARD (80 m) - ENLACE DE RESPALDO
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  ! Enlace de respaldo (consigna 2): RSTP lo mantiene en alternate
  ! (bloqueado) y conmuta solo si se corta el principal. El costo
  ! 40000 es mayor que el default de 1 Gb (20000) para que el
  ! alternate se elija siempre, sin depender del desempate.
   spanning-tree cost 40000
  !
  interface Fa0/7
   description BACKBONE D-07 -> SW-RECEP (176 m) - fibra OS2 12 hilos en ducto HDPE
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  interface Fa0/8
   description BACKBONE D-08 -> SW-BASCU (165 m) - fibra OS2 12 hilos en ducto HDPE
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  interface Fa0/15
   description BACKBONE D-09 -> SW-BASCU (165 m) - ENLACE DE RESPALDO
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  ! Enlace de respaldo (consigna 2): RSTP lo mantiene en alternate
  ! (bloqueado) y conmuta solo si se corta el principal. El costo
  ! 40000 es mayor que el default de 1 Gb (20000) para que el
  ! alternate se elija siempre, sin depender del desempate.
   spanning-tree cost 40000
  !
  ! ---------------------------------------------------------------
  ! Trunk de las 7 VLANs hacia el router de interconexion (consigna 6).
  ! Tiene que ir por Gi0/2, que en AE1 estaba libre.
  !
  ! ADVERTENCIA PACKET TRACER: si tu core no expone Gi0/2, mové el uplink
  ! de SW-ADM-A (Gi0/1 del core) a un Fa0/x libre y poné el router ahi.
  ! ---------------------------------------------------------------
  interface Gi0/2
   description NF-01 -> R1-INTERVLAN Gi0/0 (router-on-a-stick: 7 subinterfaz dot1Q)
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 10,11,20,30,40,50,99
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Servidores y central IP en el rack (VLAN 99)
  !
  ! Fa0/9 queda LIBRE: en AE2 el firewall ya no cuelga del core, lo
  ! atiende R1-INTERVLAN. Se reserva para un eventual segundo trunk al
  ! router o para ampliar el rack.
  ! ---------------------------------------------------------------
  interface Fa0/10
   description Servidor de Archivos (FTP/HTTP) + DNS, IP 10.10.99.11
   switchport mode access
   switchport access vlan 99
   spanning-tree portfast
   spanning-tree bpduguard enable
   no shutdown
  !
  interface Fa0/11
   description Servidor de Correo (SMTP/POP3), IP 10.10.99.12
   switchport mode access
   switchport access vlan 99
   spanning-tree portfast
   spanning-tree bpduguard enable
   no shutdown
  !
  interface Fa0/12
   description Central IP emulada en Packet Tracer (sustituye a la UCM6304), IP 10.10.99.10
   switchport mode access
   switchport access vlan 99
   spanning-tree portfast
   spanning-tree bpduguard enable
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Unica interfaz de capa 3 del core: la de gestion (consigna 3 y 7)
  !
  ! El gateway ya no es el .1: el .1 es la subinterfaz Gi0/0.99 del
  ! router. Por eso el core necesita 'ip default-gateway' para que lo
  ! alcancen por SSH desde la VLAN 99 y para responderle al router.
  ! ---------------------------------------------------------------
  interface Vlan99
   description SVI VLAN 99 - GESTION (unica IP de capa 3 del core)
   ip address 10.10.99.2 255.255.255.0
   no shutdown
  !
  ip default-gateway 10.10.99.1
  !
  ! ---------------------------------------------------------------
  ! Spanning Tree: el core es la raiz de la red (consigna 2)
  !
  ! Con prioridad 4096 en todas las VLANs, los uplinks de los IDF son
  ! root port y los enlaces de respaldo quedan en alternate.
  ! ---------------------------------------------------------------
  spanning-tree mode rapid-pvst
  spanning-tree vlan 10-99 priority 4096
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
   logging synchronous
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

**Qué cambió respecto de AE1, y es lo que hay que comprobar después de pegar:**

| | Tiene que estar | No tiene que estar |
|---|---|---|
| Ruteo | `no ip routing` | `ip routing` |
| SVI de datos | — | `interface Vlan10` … `interface Vlan50` |
| SVI de gestión | `Vlan99` con `10.10.99.2` | `10.10.99.1` (esa quedó en el router) |
| Default-gateway | `ip default-gateway 10.10.99.1` | — |
| DHCP | — | `ip dhcp pool ...` (lo sirve el router) |
| Rutas estáticas | — | `ip route ...` |
| Trunk al router | `Gi0/2` con las 7 VLANs | — |
| Enlace al firewall | — | `Fa0/9` con el ASA (ahora va el router) |

**Verificación 1 — el core tiene que ser L2:**

```
   SW-CORE-MDF# show ip interface brief
```

**Una sola línea de IP**: `Vlan99  10.10.99.2  up  up`. Si aparece `Vlan10`, `Vlan11` o
cualquier otra, quedó configuración de AE1.

**Verificación 2 — el trunk del router:**

```
   SW-CORE-MDF# show interfaces trunk
```

La línea de `Gi0/2` tiene que decir `10,11,20,30,40,50,99`. **Es el único trunk de toda
la red que lleva las 7 VLANs**, y es el que hace funcionar la consigna 6. Si le falta
una, esa VLAN no tiene gateway y en el paso 4 va a seguir dando `down`.

**Verificación 3 — el core es la raíz del spanning tree:**

```
   SW-CORE-MDF# show spanning-tree vlan 10 | include This bridge
   This bridge is the root
```

**Verificación 4 — el camino completo, que es la prueba de la consigna 6:**

Ahora que el trunk está cargado, volvé al router y las 7 subinterfaz tienen que haber
subido a `up/up`. Después:

```
   SW-CORE-MDF# ping 10.10.99.1
```

Si no responde, al core le falta el `ip default-gateway 10.10.99.1`. **Es el error número
uno de AE2** y el más frecuente: el switch tiene su IP de gestión puesta y `up/up`, y sin
 embargo no contesta, porque sin default-gateway no sabe salir de su propia VLAN.

---

## Paso 6 — El switch piloto, y después los otros 9 (50 min)

**Configurá uno solo primero y verificá en detalle antes de tocar los otros nueve.** Si
el piloto tiene un error, nueve configuraciones quedan con el mismo error y es más
difícil de encontrar. Por eso el piloto es `SW-ACPIO`, que es el IDF más completo.

### 6.1 — `SW-ACPIO` (15 puertos, 5 tipos de equipo distintos)

Clic derecho → **CLI** → pegá el bloque entero:

```
  !======================================================================
  !                        SW-ACPIO - IDF Acopio                         !
  !            15 puertos activos · trunk VLAN 11,30,40,50,99            !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname SW-ACPIO
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    SW-ACPIO  -  IDF Acopio
    Gestion: 10.10.99.23   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  spanning-tree mode rapid-pvst
  !
  ! ---------------------------------------------------------------
  ! VLANs presentes en este edificio (Tabla II del informe)
  ! ---------------------------------------------------------------
  vlan 11
   name DATOS GENERALES
  !
  vlan 30
   name CCTV
  !
  vlan 40
   name VOIP
  !
  vlan 50
   name WI-FI
  !
  vlan 99
   name GESTION
  !
  vlan 999
   name SIN-USO (NATIVE DE TRUNK)
  !
  ! ---------------------------------------------------------------
  ! Uplink(s) de backbone hacia el Core (trunk 802.1Q)
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo no expone Gi0/1 / Gi0/2,
  ! renombra en bloque 'interface GigabitEthernet0/' por el prefijo real
  ! que muestre el equipo (por ejemplo 'interface FastEthernet0/23').
  ! ---------------------------------------------------------------
  interface Gi0/1
   description BACKBONE D-02 -> SW-CORE-MDF (242 m) - fibra OS2 12 hilos
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! SVI de gestion en VLAN 99
  !
  ! En AE1 este switch no necesitaba default-gateway porque el core
  ! ruteaba entre VLANs. En AE2 el gateway es el router, asi que sin
  ! esta linea el switch no responde al ping de control ni acepta SSH.
  ! ---------------------------------------------------------------
  interface Vlan99
   description SVI Gestion - 10.10.99.23
   ip address 10.10.99.23 255.255.255.0
   no shutdown
  !
  ip default-gateway 10.10.99.1
  !
  ! ---------------------------------------------------------------
  ! Puertos de acceso: 15 puertos = 15 equipos
  ! Orden: PCs, telefonos IP, impresoras, camaras IP y AP Wi-Fi.
  ! La description arranca con la etiqueta de la roseta/periscopio
  ! (consigna 3), para que el puerto se identifique mirando la patchera.
  ! ---------------------------------------------------------------
  interface Fa0/1
   description [PM-ACO-1-001-D] Puesto 1 - datos - PC-ACPIO-01
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/2
   description [PM-ACO-1-002-D] Puesto 2 - datos - PC-ACPIO-02
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/3
   description [PM-ACO-1-003-D] Puesto 3 - datos - PC-ACPIO-03
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/4
   description [PM-ACO-1-004-V] Telefono IP puesto 1 - voz - TEL-ACPIO-01
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/5
   description [PM-ACO-1-005-V] Telefono IP puesto 2 - voz - TEL-ACPIO-02
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/6
   description [PM-ACO-1-006-V] Telefono IP puesto 3 - voz - TEL-ACPIO-03
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/7
   description [PM-ACO-1-007-I] Impresora / fotocopiadora 1 - IMPR-ACPIO-01
   switchport mode access
   switchport access vlan 11
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/8
   description [PM-ACO-1-008-C] Camara IP 1 - CCTV - CAM-ACPIO-01
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/9
   description [PM-ACO-1-009-C] Camara IP 2 - CCTV - CAM-ACPIO-02
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/10
   description [PM-ACO-1-010-C] Camara IP 3 - CCTV - CAM-ACPIO-03
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/11
   description [PM-ACO-1-011-C] Camara IP 4 - CCTV - CAM-ACPIO-04
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/12
   description [PM-ACO-1-012-C] Camara IP 5 - CCTV - CAM-ACPIO-05
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/13
   description [PM-ACO-1-013-C] Camara IP 6 - CCTV - CAM-ACPIO-06
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/14
   description [PM-ACO-1-014-W] Punto de acceso Wi-Fi 1 - AP-ACPIO-01
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/15
   description [PM-ACO-1-015-W] Punto de acceso Wi-Fi 2 - AP-ACPIO-02
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

**Verificación del piloto, en detalle. Las cinco cosas tienen que dar bien:**

```
   SW-ACPIO# show vlan brief
   SW-ACPIO# show interfaces trunk
   SW-ACPIO# show interfaces description
   SW-ACPIO# ping 10.10.99.1
   SW-ACPIO# ping 10.10.11.1
```

| Comando | Lo que tiene que dar |
|---|---|
| `show vlan brief` | las VLANs 11, 30, 40, 50, 99 y 999. **Ni la 10 ni la 20**: son de Administración y de Producción |
| `show interfaces trunk` | un solo trunk, el `Gi0/1`, con `11,30,40,50,99`. **Sin la 999** en la lista |
| `show interfaces description` | cada puerto arranca con la etiqueta de la roseta entre corchetes: `[PM-ACO-1-001-D]` |
| `ping 10.10.99.1` | responde: el default-gateway está bien |
| `ping 10.10.11.1` | responde: el router tiene la subinterfaz de la VLAN 11 viva |

### 6.2 — Los otros 9 switches

Mismo procedimiento: **CLI → pegar el bloque entero.** El orden de pegado va del edificio
con más puertos al que menos, así los errores aparecen temprano:

| # | Archivo a pegar | Puertos | Gestión | VLANs del edificio | Uplinks |
|---|---|---|---|---|---|
| 1 | `SW-ADM-A.txt` | 24 | `10.10.99.21` | 10, 30, 40, 50, 99 | Gi0/1 + Gi0/2 |
| 2 | `SW-ADM-B.txt` | 24 | `10.10.99.22` | 10, 30, 40, 50, 99 | Gi0/2 (respaldo) + Gi0/1 |
| 3 | `SW-PROD-A.txt` | 13 | `10.10.99.24` | 11, 20, 30, 40, 50, 99 | Gi0/1 + Gi0/2 |
| 4 | `SW-PROD-B.txt` | 13 | `10.10.99.25` | 11, 20, 30, 40, 50, 99 | Gi0/2 (respaldo) + Gi0/1 |
| 5 | `SW-CALID.txt` | 13 | `10.10.99.26` | 11, 30, 40, 50, 99 | Gi0/1 |
| 6 | `SW-EMPAQ.txt` | 13 | `10.10.99.27` | 11, 30, 40, 50, 99 | Gi0/1 |
| 7 | `SW-RECEP.txt` | 9 | `10.10.99.29` | 11, 30, 40, 50, 99 | Gi0/1 |
| 8 | `SW-GUARD.txt` | 7 | `10.10.99.28` | 11, 30, 40, 50, 99 | Gi0/1 + Gi0/2 (respaldo) |
| 9 | `SW-BASCU.txt` | 4 | `10.10.99.30` | 11, 30, 40, 50, 99 | Gi0/1 + Gi0/2 (respaldo) |

Los cuatro que llevan uplink de respaldo son `SW-ADM-B`, `SW-PROD-B`, `SW-GUARD` y
`SW-BASCU`. Después de pegarlos, comprobá que su `Gi0/2` tiene `spanning-tree cost 40000`:

```
   SW-BASCU# show running-config interface Gi0/2 | include cost
   spanning-tree cost 40000
```

Ese 40000 es lo que hace que RSTP bloquee **siempre** ese enlace y no el otro. Con el
default de 1 Gb (20000) en los dos, la elección dependería del ID de bridge, que no es
predecible a simple vista. Con costos distintos, es determinista y se puede defender.

**Verificación de los 10:**

```
   SW-CORE-MDF# show spanning-tree inconsistentports
   SW-CORE-MDF# show spanning-tree | include Altn
   SW-ACPIO# show cdp neighbors
```

| Comando | Esperado |
|---|---|
| `show spanning-tree inconsistentports` | **sin salida.** Cualquier línea es un error grave: el switch está descartando BPDU |
| `show spanning-tree \| include Altn` | **exactamente 4** puertos en `Altn Blk`. Ni 3 ni 5 |
| `show cdp neighbors` en un switch de acceso | sólo `SW-CORE-MDF`: los switches no se ven entre sí, se ven a través del core |

---

## Paso 7 — Firewall, router de borde y carriers (20 min)

### 7.1 — El `ASA5505`

**Este archivo es distinto a los demás: ya empieza con `enable` y `configure terminal`,**
así que también se pega entero desde la CLI sin tipear nada antes. Terminá con
`write memory` en vez del `copy`, porque el ASA no acepta el `copy run start`.

```
  !======================================================================
  !         ASA5505 - Firewall perimetral del Centro de Computo          !
  !inside 172.16.0.2/30 · outside 172.16.1.1/30 · NAT + servicios publicados!
  !======================================================================
  enable
  configure terminal

  ! ---------------------------------------------------------------
  ! Administracion del firewall
  ! ---------------------------------------------------------------
  enable password PapelMisionero2026
  passwd PapelMisionero2026
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  hostname ASA-MDF
  no names
  service password-encryption
  name 10.10.0.0 255.255.0.0 RED-INTERNA
  !
  ! ---------------------------------------------------------------
  ! AE2: el inside paso a mirar a R1-INTERVLAN, no al core.
  ! outside y sus NAT quedan igual que en AE1.
  !
  ! Interfaces: outside hacia R1-EDGE, inside hacia R1-INTERVLAN.
  ! Si tu Packet Tracer rotula los puertos como 'Port 1' / 'Port 2',
  ! reemplaza Gig0/0 y Gig0/1 por esos nombres.
  ! ---------------------------------------------------------------
  interface Gig0/0
   nameif outside
   security-level 0
   ip address 172.16.1.1 255.255.255.252
   no shutdown
  exit
  !
  interface Gig0/1
   nameif inside
   security-level 100
   ip address 172.16.0.2 255.255.255.252
   no shutdown
  exit
  !
  interface Management0/0
   management-only
   no shutdown
  exit
  !
  ! ---------------------------------------------------------------
  ! La red interna vive detras de R1-INTERVLAN, que es el que hace
  ! el ruteo entre VLANs (consigna 6). El salto siguiente es .1.
  ! ---------------------------------------------------------------
  route inside 10.10.0.0 255.255.0.0 172.16.0.1
  !
  ! ---------------------------------------------------------------
  ! NAT: salida PAT de toda la red interna hacia el carrier 1
  ! ---------------------------------------------------------------
  access-list NAT-OUT extended permit ip RED-INTERNA any
  nat (inside,outside) source dynamic NAT-OUT interface outside
  !
  ! ---------------------------------------------------------------
  ! Servicio publicado hacia afuera: solo el servidor de archivos
  ! (Tabla X: medio y servicios de la planta)
  ! ---------------------------------------------------------------
  access-list PUB-WEB extended permit tcp any host 10.10.99.11 eq www
  access-list PUB-WEB extended permit tcp any host 10.10.99.11 eq ftp
  static (inside,outside) tcp 10.10.99.11 80 203.0.113.3 80
  static (inside,outside) tcp 10.10.99.11 21 203.0.113.3 21
  !
  ! ---------------------------------------------------------------
  ! Servicio de inspeccion. Packet Tracer corre ASA 8.x; en un
  ! firewall 9.x real esto se reemplaza por un policy-map de inspect.
  ! ---------------------------------------------------------------
  fixup protocol dns maximum 512
  !
  ! ---------------------------------------------------------------
  ! Administracion desde VLAN 99 (inside): solo SSH con clave
  ! ---------------------------------------------------------------
  ssh 10.10.99.0 255.255.255.0 management
  ssh timeout 30
  no http 0.0.0.0 0.0.0.0
  no http enable
  crypto key generate rsa modulus 2048
  logging host inside 10.10.99.11
  !
  write memory
  end
  copy running-config startup-config
```

**Lo único que hay que mirar** es la numeración del `/30` con el router, porque se
invirtió respecto de AE1:

| | Quién es el `.1` | Quién es el `.2` |
|---|---|---|
| **AE1** | `ASA5505 Gig0/1` (inside) | `SW-CORE-MDF Fa0/9` |
| **AE2** | **`R1-INTERVLAN Gi0/1`** | **`ASA5505 Gig0/1` (inside)** |

Si lo dejás como en AE1, los dos tienen `172.16.0.1` en el mismo enlace y no sale nada.

### 7.2 — El `R1-EDGE` y los dos carriers

Estos tres archivos **no cambian respecto de AE1**: se pegan y listo.

```
  !======================================================================
  !           R1-EDGE - Router de borde del Centro de Computo            !
  !    2911 · 2 acometidas de ISP por rutas separadas · NAT overload     !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname R1-EDGE
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    R1-EDGE  -  Router de borde  -  Papel Misionero
  ^
  !
  ! ---------------------------------------------------------------
  ! Interfaz hacia el firewall perimetral (dentro del rack del MDF)
  ! ---------------------------------------------------------------
  interface Gi0/0
   description NF-02 -> ASA5505 outside - 172.16.1.0/30
   ip address 172.16.1.2 255.255.255.252
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Acometida ISP 1 (principal) e ISP 2 (respaldo, ruta separada)
  ! ---------------------------------------------------------------
  interface Gi0/1
   description ISP-1 -> Carrier A - 203.0.113.0/29
   ip address 203.0.113.2 255.255.255.248
   no shutdown
  !
  interface Gi0/2
   description ISP-2 -> Carrier B - 198.51.100.0/29
   ip address 198.51.100.2 255.255.255.248
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Tabla de rutas: la red interna se alcanza por el firewall
  ! ---------------------------------------------------------------
  ip route 10.10.0.0 255.255.0.0 172.16.1.1
  ip route 0.0.0.0 0.0.0.0 203.0.113.1
  ip route 0.0.0.0 0.0.0.0 198.51.100.1 20
  !
  ! ---------------------------------------------------------------
  ! NAT de salida de toda la planta hacia los dos carriers
  ! ---------------------------------------------------------------
  ip nat inside source list RED-LOCAL interface Gi0/1 overload
  ip nat inside source list RED-LOCAL interface Gi0/2 overload
  ip access-list extended RED-LOCAL
   permit ip 10.10.0.0 0.0.255.0 any
   deny   ip any any
  !
  ip ssh version 2
  line con 0
   password PapelMisionero2026
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

```
  !======================================================================
  !     ISP-A - carrier modelado para poder testear el NAT del borde     !
  !  no pertenece a la red de la planta: representa el servicio externo  !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname ISP-A
  no ip domain-lookup
  ip dhcp pool ISP-A-LAN
   network 192.168.101 255.255.255.0
   default-router 192.168.101.1
   dns-server 8.8.8.8
   exit
  !
  interface Fa0/0
   description WAN -> R1-EDGE (203.0.113.0/29)
   ip address 203.0.113.1 255.255.255.248
   no shutdown
  !
  interface Fa0/1
   description LAN de clientes del carrier
   ip address 192.168.101.1 255.255.255.0
   no shutdown
  !
  ip route 0.0.0.0 0.0.0.0 203.0.113.2
  ip nat inside source list ISP-A-ACL interface Fa0/0 overload
  ip access-list extended ISP-A-ACL
   permit ip 192.168.101 0.0.0.0 any
   deny   ip any any
  !
  line vty 0 4
   password PapelMisionero2026
   login
  !
  end
  ! copy running-config startup-config
```

```
  !======================================================================
  !     ISP-B - carrier modelado para poder testear el NAT del borde     !
  !  no pertenece a la red de la planta: representa el servicio externo  !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname ISP-B
  no ip domain-lookup
  ip dhcp pool ISP-B-LAN
   network 192.168.102 255.255.255.0
   default-router 192.168.102.1
   dns-server 8.8.8.8
   exit
  !
  interface Fa0/0
   description WAN -> R1-EDGE (198.51.100.0/29)
   ip address 198.51.100.1 255.255.255.248
   no shutdown
  !
  interface Fa0/1
   description LAN de clientes del carrier
   ip address 192.168.102.1 255.255.255.0
   no shutdown
  !
  ip route 0.0.0.0 0.0.0.0 198.51.100.2
  ip nat inside source list ISP-B-ACL interface Fa0/0 overload
  ip access-list extended ISP-B-ACL
   permit ip 192.168.102 0.0.0.0 any
   deny   ip any any
  !
  line vty 0 4
   password PapelMisionero2026
   login
  !
  end
  ! copy running-config startup-config
```

**Verificación — el camino completo de borde, sin necesidad de equipos finales:**

```
   R1-INTERVLAN# ping 172.16.0.2      ! el firewall
   R1-INTERVLAN# ping 172.16.1.1      ! el outside del firewall
   R1-INTERVLAN# ping 203.0.113.1     ! el carrier A
   R1-INTERVLAN# ping 192.168.101.10  ! el host de Internet
```

Los cuatro tienen que responder. El último es la prueba de que toda la cadena de borde
sirve: router → firewall → router de borde → carrier → host.

---

## Paso 8 — Configurar los 135 equipos finales (45 min)

### 8.1 — Las 41 PC

*Desktop → IP Configuration → **DHCP***. No toques nada más: el router manda la IP, el
gateway, el DNS y el nombre de dominio.

**Esperado:** una IP de `10.10.10.x` (Administración), `10.10.11.x` (los 6 IDF) o
`10.10.20.x` (Producción), con máscara /24 y gateway el `.1` de esa VLAN.

En el router, `show ip dhcp binding` tiene que mostrar una línea por equipo que pidió
dirección, y `show ip dhcp pool` tiene que dar los 4 pools (`V10`, `V11`, `V20`, `V40`).
El rango es `.100` a `.199` en los cuatro.

**La prueba de que el DHCP lo sirve el router y no el core:** en el `SW-CORE-MDF`, el
comando `show ip dhcp binding` tiene que dar error de sintaxis, porque ese switch ya no
tiene ningún pool. Si aparece uno, quedó configuración de AE1.

### 8.2 — Las 33 cámaras, los 14 AP y las 8 impresoras

Todos con **IP estática**, según la columna de la etiqueta de cada equipo. Nunca por DHCP.

| Tipo | Rango de IP | Gateway | DNS |
|---|---|---|---|
| Cámaras (VLAN 30) | `10.10.30.11` – `10.10.30.43` | `10.10.30.1` | `10.10.99.11` |
| AP (VLAN 50) | `10.10.50.11` – `10.10.50.24` | `10.10.50.1` | `10.10.99.11` |
| Impresoras | `10.10.10.51-.53` (ADM), `10.10.11.31/.41/.51/.61`, `10.10.20.51` | el de su VLAN | `10.10.99.11` |

**El AP además necesita dos cosas que no son la IP:** un **SSID** (por ejemplo
`PapelMisionero`) y un **canal** (1). Sin SSID no se asocia ningún cliente, y la VLAN 50
queda como una VLAN con IPs pero sin LAN wirelessly real.

*Por qué IP estática y no DHCP:* los clientes DHCP de cámara y de AP de Packet Tracer no
son confiables, y en producción una cámara tiene que conservar la misma IP para que el
grabador y el sistema de gestión la encuentren siempre en el mismo lugar. Esa es la
respuesta para la defensa.

### 8.3 — Los 39 teléfonos IP

Configurá la IP por DHCP (VLAN 40) y el **tipo de servidor TFTP o Call Agent en
`10.10.99.10`**, que es la central. Con la `option 129` que manda el pool del router, el
teléfono se registra solo contra la central: no hay que tocar la planilla de extensiones
a mano.

**Si tu Packet Tracer no trae Call Agent**, configurá la extensión a mano en cada
teléfono y aceptá que sólo se pruebe el alcance de la VLAN 40 y la alimentación PoE: ping
del teléfono al gateway, y el consumo en `show power inline`. La planilla de extensiones
queda igual de válida para el informe.

### 8.4 — Los dos servidores y el Call Agent

| Equipo | Servicio | IP | Gateway | DNS |
|---|---|---|---|---|
| `SRV-ARCHIVOS` | FTP, HTTP y **DNS** | `10.10.99.11` | `10.10.99.1` | — |
| `SRV-CORREO` | SMTP y POP3 | `10.10.99.12` | `10.10.99.1` | `10.10.99.11` |
| `CALL-AGENT` | central IP emulada | `10.10.99.10` | `10.10.99.1` | `10.10.99.11` |

**Verificación final de los 135 puertos:**

```
   show interfaces description | include PM-
```

En los 10 switches juntos tiene que dar **exactamente 135 líneas**, una por puesto, y
cada una empieza con la etiqueta de la roseta entre corchetes. Si da menos, faltan
descripciones, y son los puertos que se cablearon sin pegar la configuración del switch.

---

## Paso 9 — El etiquetado (consigna 3) (45 min)

Esta es la consigna 3, y no es un detalle menor: es lo que hace que la red sea
mantenible por alguien que no seas vos.

**La regla, y es todo el sistema:** el mismo código en los tres puntos de cada
interconexión.

```
  LADO TERMINAL                          LADO RACK
 ┌───────────────────┐  patch cord  ┌──────────────┐  patch cord  ┌───────────┐
 │  ROSETA /         │ ═══════════► │  PATCHERA    │ ═══════════► │  SWITCH   │
 │  PERISCOPIO       │             │  PP-xxx-y    │              │  SW-xxx   │
 │  PM-GUA-1-001-D   │             │ PM-GUA-1-001 │              │ Fa0/1     │
 └───────────────────┘             └──────────────┘              └───────────┘
```

| | Formato | Ejemplo |
|---|---|---|
| Edificios | `ADM` `PRD` `ACO` `CAL` `EMP` `GUA` `REC` `BAS` | `GUA` = Guardias de Seguridad |
| Servicio | `D` datos · `V` voz · `I` impresora · `C` CCTV · `W` Wi-Fi | `PM-GUA-1-003-V` |
| Banco | `A` o `B` (Administración y Producción) · `1` (los IDF) | `PM-ADM-B-022-W` |
| Toma | 3 dígitos = número de puerto del switch | `014` = `Fa0/14` |

**Colores por VLAN**, que no reemplazan al código pero hacen detectar un patcheo mal
hecho antes de probarlo:

| VLAN | Color | VLAN | Color | VLAN | Color |
|---|---|---|---|---|---|
| 10 Datos/Adm | azul | 40 VoIP | blanco | 30 CCTV | negro |
| 11 Datos generales | celeste | 50 Wi-Fi | violeta | 99 Gestión | amarillo |
| 20 Producción | verde | | | | |

**Procedimiento, en este orden:**

1. **Imprimí las etiquetas.** Abrí `13_ETIQUETAS_IMPRIMIBLES.html` en el navegador y
   Ctrl+P: A4, escala 100 %, márgenes ninguno. Son 6 hojas de 24 etiquetas. Papel
   adhesivo **blanco mate** de 25 × 18 mm: el brillante reflects la luz del fluorescente
   del IDF y a la semana el código no se lee.
2. **Rotulá las 135 tomas del lado terminal**, antes de cablear. Un sticker por jack:
   el de datos en la roseta, el de voz en el periscopio.
3. **Rotulá los 135 puertos de las 10 patcheras**, en orden correlativo, **antes de
   patchear**. Patcheado de abajo hacia arriba, que es como se trabaja con el panel
   apoyado en la bandeja.
4. **En Packet Tracer** no hay stickers, pero la identificación está: la `description` de
   cada puerto lleva la etiqueta (`[PM-GUA-1-001-D] Puesto 1 - datos - PC-GUARD-01`), y el
   comando del punto 8.4 la devuelve. Opcionalmente agregá una anotación (la chincheta
   con ícono de nota) sobre cada dispositivo con el código de su patchera, para que en la
   presentación se vea la identificación en pantalla.

**Verificación:** elegí 5 puertos al azar y seguí la cadena completa. Los cuatro puntos
tienen que decir lo mismo:

| Punto | Ejemplo con `PM-GUA-1-001-D` |
|---|---|
| terminal | sticker en la roseta del puesto 1 |
| patchera | `PP-GUA-1` puerto `001`, con `SW-GUARD Fa0/1 · VLAN 11` debajo |
| switch | `show interfaces description` → `[PM-GUA-1-001-D]` |
| planilla | fila de `05_ETIQUETAS_AE2.csv` |

El **número de la toma tiene que ser el mismo en los cuatro**. Y anotá las 2 tomas de
voz de Administración sin equipo (`SW-ADM-A Fa0/23` y `Fa0/24`): se rotulan
`PM-ADM-A-023-V` y `PM-ADM-A-024-V` con la leyenda «libre». Una toma sin identificar es
una toma que se va a usar sin documentar.

---

## Paso 10 — Las 6 consignas, una por una (20 min)

Los seis comandos que demuestran las seis consignas, en orden. Este es el bloque que
después va a la defensa.

```
! CONSIGNA 1 — la topología completa, los 19 equipos y las 159 conexiones
SW-CORE-MDF# show cdp neighbors

! CONSIGNA 2 — los 4 enlaces de respaldo bloqueados por RSTP
SW-CORE-MDF# show spanning-tree | include Altn
SW-CORE-MDF# show spanning-tree inconsistentports
SW-GUARD#    show spanning-tree vlan 11

! CONSIGNA 3 — las 135 etiquetas, en los 3 puntos
SW-*.#       show interfaces description | include PM-

! CONSIGNA 4 — las 7 VLANs en los 11 switches
SW-*.#       show vlan brief

! CONSIGNA 5 — cada puerto en modo correcto
SW-*.#       show running-config | include switchport mode

! CONSIGNA 6 — el router con 7 subinterfaz es el gateway
R1-INTERVLAN# show ip interface brief
R1-INTERVLAN# show ip route
SW-CORE-MDF#  show ip interface brief
```

| Consigna | Lo que demuestra | Dónde está el detalle |
|---|---|---|
| **1** | 19 equipos de red, 137 finales, 159 cables | paso 2 y 3 de acá |
| **2** | 4 enlaces de respaldo, RSTP, 2 anillos | paso 11 de acá |
| **3** | 135 etiquetas en roseta, patchera y switch | paso 9 de acá |
| **4** | 7 VLANs + la 999, declaradas donde corresponde | `06_TABLA_PUERTOS_AE2.md` |
| **5** | 138 accesos y 15 troncales, uno por uno | `06_MATRIZ_TRUNKS_AE2.csv` |
| **6** | router con 7 subinterfaz `dot1Q`, core L2 puro | `02_PLAN_DATOS_AE2.md` §2 |

---

## Paso 11 — La redundancia medida (consigna 2) (40 min)

### 11.1 — Los 4 alternate, antes de tocar nada

```
   SW-GUARD#   show spanning-tree vlan 11
   SW-BASCU#   show spanning-tree vlan 11
   SW-ADM-B#   show spanning-tree vlan 10
   SW-PROD-B#  show spanning-tree vlan 20
```

| Switch | Puerto bloqueado | Extremo del core | Traza |
|---|---|---|---|
| `SW-GUARD` | `Gi0/2` (cost 40000) | `Fa0/6` | fibra, traza separada |
| `SW-BASCU` | `Gi0/2` (cost 40000) | `Fa0/15` | fibra, traza separada |
| `SW-ADM-B` | `Gi0/2` (cost 40000) | `Fa0/13` | in-rack, anillo del MDF |
| `SW-PROD-B` | `Gi0/2` (cost 40000) | `Fa0/14` | in-rack, anillo del MDF |

Que haya **4 y no 5** es lo importante. Un quinto alternate significa que un enlace que
debía estar en servicio está bloqueado, y se está perdiendo capacidad.

### 11.2 — La prueba de corte, una por enlace

**Preparación:** en el switch del edificio, un ping continuo a un equipo de **otro
edificio**, para que el corte del uplink se note. Si el destino fuera local, el corte no
se vería y la prueba no probaría nada.

```
   SW-GUARD# ping 10.10.11.101 repeat 200
   ! 10.10.11.101 = PC-BASCU-01, VLAN 11, otro edificio
```

En Packet Tracer se corta el cable con clic derecho sobre el cable → **Delete**, y se
repone con un cable nuevo en los mismos puertos.

| # | Se corta | A dónde cae el tráfico | Ping | `show spanning-tree` después |
|---|---|---|---|---|
| 1 | `D-05` (core `Fa0/5`) | por `D-06`, vía `Gi0/2` | se corta y vuelve, 2 a 6 s | `Gi0/2` pasa a `Root/Desg/Fwd` |
| 2 | `D-08` (core `Fa0/8`) | por `D-09`, vía `Gi0/2` | se corta y vuelve, 2 a 6 s | `Gi0/2` pasa a `Root/Desg/Fwd` |
| 3 | `Fa0/13` (respaldo) | no cambia | **no se corta** | todo igual |
| 4 | `Gi0/1` de `SW-ADM-A` | por `NF-03`, vía `SW-ADM-B` | se corta y vuelve, 2 a 6 s | `SW-ADM-B Gi0/2` pasa a `Root/Desg/Fwd` |

El caso **3** es el que más cuesta explicar y el más importante: cortar un enlace de
respaldo no corta el servicio, porque ese enlace no estaba transportando tráfico. Un
diseño bien hecho hace que la mitad de los enlaces sea invisible en operación normal.

El caso **4** demuestra el anillo: con el `SW-ADM-A` desconectado, los 24 puestos de
Administración siguen funcionando y llegan al core por el banco B. Con la topología de
AE1 eso no pasaba.

**Después de cada prueba, reconectá el enlace y verificá que vuelve a bloquearse solo.**
Si el otro queda transmitiendo, hay un problema de costos.

### 11.3 — La medición de STP contra RSTP

La consigna pide los dos protocolos. En producción corre RSTP; el modo clásico se usa
para **medir** la diferencia, que es lo que se defiende.

**Prueba A — RSTP (802.1w), el estado normal:**

1. En `SW-GUARD` y `SW-CORE-MDF`: `spanning-tree mode rapid-pvst`
2. Confirmá que `Gi0/2` está en `Altn Blk`
3. **Cortá el `D-05`**, anotando la hora y el segundo
4. Anotá cuánto tardó el ping en volver → **esperado 2 a 6 s**
5. Reconectá el `D-05` y anotá cuánto tardó en volver a bloquearse
6. `show spanning-tree vlan 11 detail` → el alternate **no** envía BPDU

**Prueba B — STP (802.1D), el modo clásico:**

1. En los mismos dos equipos: `spanning-tree mode pvst`
2. **Cronometrá la estabilización inicial**: esta vez la red tarda, y ese número
   también sirve para la tabla
3. Repetí los puntos 3 a 5 de la prueba A → **esperado 30 a 50 s**
4. `show spanning-tree vlan 11 detail` → el alternate **sí** sigue enviando BPDU
5. Volvé a `spanning-tree mode rapid-pvst` en los dos equipos

**La tabla que hay que entregar, con los números medidos:**

| Medición | RSTP (802.1w) | STP (802.1D) | Diferencia |
|---|---|---|---|
| Convergencia al cortar `D-05` | ____ s | ____ s | ____ s |
| Bloqueo al reconectar `D-05` | ____ s | ____ s | ____ s |
| Estabilización al cambiar de modo | ____ s | ____ s | ____ s |
| Paquetes perdidos en el corte | ____ | ____ | ____ |
| El alternate envía BPDU | no | sí | — |

La diferencia de 30 s contra 3 s **se ve, no se explica**: dejá la terminal con el ping
corriendo durante el corte, y el hueco en el log se ve solo.

---

## Paso 12 — Guardar y documentar (15 min)

1. **File → Save As** → `PapelMisionero_AE2.pkt`.
2. Creá una carpeta `capturas/` y nombrá cada captura con el paso del tutorial. Tomá por
   lo menos 8: los 6 comandos del paso 10, la tabla de tiempos del 11.3, y el corte de
   enlace del 11.2.
3. Como anexos al informe: la hoja de etiquetas impresa, la tabla de puertos
   (`06_TABLA_PUERTOS_AE2.pdf`), el diagrama (`12_DIAGRAMA_TOPOLOGIA_AE2.png`) y esta
   tabla de tiempos.
4. **Verificá que la planilla de materiales de AE1 tenga el delta del ducto D-09**
   (fiber +179 m, ducto Ø32 +165 m, +2 SFP+), que está en `11_DELTA_SGTE_D09.md`.

### Control final, antes de entregar

| # | Prueba | Esperado |
|---|---|---|
| 1 | `show cdp neighbors` en el core | 16 vecinos (12 uplinks + router + 3 servidores) |
| 2 | `show ip interface brief` en el core | **sólo** `Vlan99 10.10.99.2` |
| 3 | `show ip interface brief` en el router | `Gi0/0` unassigned + 7 subinterfaz `up/up` |
| 4 | `show interfaces trunk` en el core `Gi0/2` | las 7 VLANs |
| 5 | `show ip dhcp binding` en el router | una entrada por equipo |
| 6 | `show ip dhcp binding` en el core | error: no tiene pools |
| 7 | `show interfaces description \| include PM-` | 135 líneas |
| 8 | `show spanning-tree \| include Altn` | 4 puertos |
| 9 | `show spanning-tree inconsistentports` | sin salida |
| 10 | `show spanning-tree` en el core | `This bridge is the root` |
| 11 | `show spanning-tree mode` en los 11 | `rapid-pvst` |
| 12 | corte de `D-05` y de `D-08` | el ping se recupera en 2 a 6 s |
| 13 | desconectar el `SW-ADM-A` | Administración sigue funcionando |
| 14 | `ping 10.10.10.1` … `10.10.99.1` | los 7 gateways responden |
| 15 | `ping 192.168.101.10` desde una PC | responde |
| 16 | `ssh netadmin@10.10.99.2` | entra al core |

Los 16 tienen que pasar. Si alguno falla, el Apéndice D dice qué mirar.

---

## Apéndice A — Las 159 conexiones, una por una

Lista de trabajo del cableado. `Cobre` significa *Copper Straight-Through* en la paleta.
Orden: red primero (A.1), después equipos finales (A.2).

### A.1 — Red: 24 conexiones

| # | Etiqueta | Desde | Puerto | Hasta | Puerto | Ducto / medio | Grupo |
|---|---|---|---|---|---|---|---|
| 1 | `NF-00` | `SW-ADM-A` | Gi0/1 | `SW-CORE-MDF` | Gi0/1 | in-rack | MDF |
| 2 | `NF-00B1` | `SW-ADM-A` | Gi0/2 | `SW-ADM-B` | Gi0/1 | in-rack | MDF |
| 3 | `NF-00B2` | `SW-PROD-A` | Gi0/2 | `SW-PROD-B` | Gi0/1 | in-rack | MDF |
| 4 | `NF-01` | `SW-CORE-MDF` | Gi0/2 | `R1-INTERVLAN` | Gi0/0 | NF-01 · 1 m | MDF |
| 5 | `NF-01B` | `R1-INTERVLAN` | Gi0/1 | `ASA5505` | Gig0/1 (inside) | NF-01B · 1 m | MDF |
| 6 | `NF-02` | `ASA5505` | Gig0/0 (outside) | `R1-EDGE` | Gi0/0 | NF-02 · 2 m | MDF |
| 7 | `NF-SRV-ARCHIVOS` | `SW-CORE-MDF` | Fa0/10 | `SRV-ARCHIVOS` | Fa0 | NF-SRV-ARCHIVOS · 1 m | MDF |
| 8 | `NF-SRV-CORREO` | `SW-CORE-MDF` | Fa0/11 | `SRV-CORREO` | Fa0 | NF-SRV-CORREO · 1 m | MDF |
| 9 | `NF-CALL-AGENT` | `SW-CORE-MDF` | Fa0/12 | `CALL-AGENT` | Fa0 | NF-CALL-AGENT · 1 m | MDF |
| 10 | `D-01` | `SW-PROD-A` | Gi0/1 | `SW-CORE-MDF` | Fa0/2 | D-01 · 245 m | backbone de campo |
| 11 | `D-02` | `SW-ACPIO` | Gi0/1 | `SW-CORE-MDF` | Fa0/1 | D-02 · 242 m | backbone de campo |
| 12 | `D-03` | `SW-CALID` | Gi0/1 | `SW-CORE-MDF` | Fa0/3 | D-03 · 111 m | backbone de campo |
| 13 | `D-04` | `SW-EMPAQ` | Gi0/1 | `SW-CORE-MDF` | Fa0/4 | D-04 · 117 m | backbone de campo |
| 14 | `D-05` | `SW-GUARD` | Gi0/1 | `SW-CORE-MDF` | Fa0/5 | D-05 · 236 m | backbone de campo |
| 15 | `D-06-R` | `SW-GUARD` | Gi0/2 | `SW-CORE-MDF` | Fa0/6 | D-06 · 80 m | backbone de campo |
| 16 | `D-07` | `SW-RECEP` | Gi0/1 | `SW-CORE-MDF` | Fa0/7 | D-07 · 176 m | backbone de campo |
| 17 | `D-08` | `SW-BASCU` | Gi0/1 | `SW-CORE-MDF` | Fa0/8 | D-08 · 165 m | backbone de campo |
| 18 | `D-09-R` | `SW-BASCU` | Gi0/2 | `SW-CORE-MDF` | Fa0/15 | D-09 · 165 m | backbone de campo |
| 19 | `NF-03` | `SW-ADM-B` | Gi0/2 | `SW-CORE-MDF` | Fa0/13 | in-rack | uplinks de respaldo in-rack |
| 20 | `NF-04` | `SW-PROD-B` | Gi0/2 | `SW-CORE-MDF` | Fa0/14 | in-rack | uplinks de respaldo in-rack |
| 21 | `ISP-1` | `R1-EDGE` | Gi0/1 | `ISP-A` | Fa0/0 | - | carriers |
| 22 | `ISP-2` | `R1-EDGE` | Gi0/2 | `ISP-B` | Fa0/0 | - | carriers |
| 23 | `ISP-1T` | `ISP-A` | Fa0/1 | `PC-ISP-A` | Fa0 | ISP-1T · 1 m | carriers |
| 24 | `ISP-2T` | `ISP-B` | Fa0/1 | `PC-ISP-B` | Fa0 | ISP-2T · 1 m | carriers |

Las 9 primeras son las del MDF, las 9 siguientes el backbone de campo, las 2 que siguen
los uplinks de respaldo que cierran los anillos, y las 4 últimas los carriers. Todas
con cobre directo en Packet Tracer.

### A.2 — Equipos finales: 135 conexiones

Ordená por switch y, dentro del switch, seguí las filas de arriba hacia abajo.

**`SW-ADM-A`** — 24 puertos, patchera `PP-ADM-A`

| Puerto | Etiqueta de la roseta | Patchera | Toma | Equipo | Tipo | VLAN | Patch de red |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | `PM-ADM-A-001-D` | `PP-ADM-A` | 001 | `PC-ADM-01` | PC | 10 | FastEthernet0 |
| `Fa0/2` | `PM-ADM-A-002-D` | `PP-ADM-A` | 002 | `PC-ADM-02` | PC | 10 | FastEthernet0 |
| `Fa0/3` | `PM-ADM-A-003-D` | `PP-ADM-A` | 003 | `PC-ADM-03` | PC | 10 | FastEthernet0 |
| `Fa0/4` | `PM-ADM-A-004-D` | `PP-ADM-A` | 004 | `PC-ADM-04` | PC | 10 | FastEthernet0 |
| `Fa0/5` | `PM-ADM-A-005-D` | `PP-ADM-A` | 005 | `PC-ADM-05` | PC | 10 | FastEthernet0 |
| `Fa0/6` | `PM-ADM-A-006-D` | `PP-ADM-A` | 006 | `PC-ADM-06` | PC | 10 | FastEthernet0 |
| `Fa0/7` | `PM-ADM-A-007-D` | `PP-ADM-A` | 007 | `PC-ADM-07` | PC | 10 | FastEthernet0 |
| `Fa0/8` | `PM-ADM-A-008-D` | `PP-ADM-A` | 008 | `PC-ADM-08` | PC | 10 | FastEthernet0 |
| `Fa0/9` | `PM-ADM-A-009-D` | `PP-ADM-A` | 009 | `PC-ADM-09` | PC | 10 | FastEthernet0 |
| `Fa0/10` | `PM-ADM-A-010-D` | `PP-ADM-A` | 010 | `PC-ADM-10` | PC | 10 | FastEthernet0 |
| `Fa0/11` | `PM-ADM-A-011-D` | `PP-ADM-A` | 011 | `PC-ADM-11` | PC | 10 | FastEthernet0 |
| `Fa0/12` | `PM-ADM-A-012-D` | `PP-ADM-A` | 012 | `PC-ADM-12` | PC | 10 | FastEthernet0 |
| `Fa0/13` | `PM-ADM-A-013-D` | `PP-ADM-A` | 013 | `PC-ADM-13` | PC | 10 | FastEthernet0 |
| `Fa0/14` | `PM-ADM-A-014-D` | `PP-ADM-A` | 014 | `PC-ADM-14` | PC | 10 | FastEthernet0 |
| `Fa0/15` | `PM-ADM-A-015-D` | `PP-ADM-A` | 015 | `PC-ADM-15` | PC | 10 | FastEthernet0 |
| `Fa0/16` | `PM-ADM-A-016-D` | `PP-ADM-A` | 016 | `PC-ADM-16` | PC | 10 | FastEthernet0 |
| `Fa0/17` | `PM-ADM-A-017-D` | `PP-ADM-A` | 017 | `PC-ADM-17` | PC | 10 | FastEthernet0 |
| `Fa0/18` | `PM-ADM-A-018-D` | `PP-ADM-A` | 018 | `PC-ADM-18` | PC | 10 | FastEthernet0 |
| `Fa0/19` | `PM-ADM-A-019-V` | `PP-ADM-A` | 019 | `TEL-ADM-01` | TEL | 40 | FastEthernet0 |
| `Fa0/20` | `PM-ADM-A-020-V` | `PP-ADM-A` | 020 | `TEL-ADM-02` | TEL | 40 | FastEthernet0 |
| `Fa0/21` | `PM-ADM-A-021-V` | `PP-ADM-A` | 021 | `TEL-ADM-03` | TEL | 40 | FastEthernet0 |
| `Fa0/22` | `PM-ADM-A-022-V` | `PP-ADM-A` | 022 | `TEL-ADM-04` | TEL | 40 | FastEthernet0 |
| `Fa0/23` | `PM-ADM-A-023-V` | `PP-ADM-A` | 023 | `TEL-ADM-05` | TEL | 40 | FastEthernet0 |
| `Fa0/24` | `PM-ADM-A-024-V` | `PP-ADM-A` | 024 | `TEL-ADM-06` | TEL | 40 | FastEthernet0 |

**`SW-ADM-B`** — 24 puertos, patchera `PP-ADM-B`

| Puerto | Etiqueta de la roseta | Patchera | Toma | Equipo | Tipo | VLAN | Patch de red |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | `PM-ADM-B-001-V` | `PP-ADM-B` | 001 | `TEL-ADM-07` | TEL | 40 | FastEthernet0 |
| `Fa0/2` | `PM-ADM-B-002-V` | `PP-ADM-B` | 002 | `TEL-ADM-08` | TEL | 40 | FastEthernet0 |
| `Fa0/3` | `PM-ADM-B-003-V` | `PP-ADM-B` | 003 | `TEL-ADM-09` | TEL | 40 | FastEthernet0 |
| `Fa0/4` | `PM-ADM-B-004-V` | `PP-ADM-B` | 004 | `TEL-ADM-10` | TEL | 40 | FastEthernet0 |
| `Fa0/5` | `PM-ADM-B-005-V` | `PP-ADM-B` | 005 | `TEL-ADM-11` | TEL | 40 | FastEthernet0 |
| `Fa0/6` | `PM-ADM-B-006-V` | `PP-ADM-B` | 006 | `TEL-ADM-12` | TEL | 40 | FastEthernet0 |
| `Fa0/7` | `PM-ADM-B-007-V` | `PP-ADM-B` | 007 | `TEL-ADM-13` | TEL | 40 | FastEthernet0 |
| `Fa0/8` | `PM-ADM-B-008-V` | `PP-ADM-B` | 008 | `TEL-ADM-14` | TEL | 40 | FastEthernet0 |
| `Fa0/9` | `PM-ADM-B-009-V` | `PP-ADM-B` | 009 | `TEL-ADM-15` | TEL | 40 | FastEthernet0 |
| `Fa0/10` | `PM-ADM-B-010-V` | `PP-ADM-B` | 010 | `TEL-ADM-16` | TEL | 40 | FastEthernet0 |
| `Fa0/11` | `PM-ADM-B-011-V` | `PP-ADM-B` | 011 | `TEL-ADM-17` | TEL | 40 | FastEthernet0 |
| `Fa0/12` | `PM-ADM-B-012-V` | `PP-ADM-B` | 012 | `TEL-ADM-18` | TEL | 40 | FastEthernet0 |
| `Fa0/13` | `PM-ADM-B-013-V` | `PP-ADM-B` | 013 | `TEL-ADM-19` | TEL | 40 | FastEthernet0 |
| `Fa0/14` | `PM-ADM-B-014-V` | `PP-ADM-B` | 014 | `TEL-ADM-20` | TEL | 40 | FastEthernet0 |
| `Fa0/15` | `PM-ADM-B-015-I` | `PP-ADM-B` | 015 | `IMPR-ADM-01` | IMPR | 10 | FastEthernet0 |
| `Fa0/16` | `PM-ADM-B-016-I` | `PP-ADM-B` | 016 | `IMPR-ADM-02` | IMPR | 10 | FastEthernet0 |
| `Fa0/17` | `PM-ADM-B-017-I` | `PP-ADM-B` | 017 | `IMPR-ADM-03` | IMPR | 10 | FastEthernet0 |
| `Fa0/18` | `PM-ADM-B-018-C` | `PP-ADM-B` | 018 | `CAM-ADM-01` | CAM | 30 | FastEthernet0 |
| `Fa0/19` | `PM-ADM-B-019-C` | `PP-ADM-B` | 019 | `CAM-ADM-02` | CAM | 30 | FastEthernet0 |
| `Fa0/20` | `PM-ADM-B-020-C` | `PP-ADM-B` | 020 | `CAM-ADM-03` | CAM | 30 | FastEthernet0 |
| `Fa0/21` | `PM-ADM-B-021-C` | `PP-ADM-B` | 021 | `CAM-ADM-04` | CAM | 30 | FastEthernet0 |
| `Fa0/22` | `PM-ADM-B-022-W` | `PP-ADM-B` | 022 | `AP-ADM-01` | AP | 50 | Port0 |
| `Fa0/23` | `PM-ADM-B-023-W` | `PP-ADM-B` | 023 | `AP-ADM-02` | AP | 50 | Port0 |
| `Fa0/24` | `PM-ADM-B-024-W` | `PP-ADM-B` | 024 | `AP-ADM-03` | AP | 50 | Port0 |

**`SW-ACPIO`** — 15 puertos, patchera `PP-ACO-1`

| Puerto | Etiqueta de la roseta | Patchera | Toma | Equipo | Tipo | VLAN | Patch de red |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | `PM-ACO-1-001-D` | `PP-ACO-1` | 001 | `PC-ACPIO-01` | PC | 11 | FastEthernet0 |
| `Fa0/2` | `PM-ACO-1-002-D` | `PP-ACO-1` | 002 | `PC-ACPIO-02` | PC | 11 | FastEthernet0 |
| `Fa0/3` | `PM-ACO-1-003-D` | `PP-ACO-1` | 003 | `PC-ACPIO-03` | PC | 11 | FastEthernet0 |
| `Fa0/4` | `PM-ACO-1-004-V` | `PP-ACO-1` | 004 | `TEL-ACPIO-01` | TEL | 40 | FastEthernet0 |
| `Fa0/5` | `PM-ACO-1-005-V` | `PP-ACO-1` | 005 | `TEL-ACPIO-02` | TEL | 40 | FastEthernet0 |
| `Fa0/6` | `PM-ACO-1-006-V` | `PP-ACO-1` | 006 | `TEL-ACPIO-03` | TEL | 40 | FastEthernet0 |
| `Fa0/7` | `PM-ACO-1-007-I` | `PP-ACO-1` | 007 | `IMPR-ACPIO-01` | IMPR | 11 | FastEthernet0 |
| `Fa0/8` | `PM-ACO-1-008-C` | `PP-ACO-1` | 008 | `CAM-ACPIO-01` | CAM | 30 | FastEthernet0 |
| `Fa0/9` | `PM-ACO-1-009-C` | `PP-ACO-1` | 009 | `CAM-ACPIO-02` | CAM | 30 | FastEthernet0 |
| `Fa0/10` | `PM-ACO-1-010-C` | `PP-ACO-1` | 010 | `CAM-ACPIO-03` | CAM | 30 | FastEthernet0 |
| `Fa0/11` | `PM-ACO-1-011-C` | `PP-ACO-1` | 011 | `CAM-ACPIO-04` | CAM | 30 | FastEthernet0 |
| `Fa0/12` | `PM-ACO-1-012-C` | `PP-ACO-1` | 012 | `CAM-ACPIO-05` | CAM | 30 | FastEthernet0 |
| `Fa0/13` | `PM-ACO-1-013-C` | `PP-ACO-1` | 013 | `CAM-ACPIO-06` | CAM | 30 | FastEthernet0 |
| `Fa0/14` | `PM-ACO-1-014-W` | `PP-ACO-1` | 014 | `AP-ACPIO-01` | AP | 50 | Port0 |
| `Fa0/15` | `PM-ACO-1-015-W` | `PP-ACO-1` | 015 | `AP-ACPIO-02` | AP | 50 | Port0 |

**`SW-PROD-A`** — 13 puertos, patchera `PP-PRD-A`

| Puerto | Etiqueta de la roseta | Patchera | Toma | Equipo | Tipo | VLAN | Patch de red |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | `PM-PRD-A-001-D` | `PP-PRD-A` | 001 | `PC-PROD-01` | PC | 20 | FastEthernet0 |
| `Fa0/2` | `PM-PRD-A-002-D` | `PP-PRD-A` | 002 | `PC-PROD-02` | PC | 20 | FastEthernet0 |
| `Fa0/3` | `PM-PRD-A-003-D` | `PP-PRD-A` | 003 | `PC-PROD-03` | PC | 20 | FastEthernet0 |
| `Fa0/4` | `PM-PRD-A-004-D` | `PP-PRD-A` | 004 | `PC-PROD-04` | PC | 20 | FastEthernet0 |
| `Fa0/5` | `PM-PRD-A-005-D` | `PP-PRD-A` | 005 | `PC-PROD-05` | PC | 20 | FastEthernet0 |
| `Fa0/6` | `PM-PRD-A-006-D` | `PP-PRD-A` | 006 | `PC-PROD-06` | PC | 20 | FastEthernet0 |
| `Fa0/7` | `PM-PRD-A-007-V` | `PP-PRD-A` | 007 | `TEL-PROD-01` | TEL | 40 | FastEthernet0 |
| `Fa0/8` | `PM-PRD-A-008-V` | `PP-PRD-A` | 008 | `TEL-PROD-02` | TEL | 40 | FastEthernet0 |
| `Fa0/9` | `PM-PRD-A-009-V` | `PP-PRD-A` | 009 | `TEL-PROD-03` | TEL | 40 | FastEthernet0 |
| `Fa0/10` | `PM-PRD-A-010-V` | `PP-PRD-A` | 010 | `TEL-PROD-04` | TEL | 40 | FastEthernet0 |
| `Fa0/11` | `PM-PRD-A-011-V` | `PP-PRD-A` | 011 | `TEL-PROD-05` | TEL | 40 | FastEthernet0 |
| `Fa0/12` | `PM-PRD-A-012-I` | `PP-PRD-A` | 012 | `IMPR-PROD-01` | IMPR | 20 | FastEthernet0 |
| `Fa0/13` | `PM-PRD-A-013-C` | `PP-PRD-A` | 013 | `CAM-PROD-01` | CAM | 30 | FastEthernet0 |

**`SW-PROD-B`** — 13 puertos, patchera `PP-PRD-B`

| Puerto | Etiqueta de la roseta | Patchera | Toma | Equipo | Tipo | VLAN | Patch de red |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | `PM-PRD-B-001-C` | `PP-PRD-B` | 001 | `CAM-PROD-02` | CAM | 30 | FastEthernet0 |
| `Fa0/2` | `PM-PRD-B-002-C` | `PP-PRD-B` | 002 | `CAM-PROD-03` | CAM | 30 | FastEthernet0 |
| `Fa0/3` | `PM-PRD-B-003-C` | `PP-PRD-B` | 003 | `CAM-PROD-04` | CAM | 30 | FastEthernet0 |
| `Fa0/4` | `PM-PRD-B-004-C` | `PP-PRD-B` | 004 | `CAM-PROD-05` | CAM | 30 | FastEthernet0 |
| `Fa0/5` | `PM-PRD-B-005-C` | `PP-PRD-B` | 005 | `CAM-PROD-06` | CAM | 30 | FastEthernet0 |
| `Fa0/6` | `PM-PRD-B-006-C` | `PP-PRD-B` | 006 | `CAM-PROD-07` | CAM | 30 | FastEthernet0 |
| `Fa0/7` | `PM-PRD-B-007-C` | `PP-PRD-B` | 007 | `CAM-PROD-08` | CAM | 30 | FastEthernet0 |
| `Fa0/8` | `PM-PRD-B-008-C` | `PP-PRD-B` | 008 | `CAM-PROD-09` | CAM | 30 | FastEthernet0 |
| `Fa0/9` | `PM-PRD-B-009-C` | `PP-PRD-B` | 009 | `CAM-PROD-10` | CAM | 30 | FastEthernet0 |
| `Fa0/10` | `PM-PRD-B-010-W` | `PP-PRD-B` | 010 | `AP-PROD-01` | AP | 50 | Port0 |
| `Fa0/11` | `PM-PRD-B-011-W` | `PP-PRD-B` | 011 | `AP-PROD-02` | AP | 50 | Port0 |
| `Fa0/12` | `PM-PRD-B-012-W` | `PP-PRD-B` | 012 | `AP-PROD-03` | AP | 50 | Port0 |
| `Fa0/13` | `PM-PRD-B-013-W` | `PP-PRD-B` | 013 | `AP-PROD-04` | AP | 50 | Port0 |

**`SW-CALID`** — 13 puertos, patchera `PP-CAL-1`

| Puerto | Etiqueta de la roseta | Patchera | Toma | Equipo | Tipo | VLAN | Patch de red |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | `PM-CAL-1-001-D` | `PP-CAL-1` | 001 | `PC-CALID-01` | PC | 11 | FastEthernet0 |
| `Fa0/2` | `PM-CAL-1-002-D` | `PP-CAL-1` | 002 | `PC-CALID-02` | PC | 11 | FastEthernet0 |
| `Fa0/3` | `PM-CAL-1-003-D` | `PP-CAL-1` | 003 | `PC-CALID-03` | PC | 11 | FastEthernet0 |
| `Fa0/4` | `PM-CAL-1-004-D` | `PP-CAL-1` | 004 | `PC-CALID-04` | PC | 11 | FastEthernet0 |
| `Fa0/5` | `PM-CAL-1-005-D` | `PP-CAL-1` | 005 | `PC-CALID-05` | PC | 11 | FastEthernet0 |
| `Fa0/6` | `PM-CAL-1-006-D` | `PP-CAL-1` | 006 | `PC-CALID-06` | PC | 11 | FastEthernet0 |
| `Fa0/7` | `PM-CAL-1-007-V` | `PP-CAL-1` | 007 | `TEL-CALID-01` | TEL | 40 | FastEthernet0 |
| `Fa0/8` | `PM-CAL-1-008-V` | `PP-CAL-1` | 008 | `TEL-CALID-02` | TEL | 40 | FastEthernet0 |
| `Fa0/9` | `PM-CAL-1-009-V` | `PP-CAL-1` | 009 | `TEL-CALID-03` | TEL | 40 | FastEthernet0 |
| `Fa0/10` | `PM-CAL-1-010-I` | `PP-CAL-1` | 010 | `IMPR-CALID-01` | IMPR | 11 | FastEthernet0 |
| `Fa0/11` | `PM-CAL-1-011-C` | `PP-CAL-1` | 011 | `CAM-CALID-01` | CAM | 30 | FastEthernet0 |
| `Fa0/12` | `PM-CAL-1-012-C` | `PP-CAL-1` | 012 | `CAM-CALID-02` | CAM | 30 | FastEthernet0 |
| `Fa0/13` | `PM-CAL-1-013-W` | `PP-CAL-1` | 013 | `AP-CALID-01` | AP | 50 | Port0 |

**`SW-EMPAQ`** — 13 puertos, patchera `PP-EMP-1`

| Puerto | Etiqueta de la roseta | Patchera | Toma | Equipo | Tipo | VLAN | Patch de red |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | `PM-EMP-1-001-D` | `PP-EMP-1` | 001 | `PC-EMPAQ-01` | PC | 11 | FastEthernet0 |
| `Fa0/2` | `PM-EMP-1-002-D` | `PP-EMP-1` | 002 | `PC-EMPAQ-02` | PC | 11 | FastEthernet0 |
| `Fa0/3` | `PM-EMP-1-003-D` | `PP-EMP-1` | 003 | `PC-EMPAQ-03` | PC | 11 | FastEthernet0 |
| `Fa0/4` | `PM-EMP-1-004-V` | `PP-EMP-1` | 004 | `TEL-EMPAQ-01` | TEL | 40 | FastEthernet0 |
| `Fa0/5` | `PM-EMP-1-005-V` | `PP-EMP-1` | 005 | `TEL-EMPAQ-02` | TEL | 40 | FastEthernet0 |
| `Fa0/6` | `PM-EMP-1-006-V` | `PP-EMP-1` | 006 | `TEL-EMPAQ-03` | TEL | 40 | FastEthernet0 |
| `Fa0/7` | `PM-EMP-1-007-I` | `PP-EMP-1` | 007 | `IMPR-EMPAQ-01` | IMPR | 11 | FastEthernet0 |
| `Fa0/8` | `PM-EMP-1-008-C` | `PP-EMP-1` | 008 | `CAM-EMPAQ-01` | CAM | 30 | FastEthernet0 |
| `Fa0/9` | `PM-EMP-1-009-C` | `PP-EMP-1` | 009 | `CAM-EMPAQ-02` | CAM | 30 | FastEthernet0 |
| `Fa0/10` | `PM-EMP-1-010-C` | `PP-EMP-1` | 010 | `CAM-EMPAQ-03` | CAM | 30 | FastEthernet0 |
| `Fa0/11` | `PM-EMP-1-011-C` | `PP-EMP-1` | 011 | `CAM-EMPAQ-04` | CAM | 30 | FastEthernet0 |
| `Fa0/12` | `PM-EMP-1-012-W` | `PP-EMP-1` | 012 | `AP-EMPAQ-01` | AP | 50 | Port0 |
| `Fa0/13` | `PM-EMP-1-013-W` | `PP-EMP-1` | 013 | `AP-EMPAQ-02` | AP | 50 | Port0 |

**`SW-GUARD`** — 7 puertos, patchera `PP-GUA-1`

| Puerto | Etiqueta de la roseta | Patchera | Toma | Equipo | Tipo | VLAN | Patch de red |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | `PM-GUA-1-001-D` | `PP-GUA-1` | 001 | `PC-GUARD-01` | PC | 11 | FastEthernet0 |
| `Fa0/2` | `PM-GUA-1-002-D` | `PP-GUA-1` | 002 | `PC-GUARD-02` | PC | 11 | FastEthernet0 |
| `Fa0/3` | `PM-GUA-1-003-V` | `PP-GUA-1` | 003 | `TEL-GUARD-01` | TEL | 40 | FastEthernet0 |
| `Fa0/4` | `PM-GUA-1-004-V` | `PP-GUA-1` | 004 | `TEL-GUARD-02` | TEL | 40 | FastEthernet0 |
| `Fa0/5` | `PM-GUA-1-005-C` | `PP-GUA-1` | 005 | `CAM-GUARD-01` | CAM | 30 | FastEthernet0 |
| `Fa0/6` | `PM-GUA-1-006-C` | `PP-GUA-1` | 006 | `CAM-GUARD-02` | CAM | 30 | FastEthernet0 |
| `Fa0/7` | `PM-GUA-1-007-W` | `PP-GUA-1` | 007 | `AP-GUARD-01` | AP | 50 | Port0 |

**`SW-RECEP`** — 9 puertos, patchera `PP-REC-1`

| Puerto | Etiqueta de la roseta | Patchera | Toma | Equipo | Tipo | VLAN | Patch de red |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | `PM-REC-1-001-D` | `PP-REC-1` | 001 | `PC-RECEP-01` | PC | 11 | FastEthernet0 |
| `Fa0/2` | `PM-REC-1-002-D` | `PP-REC-1` | 002 | `PC-RECEP-02` | PC | 11 | FastEthernet0 |
| `Fa0/3` | `PM-REC-1-003-V` | `PP-REC-1` | 003 | `TEL-RECEP-01` | TEL | 40 | FastEthernet0 |
| `Fa0/4` | `PM-REC-1-004-V` | `PP-REC-1` | 004 | `TEL-RECEP-02` | TEL | 40 | FastEthernet0 |
| `Fa0/5` | `PM-REC-1-005-I` | `PP-REC-1` | 005 | `IMPR-RECEP-01` | IMPR | 11 | FastEthernet0 |
| `Fa0/6` | `PM-REC-1-006-C` | `PP-REC-1` | 006 | `CAM-RECEP-01` | CAM | 30 | FastEthernet0 |
| `Fa0/7` | `PM-REC-1-007-C` | `PP-REC-1` | 007 | `CAM-RECEP-02` | CAM | 30 | FastEthernet0 |
| `Fa0/8` | `PM-REC-1-008-C` | `PP-REC-1` | 008 | `CAM-RECEP-03` | CAM | 30 | FastEthernet0 |
| `Fa0/9` | `PM-REC-1-009-W` | `PP-REC-1` | 009 | `AP-RECEP-01` | AP | 50 | Port0 |

**`SW-BASCU`** — 4 puertos, patchera `PP-BAS-1`

| Puerto | Etiqueta de la roseta | Patchera | Toma | Equipo | Tipo | VLAN | Patch de red |
|---|---|---|---|---|---|---|---|
| `Fa0/1` | `PM-BAS-1-001-D` | `PP-BAS-1` | 001 | `PC-BASCU-01` | PC | 11 | FastEthernet0 |
| `Fa0/2` | `PM-BAS-1-002-V` | `PP-BAS-1` | 002 | `TEL-BASCU-01` | TEL | 40 | FastEthernet0 |
| `Fa0/3` | `PM-BAS-1-003-C` | `PP-BAS-1` | 003 | `CAM-BASCU-01` | CAM | 30 | FastEthernet0 |
| `Fa0/4` | `PM-BAS-1-004-C` | `PP-BAS-1` | 004 | `CAM-BASCU-02` | CAM | 30 | FastEthernet0 |

---

## Apéndice B — Los 16 archivos de configuración, completos

Todos se pegan **enteros** en la CLI del equipo correspondiente, sin tipear nada antes:
cada archivo empieza con `configure terminal` (o con `enable` + `configure terminal` en el
ASA) y termina con `end`. Después del pegado, escribí
`copy running-config startup-config` y dos veces Enter, salvo en el ASA, donde es
`write memory`.

Si PT se come caracteres al pegar un bloque largo, cortá en las líneas `!` y pegá por
bloques: cada bloque es independiente y no se parte ningún comando.

| Archivo | Equipo | En qué paso se pega |
|---|---|---|
| `configs/R1-INTERVLAN.txt` | `R1-INTERVLAN` | **4** (primero de todos) |
| `configs/SW-CORE-MDF.txt` | `SW-CORE-MDF` | **5** |
| `configs/SW-ADM-A.txt` | `SW-ADM-A` | 6.2 |
| `configs/SW-ADM-B.txt` | `SW-ADM-B` | 6.2 |
| `configs/SW-ACPIO.txt` | `SW-ACPIO` | **6.1** (el piloto) |
| `configs/SW-PROD-A.txt` | `SW-PROD-A` | 6.2 |
| `configs/SW-PROD-B.txt` | `SW-PROD-B` | 6.2 |
| `configs/SW-CALID.txt` | `SW-CALID` | 6.2 |
| `configs/SW-EMPAQ.txt` | `SW-EMPAQ` | 6.2 |
| `configs/SW-RECEP.txt` | `SW-RECEP` | 6.2 |
| `configs/SW-GUARD.txt` | `SW-GUARD` | 6.2 |
| `configs/SW-BASCU.txt` | `SW-BASCU` | 6.2 |
| `configs/ASA5505.txt` | `ASA5505` | 7.1 |
| `configs/R1-EDGE.txt` | `R1-EDGE` | 7.2 |
| `configs/ISP-A.txt` | `ISP-A` | 7.2 |
| `configs/ISP-B.txt` | `ISP-B` | 7.2 |

### `R1-INTERVLAN`

```
  !======================================================================
  !    R1-INTERVLAN - Router de interconexion inter-VLAN (consigna 6)    !
  !   Cisco 2911 · 7 subinterfaz 802.1Q · gateway + DHCP de la planta    !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname R1-INTERVLAN
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    R1-INTERVLAN  -  Router de interconexion inter-VLAN  -  Papel Misionero
    Gateway de las 7 VLANs. Gestion: 10.10.99.1   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo rotula los puertos
  ! 'GigabitEthernet0/0', 'Gig0/0' es lo mismo. Si tenes una subinterfaz
  ! fisica ocupada, ajusta el nombre antes de pegar el archivo.
  !
  ip routing
  !
  ! ---------------------------------------------------------------
  ! Interfaz fisica hacia el core: TRUNK, sin direccion IP
  !
  ! El ruteo entre VLANs se hace con subinterfaz logicas sobre este
  ! mismo cable (router-on-a-stick). La interfaz fisica no lleva IP.
  ! El core Gi0/2 tiene que permitir las 7 VLANs en el trunk.
  ! ---------------------------------------------------------------
  interface Gi0/0
   description NF-01 -> SW-CORE-MDF Gi0/2 - trunk 802.1Q (cobre UTP Cat6A)
   no ip address
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Una subinterfaz por VLAN (dot1Q = numero de VLAN)
  !
  ! El numero de la subinterfaz .XX coincide con el ID de la VLAN, y la
  ! direccion es la que en AE1 tenia la SVI del core: los equipos finales
  ! no cambian de gateway ni de IP en AE2.
  ! ---------------------------------------------------------------
  interface Gi0/0.10
   description VLAN 10 - DATOS/ADMINISTRACION - gateway de la VLAN
   encapsulation dot1Q 10
   ip address 10.10.10.1 255.255.255.0
   no shutdown
  !
  interface Gi0/0.11
   description VLAN 11 - DATOS GENERALES - gateway de la VLAN
   encapsulation dot1Q 11
   ip address 10.10.11.1 255.255.255.0
   no shutdown
  !
  interface Gi0/0.20
   description VLAN 20 - PRODUCCION - gateway de la VLAN
   encapsulation dot1Q 20
   ip address 10.10.20.1 255.255.255.0
   no shutdown
  !
  interface Gi0/0.30
   description VLAN 30 - CCTV - gateway de la VLAN
   encapsulation dot1Q 30
   ip address 10.10.30.1 255.255.255.0
   no shutdown
  !
  interface Gi0/0.40
   description VLAN 40 - VOIP - gateway de la VLAN
   encapsulation dot1Q 40
   ip address 10.10.40.1 255.255.255.0
   no shutdown
  !
  interface Gi0/0.50
   description VLAN 50 - WI-FI - gateway de la VLAN
   encapsulation dot1Q 50
   ip address 10.10.50.1 255.255.255.0
   no shutdown
  !
  interface Gi0/0.99
   description VLAN 99 - GESTION - gateway de la VLAN
   encapsulation dot1Q 99
   ip address 10.10.99.1 255.255.255.0
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Enlace al firewall perimetral (dentro del rack 42U del MDF)
  !
  ! En AE1 el firewall estaba conectado al core; en AE2 cuelga de este
  ! router, que pasa a ser el borde interno de la planta.
  ! Gi0/2 queda libre como reserva de expansion.
  ! ---------------------------------------------------------------
  interface Gi0/1
   description NF-01B -> ASA5505 Gig0/1 (inside) - 172.16.0.0/30
   ip address 172.16.0.1 255.255.255.252
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Tabla de rutas: el default sale por el firewall hacia el borde
  !
  ! Las 7 VLANs son redes directamente conectadas a las subinterfaz, y
  ! el unico destino que falta es Internet. No hace falta ninguna ruta
  ! estatica: esa es la ventaja de mover el gateway aca.
  ! ---------------------------------------------------------------
  ip route 0.0.0.0 0.0.0.0 172.16.1.1
  !
  ! ---------------------------------------------------------------
  ! Servidor DHCP de la planta (en AE1 lo era el core)
  !
  ! El servidor esta en la VLAN 99 y los pedidos llegan por la
  ! subinterfaz Gi0/0.99, que ya esta en esa VLAN: por eso NO hace
  ! falta 'ip helper-address'. Si algun dia el DHCP se moviera a una
  ! sola maquina de la VLAN 99, se agrega en cada subinterfaz:
  !   ip helper-address 10.10.99.13
  !
  ! Las camaras (V30), los AP (V50) y las impresoras llevan IP
  ! estatica: en Packet Tracer no todos los clientes DHCP de camara y
  ! AP son confiables.
  ! ---------------------------------------------------------------
  ip dhcp excluded-address 10.10.10.1 10.10.10.59
  ip dhcp pool V10
   network 10.10.10.0 255.255.255.0
   default-router 10.10.10.1
   dns-server 10.10.99.11 10.10.99.12
   domain-name papelmisionero.local
   range 10.10.10.100 10.10.10.199
   exit
  !
  ip dhcp excluded-address 10.10.11.1 10.10.11.59
  ip dhcp pool V11
   network 10.10.11.0 255.255.255.0
   default-router 10.10.11.1
   dns-server 10.10.99.11 10.10.99.12
   domain-name papelmisionero.local
   range 10.10.11.100 10.10.11.199
   exit
  !
  ip dhcp excluded-address 10.10.20.1 10.10.20.59
  ip dhcp pool V20
   network 10.10.20.0 255.255.255.0
   default-router 10.10.20.1
   dns-server 10.10.99.11 10.10.99.12
   domain-name papelmisionero.local
   range 10.10.20.100 10.10.20.199
   exit
  !
  ip dhcp excluded-address 10.10.40.1 10.10.40.59
  ip dhcp pool V40
   network 10.10.40.0 255.255.255.0
   default-router 10.10.40.1
   dns-server 10.10.99.11 10.10.99.12
   domain-name papelmisionero.local
   range 10.10.40.100 10.10.40.199
   option 129 ip 10.10.99.10
  ! option 129 = auto-registro de los telefonos IP contra el Call
  ! Agent; en el hardware real seria la central UCM6304 (Seccion IV)
   exit
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
   logging synchronous
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

### `SW-CORE-MDF`

```
  !======================================================================
  !       SW-CORE-MDF - Switch Core L2 del MDF (Centro de Computo)       !
  !   24p + uplinks · L2 PURO · raiz RSTP · trunk al router inter-VLAN   !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname SW-CORE-MDF
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    SW-CORE-MDF  -  Centro de Computo Principal  -  Papel Misionero
    Switch Core L2 (AE2). Gestion: 10.10.99.2   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  ! ---------------------------------------------------------------
  ! VLANs (Tabla II del informe AE1, sin cambios)
  ! ---------------------------------------------------------------
  vlan 10
   name DATOS/ADMINISTRACION
  !
  vlan 11
   name DATOS GENERALES
  !
  vlan 20
   name PRODUCCION
  !
  vlan 30
   name CCTV
  !
  vlan 40
   name VOIP
  !
  vlan 50
   name WI-FI
  !
  vlan 99
   name GESTION
  !
  vlan 999
   name SIN-USO (NATIVE DE TRUNK)
  !
  ! ---------------------------------------------------------------
  ! AE2 - EL CORE YA NO RUTEA ENTRE VLANs (consigna 6)
  !
  ! En AE1 el gateway de las 7 VLANs era este switch, con una SVI por
  ! VLAN e 'ip routing'. En AE2 esa funcion pasa al router R1-INTERVLAN,
  ! que entra por Gi0/2 con 7 subinterfaz 802.1Q. Este switch queda como
  ! L2 puro: solo conmutacion, VLANs y Spanning Tree.
  !
  ! La unica IP de capa 3 que queda en el core es la de gestion (VLAN 99),
  ! que ahora es 10.10.99.2 porque el .1 lo quedo el router.
  ! ---------------------------------------------------------------
  no ip routing
  !
  ! ---------------------------------------------------------------
  ! Backbone: uplinks a los IDF y a los bancos del MDF (Tablas I, V y VI)
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo de core no expone 8 puertos
  ! de uplink, renombra en bloque las interfaces Fa0/1 .. Fa0/15 con el
  ! prefijo real que muestre el equipo antes de pegar este archivo.
  ! ---------------------------------------------------------------
  interface Gi0/1
   description UPLINK IN-RACK -> SW-ADM-A (mismo rack 42U del MDF)
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 10,30,40,50,99
   no shutdown
  !
  interface Fa0/13
   description ENLACE IN-RACK -> SW-ADM-B Gi0/2 - RESPALDO del anillo del MDF
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 10,30,40,50,99
   no shutdown
  !
  ! Enlace de respaldo (consigna 2): RSTP lo mantiene en alternate
  ! (bloqueado) y conmuta solo si se corta el principal. El costo
  ! 40000 es mayor que el default de 1 Gb (20000) para que el
  ! alternate se elija siempre, sin depender del desempate.
   spanning-tree cost 40000
  !
  interface Fa0/1
   description BACKBONE D-02 -> SW-ACPIO (242 m) - fibra OS2 12 hilos en ducto HDPE
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  interface Fa0/2
   description BACKBONE D-01 -> SW-PROD (245 m) - fibra OS2 12 hilos en ducto HDPE
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,20,30,40,50,99
   no shutdown
  !
  interface Fa0/14
   description ENLACE IN-RACK -> SW-PROD-B Gi0/2 - RESPALDO del anillo del MDF
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,20,30,40,50,99
   no shutdown
  !
  ! Enlace de respaldo (consigna 2): RSTP lo mantiene en alternate
  ! (bloqueado) y conmuta solo si se corta el principal. El costo
  ! 40000 es mayor que el default de 1 Gb (20000) para que el
  ! alternate se elija siempre, sin depender del desempate.
   spanning-tree cost 40000
  !
  interface Fa0/3
   description BACKBONE D-03 -> SW-CALID (111 m) - fibra OS2 12 hilos en ducto HDPE
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  interface Fa0/4
   description BACKBONE D-04 -> SW-EMPAQ (117 m) - fibra OS2 12 hilos en ducto HDPE
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  interface Fa0/5
   description BACKBONE D-05 -> SW-GUARD (236 m) - fibra OS2 12 hilos en ducto HDPE
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  interface Fa0/6
   description BACKBONE D-06 -> SW-GUARD (80 m) - ENLACE DE RESPALDO
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  ! Enlace de respaldo (consigna 2): RSTP lo mantiene en alternate
  ! (bloqueado) y conmuta solo si se corta el principal. El costo
  ! 40000 es mayor que el default de 1 Gb (20000) para que el
  ! alternate se elija siempre, sin depender del desempate.
   spanning-tree cost 40000
  !
  interface Fa0/7
   description BACKBONE D-07 -> SW-RECEP (176 m) - fibra OS2 12 hilos en ducto HDPE
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  interface Fa0/8
   description BACKBONE D-08 -> SW-BASCU (165 m) - fibra OS2 12 hilos en ducto HDPE
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  interface Fa0/15
   description BACKBONE D-09 -> SW-BASCU (165 m) - ENLACE DE RESPALDO
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  ! Enlace de respaldo (consigna 2): RSTP lo mantiene en alternate
  ! (bloqueado) y conmuta solo si se corta el principal. El costo
  ! 40000 es mayor que el default de 1 Gb (20000) para que el
  ! alternate se elija siempre, sin depender del desempate.
   spanning-tree cost 40000
  !
  ! ---------------------------------------------------------------
  ! Trunk de las 7 VLANs hacia el router de interconexion (consigna 6).
  ! Tiene que ir por Gi0/2, que en AE1 estaba libre.
  !
  ! ADVERTENCIA PACKET TRACER: si tu core no expone Gi0/2, mové el uplink
  ! de SW-ADM-A (Gi0/1 del core) a un Fa0/x libre y poné el router ahi.
  ! ---------------------------------------------------------------
  interface Gi0/2
   description NF-01 -> R1-INTERVLAN Gi0/0 (router-on-a-stick: 7 subinterfaz dot1Q)
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 10,11,20,30,40,50,99
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Servidores y central IP en el rack (VLAN 99)
  !
  ! Fa0/9 queda LIBRE: en AE2 el firewall ya no cuelga del core, lo
  ! atiende R1-INTERVLAN. Se reserva para un eventual segundo trunk al
  ! router o para ampliar el rack.
  ! ---------------------------------------------------------------
  interface Fa0/10
   description Servidor de Archivos (FTP/HTTP) + DNS, IP 10.10.99.11
   switchport mode access
   switchport access vlan 99
   spanning-tree portfast
   spanning-tree bpduguard enable
   no shutdown
  !
  interface Fa0/11
   description Servidor de Correo (SMTP/POP3), IP 10.10.99.12
   switchport mode access
   switchport access vlan 99
   spanning-tree portfast
   spanning-tree bpduguard enable
   no shutdown
  !
  interface Fa0/12
   description Central IP emulada en Packet Tracer (sustituye a la UCM6304), IP 10.10.99.10
   switchport mode access
   switchport access vlan 99
   spanning-tree portfast
   spanning-tree bpduguard enable
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Unica interfaz de capa 3 del core: la de gestion (consigna 3 y 7)
  !
  ! El gateway ya no es el .1: el .1 es la subinterfaz Gi0/0.99 del
  ! router. Por eso el core necesita 'ip default-gateway' para que lo
  ! alcancen por SSH desde la VLAN 99 y para responderle al router.
  ! ---------------------------------------------------------------
  interface Vlan99
   description SVI VLAN 99 - GESTION (unica IP de capa 3 del core)
   ip address 10.10.99.2 255.255.255.0
   no shutdown
  !
  ip default-gateway 10.10.99.1
  !
  ! ---------------------------------------------------------------
  ! Spanning Tree: el core es la raiz de la red (consigna 2)
  !
  ! Con prioridad 4096 en todas las VLANs, los uplinks de los IDF son
  ! root port y los enlaces de respaldo quedan en alternate.
  ! ---------------------------------------------------------------
  spanning-tree mode rapid-pvst
  spanning-tree vlan 10-99 priority 4096
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
   logging synchronous
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

### `SW-ADM-A`

```
  !======================================================================
  !       SW-ADM-A - Administracion (MDF, mismo rack que el Core)        !
  !    24 puertos activos · trunk VLAN 10,30,40,50,99 · banco 1 de 2     !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname SW-ADM-A
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    SW-ADM-A  -  Administracion (MDF, mismo rack que el Core)
    Gestion: 10.10.99.21   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  spanning-tree mode rapid-pvst
  !
  ! ---------------------------------------------------------------
  ! VLANs presentes en este edificio (Tabla II del informe)
  ! ---------------------------------------------------------------
  vlan 10
   name DATOS/ADMINISTRACION
  !
  vlan 30
   name CCTV
  !
  vlan 40
   name VOIP
  !
  vlan 50
   name WI-FI
  !
  vlan 99
   name GESTION
  !
  vlan 999
   name SIN-USO (NATIVE DE TRUNK)
  !
  ! ---------------------------------------------------------------
  ! Uplink(s) de backbone hacia el Core (trunk 802.1Q)
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo no expone Gi0/1 / Gi0/2,
  ! renombra en bloque 'interface GigabitEthernet0/' por el prefijo real
  ! que muestre el equipo (por ejemplo 'interface FastEthernet0/23').
  ! ---------------------------------------------------------------
  interface Gi0/1
   description UPLINK IN-RACK -> SW-CORE-MDF (MDF en el mismo rack)
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 10,30,40,50,99
   no shutdown
  !
  interface Gi0/2
   description TRONCAL INTERNO -> SW-ADM-B Gi0/1
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 10,30,40,50,99
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! SVI de gestion en VLAN 99
  !
  ! En AE1 este switch no necesitaba default-gateway porque el core
  ! ruteaba entre VLANs. En AE2 el gateway es el router, asi que sin
  ! esta linea el switch no responde al ping de control ni acepta SSH.
  ! ---------------------------------------------------------------
  interface Vlan99
   description SVI Gestion - 10.10.99.21
   ip address 10.10.99.21 255.255.255.0
   no shutdown
  !
  ip default-gateway 10.10.99.1
  !
  ! ---------------------------------------------------------------
  ! Puertos de acceso: 24 puertos = 24 equipos
  ! Orden: PCs, telefonos IP, impresoras, camaras IP y AP Wi-Fi.
  ! La description arranca con la etiqueta de la roseta/periscopio
  ! (consigna 3), para que el puerto se identifique mirando la patchera.
  ! ---------------------------------------------------------------
  interface Fa0/1
   description [PM-ADM-A-001-D] Puesto 1 - datos - PC-ADM-01
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/2
   description [PM-ADM-A-002-D] Puesto 2 - datos - PC-ADM-02
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/3
   description [PM-ADM-A-003-D] Puesto 3 - datos - PC-ADM-03
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/4
   description [PM-ADM-A-004-D] Puesto 4 - datos - PC-ADM-04
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/5
   description [PM-ADM-A-005-D] Puesto 5 - datos - PC-ADM-05
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/6
   description [PM-ADM-A-006-D] Puesto 6 - datos - PC-ADM-06
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/7
   description [PM-ADM-A-007-D] Puesto 7 - datos - PC-ADM-07
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/8
   description [PM-ADM-A-008-D] Puesto 8 - datos - PC-ADM-08
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/9
   description [PM-ADM-A-009-D] Puesto 9 - datos - PC-ADM-09
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/10
   description [PM-ADM-A-010-D] Puesto 10 - datos - PC-ADM-10
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/11
   description [PM-ADM-A-011-D] Puesto 11 - datos - PC-ADM-11
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/12
   description [PM-ADM-A-012-D] Puesto 12 - datos - PC-ADM-12
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/13
   description [PM-ADM-A-013-D] Puesto 13 - datos - PC-ADM-13
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/14
   description [PM-ADM-A-014-D] Puesto 14 - datos - PC-ADM-14
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/15
   description [PM-ADM-A-015-D] Puesto 15 - datos - PC-ADM-15
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/16
   description [PM-ADM-A-016-D] Puesto 16 - datos - PC-ADM-16
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/17
   description [PM-ADM-A-017-D] Puesto 17 - datos - PC-ADM-17
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/18
   description [PM-ADM-A-018-D] Puesto 18 - datos - PC-ADM-18
   switchport mode access
   switchport access vlan 10
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/19
   description [PM-ADM-A-019-V] Telefono IP puesto 1 - voz - TEL-ADM-01
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/20
   description [PM-ADM-A-020-V] Telefono IP puesto 2 - voz - TEL-ADM-02
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/21
   description [PM-ADM-A-021-V] Telefono IP puesto 3 - voz - TEL-ADM-03
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/22
   description [PM-ADM-A-022-V] Telefono IP puesto 4 - voz - TEL-ADM-04
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/23
   description [PM-ADM-A-023-V] Telefono IP puesto 5 - voz - TEL-ADM-05
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/24
   description [PM-ADM-A-024-V] Telefono IP puesto 6 - voz - TEL-ADM-06
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

### `SW-ADM-B`

```
  !======================================================================
  !       SW-ADM-B - Administracion (MDF, mismo rack que el Core)        !
  !    24 puertos activos · trunk VLAN 10,30,40,50,99 · banco 2 de 2     !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname SW-ADM-B
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    SW-ADM-B  -  Administracion (MDF, mismo rack que el Core)
    Gestion: 10.10.99.22   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  spanning-tree mode rapid-pvst
  !
  ! ---------------------------------------------------------------
  ! VLANs presentes en este edificio (Tabla II del informe)
  ! ---------------------------------------------------------------
  vlan 10
   name DATOS/ADMINISTRACION
  !
  vlan 30
   name CCTV
  !
  vlan 40
   name VOIP
  !
  vlan 50
   name WI-FI
  !
  vlan 99
   name GESTION
  !
  vlan 999
   name SIN-USO (NATIVE DE TRUNK)
  !
  ! ---------------------------------------------------------------
  ! Uplink(s) de backbone hacia el Core (trunk 802.1Q)
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo no expone Gi0/1 / Gi0/2,
  ! renombra en bloque 'interface GigabitEthernet0/' por el prefijo real
  ! que muestre el equipo (por ejemplo 'interface FastEthernet0/23').
  ! ---------------------------------------------------------------
  interface Gi0/2
   description UPLINK IN-RACK -> SW-CORE-MDF Fa0/13 - ENLACE DE RESPALDO del anillo
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 10,30,40,50,99
   no shutdown
  !
  ! Enlace de respaldo del par (consigna 2): RSTP lo mantiene
  ! bloqueado en alternate y conmuta solo si se corta el principal.
  ! El costo 40000 supera el default de 1 Gb (20000) para que la
  ! eleccion del alternate sea siempre la misma.
   spanning-tree cost 40000
  !
  interface Gi0/1
   description TRONCAL INTERNO -> SW-ADM-A Gi0/2
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 10,30,40,50,99
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! SVI de gestion en VLAN 99
  !
  ! En AE1 este switch no necesitaba default-gateway porque el core
  ! ruteaba entre VLANs. En AE2 el gateway es el router, asi que sin
  ! esta linea el switch no responde al ping de control ni acepta SSH.
  ! ---------------------------------------------------------------
  interface Vlan99
   description SVI Gestion - 10.10.99.22
   ip address 10.10.99.22 255.255.255.0
   no shutdown
  !
  ip default-gateway 10.10.99.1
  !
  ! ---------------------------------------------------------------
  ! Puertos de acceso: 24 puertos = 24 equipos
  ! Orden: PCs, telefonos IP, impresoras, camaras IP y AP Wi-Fi.
  ! La description arranca con la etiqueta de la roseta/periscopio
  ! (consigna 3), para que el puerto se identifique mirando la patchera.
  ! ---------------------------------------------------------------
  interface Fa0/1
   description [PM-ADM-B-001-V] Telefono IP puesto 7 - voz - TEL-ADM-07
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/2
   description [PM-ADM-B-002-V] Telefono IP puesto 8 - voz - TEL-ADM-08
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/3
   description [PM-ADM-B-003-V] Telefono IP puesto 9 - voz - TEL-ADM-09
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/4
   description [PM-ADM-B-004-V] Telefono IP puesto 10 - voz - TEL-ADM-10
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/5
   description [PM-ADM-B-005-V] Telefono IP puesto 11 - voz - TEL-ADM-11
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/6
   description [PM-ADM-B-006-V] Telefono IP puesto 12 - voz - TEL-ADM-12
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/7
   description [PM-ADM-B-007-V] Telefono IP puesto 13 - voz - TEL-ADM-13
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/8
   description [PM-ADM-B-008-V] Telefono IP puesto 14 - voz - TEL-ADM-14
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/9
   description [PM-ADM-B-009-V] Telefono IP puesto 15 - voz - TEL-ADM-15
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/10
   description [PM-ADM-B-010-V] Telefono IP puesto 16 - voz - TEL-ADM-16
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/11
   description [PM-ADM-B-011-V] Telefono IP puesto 17 - voz - TEL-ADM-17
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/12
   description [PM-ADM-B-012-V] Telefono IP puesto 18 - voz - TEL-ADM-18
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/13
   description [PM-ADM-B-013-V] Telefono IP puesto 19 - voz - TEL-ADM-19
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/14
   description [PM-ADM-B-014-V] Telefono IP puesto 20 - voz - TEL-ADM-20
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/15
   description [PM-ADM-B-015-I] Impresora / fotocopiadora 1 - IMPR-ADM-01
   switchport mode access
   switchport access vlan 10
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/16
   description [PM-ADM-B-016-I] Impresora / fotocopiadora 2 - IMPR-ADM-02
   switchport mode access
   switchport access vlan 10
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/17
   description [PM-ADM-B-017-I] Impresora / fotocopiadora 3 - IMPR-ADM-03
   switchport mode access
   switchport access vlan 10
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/18
   description [PM-ADM-B-018-C] Camara IP 1 - CCTV - CAM-ADM-01
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/19
   description [PM-ADM-B-019-C] Camara IP 2 - CCTV - CAM-ADM-02
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/20
   description [PM-ADM-B-020-C] Camara IP 3 - CCTV - CAM-ADM-03
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/21
   description [PM-ADM-B-021-C] Camara IP 4 - CCTV - CAM-ADM-04
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/22
   description [PM-ADM-B-022-W] Punto de acceso Wi-Fi 1 - AP-ADM-01
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/23
   description [PM-ADM-B-023-W] Punto de acceso Wi-Fi 2 - AP-ADM-02
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/24
   description [PM-ADM-B-024-W] Punto de acceso Wi-Fi 3 - AP-ADM-03
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

### `SW-ACPIO`

```
  !======================================================================
  !                        SW-ACPIO - IDF Acopio                         !
  !            15 puertos activos · trunk VLAN 11,30,40,50,99            !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname SW-ACPIO
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    SW-ACPIO  -  IDF Acopio
    Gestion: 10.10.99.23   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  spanning-tree mode rapid-pvst
  !
  ! ---------------------------------------------------------------
  ! VLANs presentes en este edificio (Tabla II del informe)
  ! ---------------------------------------------------------------
  vlan 11
   name DATOS GENERALES
  !
  vlan 30
   name CCTV
  !
  vlan 40
   name VOIP
  !
  vlan 50
   name WI-FI
  !
  vlan 99
   name GESTION
  !
  vlan 999
   name SIN-USO (NATIVE DE TRUNK)
  !
  ! ---------------------------------------------------------------
  ! Uplink(s) de backbone hacia el Core (trunk 802.1Q)
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo no expone Gi0/1 / Gi0/2,
  ! renombra en bloque 'interface GigabitEthernet0/' por el prefijo real
  ! que muestre el equipo (por ejemplo 'interface FastEthernet0/23').
  ! ---------------------------------------------------------------
  interface Gi0/1
   description BACKBONE D-02 -> SW-CORE-MDF (242 m) - fibra OS2 12 hilos
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! SVI de gestion en VLAN 99
  !
  ! En AE1 este switch no necesitaba default-gateway porque el core
  ! ruteaba entre VLANs. En AE2 el gateway es el router, asi que sin
  ! esta linea el switch no responde al ping de control ni acepta SSH.
  ! ---------------------------------------------------------------
  interface Vlan99
   description SVI Gestion - 10.10.99.23
   ip address 10.10.99.23 255.255.255.0
   no shutdown
  !
  ip default-gateway 10.10.99.1
  !
  ! ---------------------------------------------------------------
  ! Puertos de acceso: 15 puertos = 15 equipos
  ! Orden: PCs, telefonos IP, impresoras, camaras IP y AP Wi-Fi.
  ! La description arranca con la etiqueta de la roseta/periscopio
  ! (consigna 3), para que el puerto se identifique mirando la patchera.
  ! ---------------------------------------------------------------
  interface Fa0/1
   description [PM-ACO-1-001-D] Puesto 1 - datos - PC-ACPIO-01
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/2
   description [PM-ACO-1-002-D] Puesto 2 - datos - PC-ACPIO-02
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/3
   description [PM-ACO-1-003-D] Puesto 3 - datos - PC-ACPIO-03
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/4
   description [PM-ACO-1-004-V] Telefono IP puesto 1 - voz - TEL-ACPIO-01
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/5
   description [PM-ACO-1-005-V] Telefono IP puesto 2 - voz - TEL-ACPIO-02
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/6
   description [PM-ACO-1-006-V] Telefono IP puesto 3 - voz - TEL-ACPIO-03
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/7
   description [PM-ACO-1-007-I] Impresora / fotocopiadora 1 - IMPR-ACPIO-01
   switchport mode access
   switchport access vlan 11
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/8
   description [PM-ACO-1-008-C] Camara IP 1 - CCTV - CAM-ACPIO-01
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/9
   description [PM-ACO-1-009-C] Camara IP 2 - CCTV - CAM-ACPIO-02
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/10
   description [PM-ACO-1-010-C] Camara IP 3 - CCTV - CAM-ACPIO-03
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/11
   description [PM-ACO-1-011-C] Camara IP 4 - CCTV - CAM-ACPIO-04
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/12
   description [PM-ACO-1-012-C] Camara IP 5 - CCTV - CAM-ACPIO-05
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/13
   description [PM-ACO-1-013-C] Camara IP 6 - CCTV - CAM-ACPIO-06
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/14
   description [PM-ACO-1-014-W] Punto de acceso Wi-Fi 1 - AP-ACPIO-01
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/15
   description [PM-ACO-1-015-W] Punto de acceso Wi-Fi 2 - AP-ACPIO-02
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

### `SW-PROD-A`

```
  !======================================================================
  !                      SW-PROD-A - IDF Produccion                      !
  !   13 puertos activos · trunk VLAN 11,20,30,40,50,99 · banco 1 de 2   !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname SW-PROD-A
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    SW-PROD-A  -  IDF Produccion
    Gestion: 10.10.99.24   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  spanning-tree mode rapid-pvst
  !
  ! ---------------------------------------------------------------
  ! VLANs presentes en este edificio (Tabla II del informe)
  ! ---------------------------------------------------------------
  vlan 11
   name DATOS GENERALES
  !
  vlan 20
   name PRODUCCION
  !
  vlan 30
   name CCTV
  !
  vlan 40
   name VOIP
  !
  vlan 50
   name WI-FI
  !
  vlan 99
   name GESTION
  !
  vlan 999
   name SIN-USO (NATIVE DE TRUNK)
  !
  ! ---------------------------------------------------------------
  ! Uplink(s) de backbone hacia el Core (trunk 802.1Q)
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo no expone Gi0/1 / Gi0/2,
  ! renombra en bloque 'interface GigabitEthernet0/' por el prefijo real
  ! que muestre el equipo (por ejemplo 'interface FastEthernet0/23').
  ! ---------------------------------------------------------------
  interface Gi0/1
   description BACKBONE D-01 -> SW-CORE-MDF (245 m) - fibra OS2 12 hilos
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,20,30,40,50,99
   no shutdown
  !
  interface Gi0/2
   description TRONCAL INTERNO -> SW-PROD-B Gi0/1
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,20,30,40,50,99
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! SVI de gestion en VLAN 99
  !
  ! En AE1 este switch no necesitaba default-gateway porque el core
  ! ruteaba entre VLANs. En AE2 el gateway es el router, asi que sin
  ! esta linea el switch no responde al ping de control ni acepta SSH.
  ! ---------------------------------------------------------------
  interface Vlan99
   description SVI Gestion - 10.10.99.24
   ip address 10.10.99.24 255.255.255.0
   no shutdown
  !
  ip default-gateway 10.10.99.1
  !
  ! ---------------------------------------------------------------
  ! Puertos de acceso: 13 puertos = 13 equipos
  ! Orden: PCs, telefonos IP, impresoras, camaras IP y AP Wi-Fi.
  ! La description arranca con la etiqueta de la roseta/periscopio
  ! (consigna 3), para que el puerto se identifique mirando la patchera.
  ! ---------------------------------------------------------------
  interface Fa0/1
   description [PM-PRD-A-001-D] Puesto 1 - datos - PC-PROD-01
   switchport mode access
   switchport access vlan 20
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/2
   description [PM-PRD-A-002-D] Puesto 2 - datos - PC-PROD-02
   switchport mode access
   switchport access vlan 20
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/3
   description [PM-PRD-A-003-D] Puesto 3 - datos - PC-PROD-03
   switchport mode access
   switchport access vlan 20
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/4
   description [PM-PRD-A-004-D] Puesto 4 - datos - PC-PROD-04
   switchport mode access
   switchport access vlan 20
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/5
   description [PM-PRD-A-005-D] Puesto 5 - datos - PC-PROD-05
   switchport mode access
   switchport access vlan 20
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/6
   description [PM-PRD-A-006-D] Puesto 6 - datos - PC-PROD-06
   switchport mode access
   switchport access vlan 20
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/7
   description [PM-PRD-A-007-V] Telefono IP puesto 1 - voz - TEL-PROD-01
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/8
   description [PM-PRD-A-008-V] Telefono IP puesto 2 - voz - TEL-PROD-02
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/9
   description [PM-PRD-A-009-V] Telefono IP puesto 3 - voz - TEL-PROD-03
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/10
   description [PM-PRD-A-010-V] Telefono IP puesto 4 - voz - TEL-PROD-04
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/11
   description [PM-PRD-A-011-V] Telefono IP puesto 5 - voz - TEL-PROD-05
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/12
   description [PM-PRD-A-012-I] Impresora / fotocopiadora 1 - IMPR-PROD-01
   switchport mode access
   switchport access vlan 20
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/13
   description [PM-PRD-A-013-C] Camara IP 1 - CCTV - CAM-PROD-01
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

### `SW-PROD-B`

```
  !======================================================================
  !                      SW-PROD-B - IDF Produccion                      !
  !   13 puertos activos · trunk VLAN 11,20,30,40,50,99 · banco 2 de 2   !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname SW-PROD-B
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    SW-PROD-B  -  IDF Produccion
    Gestion: 10.10.99.25   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  spanning-tree mode rapid-pvst
  !
  ! ---------------------------------------------------------------
  ! VLANs presentes en este edificio (Tabla II del informe)
  ! ---------------------------------------------------------------
  vlan 11
   name DATOS GENERALES
  !
  vlan 20
   name PRODUCCION
  !
  vlan 30
   name CCTV
  !
  vlan 40
   name VOIP
  !
  vlan 50
   name WI-FI
  !
  vlan 99
   name GESTION
  !
  vlan 999
   name SIN-USO (NATIVE DE TRUNK)
  !
  ! ---------------------------------------------------------------
  ! Uplink(s) de backbone hacia el Core (trunk 802.1Q)
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo no expone Gi0/1 / Gi0/2,
  ! renombra en bloque 'interface GigabitEthernet0/' por el prefijo real
  ! que muestre el equipo (por ejemplo 'interface FastEthernet0/23').
  ! ---------------------------------------------------------------
  interface Gi0/2
   description UPLINK IN-RACK -> SW-CORE-MDF Fa0/14 - ENLACE DE RESPALDO del anillo
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,20,30,40,50,99
   no shutdown
  !
  ! Enlace de respaldo del par (consigna 2): RSTP lo mantiene
  ! bloqueado en alternate y conmuta solo si se corta el principal.
  ! El costo 40000 supera el default de 1 Gb (20000) para que la
  ! eleccion del alternate sea siempre la misma.
   spanning-tree cost 40000
  !
  interface Gi0/1
   description TRONCAL INTERNO -> SW-PROD-A Gi0/2
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,20,30,40,50,99
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! SVI de gestion en VLAN 99
  !
  ! En AE1 este switch no necesitaba default-gateway porque el core
  ! ruteaba entre VLANs. En AE2 el gateway es el router, asi que sin
  ! esta linea el switch no responde al ping de control ni acepta SSH.
  ! ---------------------------------------------------------------
  interface Vlan99
   description SVI Gestion - 10.10.99.25
   ip address 10.10.99.25 255.255.255.0
   no shutdown
  !
  ip default-gateway 10.10.99.1
  !
  ! ---------------------------------------------------------------
  ! Puertos de acceso: 13 puertos = 13 equipos
  ! Orden: PCs, telefonos IP, impresoras, camaras IP y AP Wi-Fi.
  ! La description arranca con la etiqueta de la roseta/periscopio
  ! (consigna 3), para que el puerto se identifique mirando la patchera.
  ! ---------------------------------------------------------------
  interface Fa0/1
   description [PM-PRD-B-001-C] Camara IP 2 - CCTV - CAM-PROD-02
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/2
   description [PM-PRD-B-002-C] Camara IP 3 - CCTV - CAM-PROD-03
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/3
   description [PM-PRD-B-003-C] Camara IP 4 - CCTV - CAM-PROD-04
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/4
   description [PM-PRD-B-004-C] Camara IP 5 - CCTV - CAM-PROD-05
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/5
   description [PM-PRD-B-005-C] Camara IP 6 - CCTV - CAM-PROD-06
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/6
   description [PM-PRD-B-006-C] Camara IP 7 - CCTV - CAM-PROD-07
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/7
   description [PM-PRD-B-007-C] Camara IP 8 - CCTV - CAM-PROD-08
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/8
   description [PM-PRD-B-008-C] Camara IP 9 - CCTV - CAM-PROD-09
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/9
   description [PM-PRD-B-009-C] Camara IP 10 - CCTV - CAM-PROD-10
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/10
   description [PM-PRD-B-010-W] Punto de acceso Wi-Fi 1 - AP-PROD-01
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/11
   description [PM-PRD-B-011-W] Punto de acceso Wi-Fi 2 - AP-PROD-02
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/12
   description [PM-PRD-B-012-W] Punto de acceso Wi-Fi 3 - AP-PROD-03
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/13
   description [PM-PRD-B-013-W] Punto de acceso Wi-Fi 4 - AP-PROD-04
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

### `SW-CALID`

```
  !======================================================================
  !                  SW-CALID - IDF Control de Calidad                   !
  !            13 puertos activos · trunk VLAN 11,30,40,50,99            !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname SW-CALID
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    SW-CALID  -  IDF Control de Calidad
    Gestion: 10.10.99.26   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  spanning-tree mode rapid-pvst
  !
  ! ---------------------------------------------------------------
  ! VLANs presentes en este edificio (Tabla II del informe)
  ! ---------------------------------------------------------------
  vlan 11
   name DATOS GENERALES
  !
  vlan 30
   name CCTV
  !
  vlan 40
   name VOIP
  !
  vlan 50
   name WI-FI
  !
  vlan 99
   name GESTION
  !
  vlan 999
   name SIN-USO (NATIVE DE TRUNK)
  !
  ! ---------------------------------------------------------------
  ! Uplink(s) de backbone hacia el Core (trunk 802.1Q)
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo no expone Gi0/1 / Gi0/2,
  ! renombra en bloque 'interface GigabitEthernet0/' por el prefijo real
  ! que muestre el equipo (por ejemplo 'interface FastEthernet0/23').
  ! ---------------------------------------------------------------
  interface Gi0/1
   description BACKBONE D-03 -> SW-CORE-MDF (111 m) - fibra OS2 12 hilos
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! SVI de gestion en VLAN 99
  !
  ! En AE1 este switch no necesitaba default-gateway porque el core
  ! ruteaba entre VLANs. En AE2 el gateway es el router, asi que sin
  ! esta linea el switch no responde al ping de control ni acepta SSH.
  ! ---------------------------------------------------------------
  interface Vlan99
   description SVI Gestion - 10.10.99.26
   ip address 10.10.99.26 255.255.255.0
   no shutdown
  !
  ip default-gateway 10.10.99.1
  !
  ! ---------------------------------------------------------------
  ! Puertos de acceso: 13 puertos = 13 equipos
  ! Orden: PCs, telefonos IP, impresoras, camaras IP y AP Wi-Fi.
  ! La description arranca con la etiqueta de la roseta/periscopio
  ! (consigna 3), para que el puerto se identifique mirando la patchera.
  ! ---------------------------------------------------------------
  interface Fa0/1
   description [PM-CAL-1-001-D] Puesto 1 - datos - PC-CALID-01
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/2
   description [PM-CAL-1-002-D] Puesto 2 - datos - PC-CALID-02
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/3
   description [PM-CAL-1-003-D] Puesto 3 - datos - PC-CALID-03
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/4
   description [PM-CAL-1-004-D] Puesto 4 - datos - PC-CALID-04
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/5
   description [PM-CAL-1-005-D] Puesto 5 - datos - PC-CALID-05
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/6
   description [PM-CAL-1-006-D] Puesto 6 - datos - PC-CALID-06
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/7
   description [PM-CAL-1-007-V] Telefono IP puesto 1 - voz - TEL-CALID-01
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/8
   description [PM-CAL-1-008-V] Telefono IP puesto 2 - voz - TEL-CALID-02
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/9
   description [PM-CAL-1-009-V] Telefono IP puesto 3 - voz - TEL-CALID-03
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/10
   description [PM-CAL-1-010-I] Impresora / fotocopiadora 1 - IMPR-CALID-01
   switchport mode access
   switchport access vlan 11
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/11
   description [PM-CAL-1-011-C] Camara IP 1 - CCTV - CAM-CALID-01
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/12
   description [PM-CAL-1-012-C] Camara IP 2 - CCTV - CAM-CALID-02
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/13
   description [PM-CAL-1-013-W] Punto de acceso Wi-Fi 1 - AP-CALID-01
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

### `SW-EMPAQ`

```
  !======================================================================
  !                        SW-EMPAQ - IDF Empaque                        !
  !            13 puertos activos · trunk VLAN 11,30,40,50,99            !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname SW-EMPAQ
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    SW-EMPAQ  -  IDF Empaque
    Gestion: 10.10.99.27   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  spanning-tree mode rapid-pvst
  !
  ! ---------------------------------------------------------------
  ! VLANs presentes en este edificio (Tabla II del informe)
  ! ---------------------------------------------------------------
  vlan 11
   name DATOS GENERALES
  !
  vlan 30
   name CCTV
  !
  vlan 40
   name VOIP
  !
  vlan 50
   name WI-FI
  !
  vlan 99
   name GESTION
  !
  vlan 999
   name SIN-USO (NATIVE DE TRUNK)
  !
  ! ---------------------------------------------------------------
  ! Uplink(s) de backbone hacia el Core (trunk 802.1Q)
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo no expone Gi0/1 / Gi0/2,
  ! renombra en bloque 'interface GigabitEthernet0/' por el prefijo real
  ! que muestre el equipo (por ejemplo 'interface FastEthernet0/23').
  ! ---------------------------------------------------------------
  interface Gi0/1
   description BACKBONE D-04 -> SW-CORE-MDF (117 m) - fibra OS2 12 hilos
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! SVI de gestion en VLAN 99
  !
  ! En AE1 este switch no necesitaba default-gateway porque el core
  ! ruteaba entre VLANs. En AE2 el gateway es el router, asi que sin
  ! esta linea el switch no responde al ping de control ni acepta SSH.
  ! ---------------------------------------------------------------
  interface Vlan99
   description SVI Gestion - 10.10.99.27
   ip address 10.10.99.27 255.255.255.0
   no shutdown
  !
  ip default-gateway 10.10.99.1
  !
  ! ---------------------------------------------------------------
  ! Puertos de acceso: 13 puertos = 13 equipos
  ! Orden: PCs, telefonos IP, impresoras, camaras IP y AP Wi-Fi.
  ! La description arranca con la etiqueta de la roseta/periscopio
  ! (consigna 3), para que el puerto se identifique mirando la patchera.
  ! ---------------------------------------------------------------
  interface Fa0/1
   description [PM-EMP-1-001-D] Puesto 1 - datos - PC-EMPAQ-01
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/2
   description [PM-EMP-1-002-D] Puesto 2 - datos - PC-EMPAQ-02
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/3
   description [PM-EMP-1-003-D] Puesto 3 - datos - PC-EMPAQ-03
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/4
   description [PM-EMP-1-004-V] Telefono IP puesto 1 - voz - TEL-EMPAQ-01
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/5
   description [PM-EMP-1-005-V] Telefono IP puesto 2 - voz - TEL-EMPAQ-02
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/6
   description [PM-EMP-1-006-V] Telefono IP puesto 3 - voz - TEL-EMPAQ-03
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/7
   description [PM-EMP-1-007-I] Impresora / fotocopiadora 1 - IMPR-EMPAQ-01
   switchport mode access
   switchport access vlan 11
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/8
   description [PM-EMP-1-008-C] Camara IP 1 - CCTV - CAM-EMPAQ-01
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/9
   description [PM-EMP-1-009-C] Camara IP 2 - CCTV - CAM-EMPAQ-02
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/10
   description [PM-EMP-1-010-C] Camara IP 3 - CCTV - CAM-EMPAQ-03
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/11
   description [PM-EMP-1-011-C] Camara IP 4 - CCTV - CAM-EMPAQ-04
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/12
   description [PM-EMP-1-012-W] Punto de acceso Wi-Fi 1 - AP-EMPAQ-01
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/13
   description [PM-EMP-1-013-W] Punto de acceso Wi-Fi 2 - AP-EMPAQ-02
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

### `SW-RECEP`

```
  !======================================================================
  !            SW-RECEP - IDF Recepcion y Control de Camiones            !
  !            9 puertos activos · trunk VLAN 11,30,40,50,99             !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname SW-RECEP
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    SW-RECEP  -  IDF Recepcion y Control de Camiones
    Gestion: 10.10.99.29   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  spanning-tree mode rapid-pvst
  !
  ! ---------------------------------------------------------------
  ! VLANs presentes en este edificio (Tabla II del informe)
  ! ---------------------------------------------------------------
  vlan 11
   name DATOS GENERALES
  !
  vlan 30
   name CCTV
  !
  vlan 40
   name VOIP
  !
  vlan 50
   name WI-FI
  !
  vlan 99
   name GESTION
  !
  vlan 999
   name SIN-USO (NATIVE DE TRUNK)
  !
  ! ---------------------------------------------------------------
  ! Uplink(s) de backbone hacia el Core (trunk 802.1Q)
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo no expone Gi0/1 / Gi0/2,
  ! renombra en bloque 'interface GigabitEthernet0/' por el prefijo real
  ! que muestre el equipo (por ejemplo 'interface FastEthernet0/23').
  ! ---------------------------------------------------------------
  interface Gi0/1
   description BACKBONE D-07 -> SW-CORE-MDF (176 m) - fibra OS2 12 hilos
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! SVI de gestion en VLAN 99
  !
  ! En AE1 este switch no necesitaba default-gateway porque el core
  ! ruteaba entre VLANs. En AE2 el gateway es el router, asi que sin
  ! esta linea el switch no responde al ping de control ni acepta SSH.
  ! ---------------------------------------------------------------
  interface Vlan99
   description SVI Gestion - 10.10.99.29
   ip address 10.10.99.29 255.255.255.0
   no shutdown
  !
  ip default-gateway 10.10.99.1
  !
  ! ---------------------------------------------------------------
  ! Puertos de acceso: 9 puertos = 9 equipos
  ! Orden: PCs, telefonos IP, impresoras, camaras IP y AP Wi-Fi.
  ! La description arranca con la etiqueta de la roseta/periscopio
  ! (consigna 3), para que el puerto se identifique mirando la patchera.
  ! ---------------------------------------------------------------
  interface Fa0/1
   description [PM-REC-1-001-D] Puesto 1 - datos - PC-RECEP-01
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/2
   description [PM-REC-1-002-D] Puesto 2 - datos - PC-RECEP-02
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/3
   description [PM-REC-1-003-V] Telefono IP puesto 1 - voz - TEL-RECEP-01
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/4
   description [PM-REC-1-004-V] Telefono IP puesto 2 - voz - TEL-RECEP-02
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/5
   description [PM-REC-1-005-I] Impresora / fotocopiadora 1 - IMPR-RECEP-01
   switchport mode access
   switchport access vlan 11
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/6
   description [PM-REC-1-006-C] Camara IP 1 - CCTV - CAM-RECEP-01
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/7
   description [PM-REC-1-007-C] Camara IP 2 - CCTV - CAM-RECEP-02
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/8
   description [PM-REC-1-008-C] Camara IP 3 - CCTV - CAM-RECEP-03
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/9
   description [PM-REC-1-009-W] Punto de acceso Wi-Fi 1 - AP-RECEP-01
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

### `SW-GUARD`

```
  !======================================================================
  !                 SW-GUARD - IDF Guardias de Seguridad                 !
  !            7 puertos activos · trunk VLAN 11,30,40,50,99             !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname SW-GUARD
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    SW-GUARD  -  IDF Guardias de Seguridad
    Gestion: 10.10.99.28   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  spanning-tree mode rapid-pvst
  !
  ! ---------------------------------------------------------------
  ! VLANs presentes en este edificio (Tabla II del informe)
  ! ---------------------------------------------------------------
  vlan 11
   name DATOS GENERALES
  !
  vlan 30
   name CCTV
  !
  vlan 40
   name VOIP
  !
  vlan 50
   name WI-FI
  !
  vlan 99
   name GESTION
  !
  vlan 999
   name SIN-USO (NATIVE DE TRUNK)
  !
  ! ---------------------------------------------------------------
  ! Uplink(s) de backbone hacia el Core (trunk 802.1Q)
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo no expone Gi0/1 / Gi0/2,
  ! renombra en bloque 'interface GigabitEthernet0/' por el prefijo real
  ! que muestre el equipo (por ejemplo 'interface FastEthernet0/23').
  ! ---------------------------------------------------------------
  interface Gi0/1
   description BACKBONE D-05 -> SW-CORE-MDF (236 m) - fibra OS2 12 hilos
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  interface Gi0/2
   description BACKBONE D-06 -> SW-CORE-MDF (80 m) - ENLACE DE RESPALDO
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  ! Enlace de respaldo del par (consigna 2): RSTP lo mantiene
  ! bloqueado en alternate y conmuta solo si se corta el principal.
  ! El costo 40000 supera el default de 1 Gb (20000) para que la
  ! eleccion del alternate sea siempre la misma.
   spanning-tree cost 40000
  !
  ! ---------------------------------------------------------------
  ! SVI de gestion en VLAN 99
  !
  ! En AE1 este switch no necesitaba default-gateway porque el core
  ! ruteaba entre VLANs. En AE2 el gateway es el router, asi que sin
  ! esta linea el switch no responde al ping de control ni acepta SSH.
  ! ---------------------------------------------------------------
  interface Vlan99
   description SVI Gestion - 10.10.99.28
   ip address 10.10.99.28 255.255.255.0
   no shutdown
  !
  ip default-gateway 10.10.99.1
  !
  ! ---------------------------------------------------------------
  ! Puertos de acceso: 7 puertos = 7 equipos
  ! Orden: PCs, telefonos IP, impresoras, camaras IP y AP Wi-Fi.
  ! La description arranca con la etiqueta de la roseta/periscopio
  ! (consigna 3), para que el puerto se identifique mirando la patchera.
  ! ---------------------------------------------------------------
  interface Fa0/1
   description [PM-GUA-1-001-D] Puesto 1 - datos - PC-GUARD-01
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/2
   description [PM-GUA-1-002-D] Puesto 2 - datos - PC-GUARD-02
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/3
   description [PM-GUA-1-003-V] Telefono IP puesto 1 - voz - TEL-GUARD-01
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/4
   description [PM-GUA-1-004-V] Telefono IP puesto 2 - voz - TEL-GUARD-02
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/5
   description [PM-GUA-1-005-C] Camara IP 1 - CCTV - CAM-GUARD-01
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/6
   description [PM-GUA-1-006-C] Camara IP 2 - CCTV - CAM-GUARD-02
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/7
   description [PM-GUA-1-007-W] Punto de acceso Wi-Fi 1 - AP-GUARD-01
   switchport mode access
   switchport access vlan 50
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

### `SW-BASCU`

```
  !======================================================================
  !                       SW-BASCU - IDF Basculas                        !
  !            4 puertos activos · trunk VLAN 11,30,40,50,99             !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname SW-BASCU
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    SW-BASCU  -  IDF Basculas
    Gestion: 10.10.99.30   Habilitacion: netadmin / PapelMisionero2026
  ^
  !
  spanning-tree mode rapid-pvst
  !
  ! ---------------------------------------------------------------
  ! VLANs presentes en este edificio (Tabla II del informe)
  ! ---------------------------------------------------------------
  vlan 11
   name DATOS GENERALES
  !
  vlan 30
   name CCTV
  !
  vlan 40
   name VOIP
  !
  vlan 50
   name WI-FI
  !
  vlan 99
   name GESTION
  !
  vlan 999
   name SIN-USO (NATIVE DE TRUNK)
  !
  ! ---------------------------------------------------------------
  ! Uplink(s) de backbone hacia el Core (trunk 802.1Q)
  !
  ! ADVERTENCIA PACKET TRACER: si tu modelo no expone Gi0/1 / Gi0/2,
  ! renombra en bloque 'interface GigabitEthernet0/' por el prefijo real
  ! que muestre el equipo (por ejemplo 'interface FastEthernet0/23').
  ! ---------------------------------------------------------------
  interface Gi0/1
   description BACKBONE D-08 -> SW-CORE-MDF (165 m) - fibra OS2 12 hilos
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  interface Gi0/2
   description BACKBONE D-09 -> SW-CORE-MDF (165 m) - ENLACE DE RESPALDO
   switchport mode trunk
   switchport trunk native vlan 999
   switchport trunk allowed vlan 11,30,40,50,99
   no shutdown
  !
  ! Enlace de respaldo del par (consigna 2): RSTP lo mantiene
  ! bloqueado en alternate y conmuta solo si se corta el principal.
  ! El costo 40000 supera el default de 1 Gb (20000) para que la
  ! eleccion del alternate sea siempre la misma.
   spanning-tree cost 40000
  !
  ! ---------------------------------------------------------------
  ! SVI de gestion en VLAN 99
  !
  ! En AE1 este switch no necesitaba default-gateway porque el core
  ! ruteaba entre VLANs. En AE2 el gateway es el router, asi que sin
  ! esta linea el switch no responde al ping de control ni acepta SSH.
  ! ---------------------------------------------------------------
  interface Vlan99
   description SVI Gestion - 10.10.99.30
   ip address 10.10.99.30 255.255.255.0
   no shutdown
  !
  ip default-gateway 10.10.99.1
  !
  ! ---------------------------------------------------------------
  ! Puertos de acceso: 4 puertos = 4 equipos
  ! Orden: PCs, telefonos IP, impresoras, camaras IP y AP Wi-Fi.
  ! La description arranca con la etiqueta de la roseta/periscopio
  ! (consigna 3), para que el puerto se identifique mirando la patchera.
  ! ---------------------------------------------------------------
  interface Fa0/1
   description [PM-BAS-1-001-D] Puesto 1 - datos - PC-BASCU-01
   switchport mode access
   switchport access vlan 11
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline never
   no shutdown
  !
  interface Fa0/2
   description [PM-BAS-1-002-V] Telefono IP puesto 1 - voz - TEL-BASCU-01
   switchport mode access
   switchport access vlan 40
   switchport voice vlan 40
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/3
   description [PM-BAS-1-003-C] Camara IP 1 - CCTV - CAM-BASCU-01
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  interface Fa0/4
   description [PM-BAS-1-004-C] Camara IP 2 - CCTV - CAM-BASCU-02
   switchport mode access
   switchport access vlan 30
   spanning-tree portfast
   spanning-tree bpduguard enable
   power inline auto
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Administracion remota por SSH desde VLAN 99
  ! ---------------------------------------------------------------
  ip ssh version 2
  line con 0
   password PapelMisionero2026
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

### `ASA5505`

```
  !======================================================================
  !         ASA5505 - Firewall perimetral del Centro de Computo          !
  !inside 172.16.0.2/30 · outside 172.16.1.1/30 · NAT + servicios publicados!
  !======================================================================
  enable
  configure terminal

  ! ---------------------------------------------------------------
  ! Administracion del firewall
  ! ---------------------------------------------------------------
  enable password PapelMisionero2026
  passwd PapelMisionero2026
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  hostname ASA-MDF
  no names
  service password-encryption
  name 10.10.0.0 255.255.0.0 RED-INTERNA
  !
  ! ---------------------------------------------------------------
  ! AE2: el inside paso a mirar a R1-INTERVLAN, no al core.
  ! outside y sus NAT quedan igual que en AE1.
  !
  ! Interfaces: outside hacia R1-EDGE, inside hacia R1-INTERVLAN.
  ! Si tu Packet Tracer rotula los puertos como 'Port 1' / 'Port 2',
  ! reemplaza Gig0/0 y Gig0/1 por esos nombres.
  ! ---------------------------------------------------------------
  interface Gig0/0
   nameif outside
   security-level 0
   ip address 172.16.1.1 255.255.255.252
   no shutdown
  exit
  !
  interface Gig0/1
   nameif inside
   security-level 100
   ip address 172.16.0.2 255.255.255.252
   no shutdown
  exit
  !
  interface Management0/0
   management-only
   no shutdown
  exit
  !
  ! ---------------------------------------------------------------
  ! La red interna vive detras de R1-INTERVLAN, que es el que hace
  ! el ruteo entre VLANs (consigna 6). El salto siguiente es .1.
  ! ---------------------------------------------------------------
  route inside 10.10.0.0 255.255.0.0 172.16.0.1
  !
  ! ---------------------------------------------------------------
  ! NAT: salida PAT de toda la red interna hacia el carrier 1
  ! ---------------------------------------------------------------
  access-list NAT-OUT extended permit ip RED-INTERNA any
  nat (inside,outside) source dynamic NAT-OUT interface outside
  !
  ! ---------------------------------------------------------------
  ! Servicio publicado hacia afuera: solo el servidor de archivos
  ! (Tabla X: medio y servicios de la planta)
  ! ---------------------------------------------------------------
  access-list PUB-WEB extended permit tcp any host 10.10.99.11 eq www
  access-list PUB-WEB extended permit tcp any host 10.10.99.11 eq ftp
  static (inside,outside) tcp 10.10.99.11 80 203.0.113.3 80
  static (inside,outside) tcp 10.10.99.11 21 203.0.113.3 21
  !
  ! ---------------------------------------------------------------
  ! Servicio de inspeccion. Packet Tracer corre ASA 8.x; en un
  ! firewall 9.x real esto se reemplaza por un policy-map de inspect.
  ! ---------------------------------------------------------------
  fixup protocol dns maximum 512
  !
  ! ---------------------------------------------------------------
  ! Administracion desde VLAN 99 (inside): solo SSH con clave
  ! ---------------------------------------------------------------
  ssh 10.10.99.0 255.255.255.0 management
  ssh timeout 30
  no http 0.0.0.0 0.0.0.0
  no http enable
  crypto key generate rsa modulus 2048
  logging host inside 10.10.99.11
  !
  write memory
  end
  copy running-config startup-config
```

### `R1-EDGE`

```
  !======================================================================
  !           R1-EDGE - Router de borde del Centro de Computo            !
  !    2911 · 2 acometidas de ISP por rutas separadas · NAT overload     !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname R1-EDGE
  no ip domain-lookup
  username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
  banner motd ^
    R1-EDGE  -  Router de borde  -  Papel Misionero
  ^
  !
  ! ---------------------------------------------------------------
  ! Interfaz hacia el firewall perimetral (dentro del rack del MDF)
  ! ---------------------------------------------------------------
  interface Gi0/0
   description NF-02 -> ASA5505 outside - 172.16.1.0/30
   ip address 172.16.1.2 255.255.255.252
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Acometida ISP 1 (principal) e ISP 2 (respaldo, ruta separada)
  ! ---------------------------------------------------------------
  interface Gi0/1
   description ISP-1 -> Carrier A - 203.0.113.0/29
   ip address 203.0.113.2 255.255.255.248
   no shutdown
  !
  interface Gi0/2
   description ISP-2 -> Carrier B - 198.51.100.0/29
   ip address 198.51.100.2 255.255.255.248
   no shutdown
  !
  ! ---------------------------------------------------------------
  ! Tabla de rutas: la red interna se alcanza por el firewall
  ! ---------------------------------------------------------------
  ip route 10.10.0.0 255.255.0.0 172.16.1.1
  ip route 0.0.0.0 0.0.0.0 203.0.113.1
  ip route 0.0.0.0 0.0.0.0 198.51.100.1 20
  !
  ! ---------------------------------------------------------------
  ! NAT de salida de toda la planta hacia los dos carriers
  ! ---------------------------------------------------------------
  ip nat inside source list RED-LOCAL interface Gi0/1 overload
  ip nat inside source list RED-LOCAL interface Gi0/2 overload
  ip access-list extended RED-LOCAL
   permit ip 10.10.0.0 0.0.255.0 any
   deny   ip any any
  !
  ip ssh version 2
  line con 0
   password PapelMisionero2026
  line vty 0 4
   password PapelMisionero2026
   transport input ssh
   login local
  !
  end
  ! copy running-config startup-config
```

### `ISP-A`

```
  !======================================================================
  !     ISP-A - carrier modelado para poder testear el NAT del borde     !
  !  no pertenece a la red de la planta: representa el servicio externo  !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname ISP-A
  no ip domain-lookup
  ip dhcp pool ISP-A-LAN
   network 192.168.101 255.255.255.0
   default-router 192.168.101.1
   dns-server 8.8.8.8
   exit
  !
  interface Fa0/0
   description WAN -> R1-EDGE (203.0.113.0/29)
   ip address 203.0.113.1 255.255.255.248
   no shutdown
  !
  interface Fa0/1
   description LAN de clientes del carrier
   ip address 192.168.101.1 255.255.255.0
   no shutdown
  !
  ip route 0.0.0.0 0.0.0.0 203.0.113.2
  ip nat inside source list ISP-A-ACL interface Fa0/0 overload
  ip access-list extended ISP-A-ACL
   permit ip 192.168.101 0.0.0.0 any
   deny   ip any any
  !
  line vty 0 4
   password PapelMisionero2026
   login
  !
  end
  ! copy running-config startup-config
```

### `ISP-B`

```
  !======================================================================
  !     ISP-B - carrier modelado para poder testear el NAT del borde     !
  !  no pertenece a la red de la planta: representa el servicio externo  !
  !======================================================================
  ! ---------------------------------------------------------------
  ! Pegar este archivo ENTERO en la CLI, sin tipear nada antes: la
  ! linea siguiente entra en modo configuracion y todo lo de abajo
  ! es valido. El 'end' del final vuelve al modo exec.
  ! ---------------------------------------------------------------
  configure terminal
  !
  enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
  service password-encryption
  hostname ISP-B
  no ip domain-lookup
  ip dhcp pool ISP-B-LAN
   network 192.168.102 255.255.255.0
   default-router 192.168.102.1
   dns-server 8.8.8.8
   exit
  !
  interface Fa0/0
   description WAN -> R1-EDGE (198.51.100.0/29)
   ip address 198.51.100.1 255.255.255.248
   no shutdown
  !
  interface Fa0/1
   description LAN de clientes del carrier
   ip address 192.168.102.1 255.255.255.0
   no shutdown
  !
  ip route 0.0.0.0 0.0.0.0 198.51.100.2
  ip nat inside source list ISP-B-ACL interface Fa0/0 overload
  ip access-list extended ISP-B-ACL
   permit ip 192.168.102 0.0.0.0 any
   deny   ip any any
  !
  line vty 0 4
   password PapelMisionero2026
   login
  !
  end
  ! copy running-config startup-config
```

---

## Apéndice C — Diagnóstico rápido

Buscate la fila por el síntoma, no por la causa.

| Síntoma | Causa | Qué hacer |
|---|---|---|
| Al pegar la config, `Invalid input` en `enable secret` | estás en modo exec | volvé a la CLI y pegá de nuevo: el archivo ya trae `configure terminal` |
| Al pegar, `Invalid input` en `vlan 10` | lo mismo | idem |
| PT se come caracteres del bloque | pegado masivo demasiado rápido | cortá en las líneas `!` y pegá por bloques |
| Las subinterfaz del router quedan `down` | el core no tiene esa VLAN en el trunk `Gi0/2` | `SW-CORE-MDF# show interfaces trunk` |
| El switch tiene la IP `up/up` pero no responde al ping | falta `ip default-gateway 10.10.99.1` | agregarlo (**error nº 1 de AE2**) |
| Dos gateways para la misma VLAN | quedó `ip routing` en el core | `no ip routing` y borrar las SVI de datos |
| Una VLAN anda y otra no, y las dos están en el trunk | falta la subinterfaz en el router | `show running-config \| include Gi0/0.` |
| Dos equipos tienen la misma VLAN configurada mal | puerto en el switch equivocado | `show mac address-table` y comparar con el Anexo A.2 |
| No sale a Internet | el `/30` con el firewall quedó invertido | router `.1` = 172.16.0.1, firewall `.2` = 172.16.0.2 |
| Hay **5** alternate en vez de 4 | un enlace que debía estar activo quedó bloqueado | `show spanning-tree` y revisar los costos 40000 |
| Hay **3** alternate en vez de 4 | falta un uplink de respaldo físico | revisar los cables `NF-03`, `NF-04`, `D-09-R`, `D-06-R` |
| `inconsistentports` devuelve algo | dos switches conectados dos veces, o un cable al switch equivocado | `show cdp neighbors` en los dos extremos |
| Una VLAN anda en un edificio y en otro no | el patch cord está en la toma equivocada | comparar `description` con el Anexo A.2 |
| El teléfono no se registra en la central | falta la `option 129` en el pool de la VLAN 40 | `show running-config \| include option 129` |
| Un puerto de acceso no enciende | falta `no shutdown`, o el equipo no tiene energía (PoE) | `show interfaces status` y `show power inline` |
| Un AP no toma PoE | el puerto está en `power inline never` | debe estar en `auto` |
| El AP no se asocia a ningún cliente | falta el SSID o el canal | *Config → WLAN* en el AP: SSID `PapelMisionero`, canal 1 |
| Una cámara no toma la IP fija | se la configuraste por DHCP | `Desktop → IP Configuration → Static` |
| El ping entre dos VLANs funciona pero entre dos edificios no | falta un trunk con esa VLAN | `show interfaces trunk` en los dos extremos |

---

## Para cerrar

Si llegaste hasta acá y los 16 chequeos del paso 12 dan bien, la topología cumple las
seis consignas. El resumen para la defensa, si te lo piden:

> AE2 reutiliza la topología física y la segmentación de AE1 — 11 switches, 135 puestos,
> 7 VLANs, 8 edificios — y agrega tres cosas. **Primera:** mueve el ruteo entre VLANs desde
> el switch core a un router nuevo, el `R1-INTERVLAN`, que entra al core con un solo
> trunk y crea una subinterfaz 802.1Q por VLAN; el core queda como conmutador de capa 2
> puro y los 135 equipos finales no cambian ni una dirección. **Segunda:** amplía la
> tolerancia a fallos de un enlace de respaldo a cuatro — dos anillos dentro del rack del
> MDF y un segundo ducto de fibra para Básculas por traza separada —, y configura RSTP
> con la raíz en el core y costos 40000 en los enlaces de respaldo, que quedan
> bloqueados y conmutan solos si se corta el principal. **Tercera:** implementa el
> etiquetado con una nomenclatura que repite el mismo código en los tres puntos de cada
> interconexión: la roseta o el periscopio, el puerto de la patchera y la descripción del
> puerto del switch, con un color por VLAN.
