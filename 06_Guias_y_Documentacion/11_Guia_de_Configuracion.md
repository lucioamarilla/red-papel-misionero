# Guía de configuración AE2 — Papel Misionero

**De la topología limpia a la red funcionando, paso a paso.**

| | |
|---|---|
| Topología de partida | 156 dispositivos / 159 cables ya cableados en Packet Tracer, **sin ninguna configuración** (estado de fábrica) |
| Regla de oro | Cada paso = configuración + verificación. **Si la verificación no da exactamente lo esperado, no avances**: el error se hereda y se paga más caro después |
| Credenciales | `enable` = `PapelMisionero2026` · SSH `netadmin` / `N3t4dm1n` |
| Fuentes | bloques de `configs/*.txt` con las correcciones C1–C6 integradas · CSVs del kit · `08_PLAN_PRUEBAS_AE2.md` |
| Al terminar | `copy running-config startup-config` en cada equipo y guardar el `.pkt` |

## Cómo pegar cada bloque

1. Clic derecho en el equipo → **CLI** → Enter hasta ver el prompt.
2. Los bloques empiezan con `configure terminal` y terminan con `end`: **se pegan
   enteros, sin tipear nada antes**.
3. Después pegá a mano `copy running-config startup-config` (2 × Enter).
4. Si PT se come caracteres en un bloque largo: **no sigas** — recargá el equipo y
   pegá en trozos cortos cortando en una línea `!` (donde PT no parte comandos).

## Correcciones integradas al kit (C1–C6)

El kit `configs/*.txt` tiene 6 bugs reales, detectados en el build previo. Esta guía
ya los trae corregidos y **cada corrección está marcada en el bloque con `! [Cn]`**:

| # | Qué corregía | Dónde se nota |
|---|---|---|
| C1 | Faltaban las marcas `ip nat inside/outside` (sin ellas el NAT no traduce) | `R1-EDGE`, `ISP-A`, `ISP-B` |
| C2 | Default-route de `R1-INTERVLAN` apuntaba a `172.16.1.1` (no conectado al router) → `172.16.0.2` | `R1-INTERVLAN` |
| C3 | `network 192.168.10x` shorthand y wildcard `0.0.0.0` rotos en ACL | `ISP-A`, `ISP-B` |
| C4 | Wildcard `0.0.255.0` no matcheaba la red 10.10.0.0/16 | `R1-EDGE` |
| C5 | Ningún equipo tenía claves RSA → el SSH de la prueba 10 no habría funcionado | los 16 equipos |
| C6 | Publicación `203.0.113.3 → 10.10.99.11:80/21` estaba en el firewall, que no tiene el /29 → va a `R1-EDGE` | `R1-EDGE` |

> **Nota sobre el firewall:** el equipo `ASA5505` de este workspace es un **2811**
> (Packet Tracer no permite crear ASA por la vía MCP). `configs/ASA5505.txt` es CLI
> de ASA y un 2811 la rechaza: el Paso 5 usa la traducción a IOS equivalente.

## Orden y por qué

| Paso | Equipo | Por qué acá |
|---|---|---|
| 1 | `R1-INTERVLAN` | sin él ninguna VLAN tiene gateway ni DHCP: nada se puede probar |
| 2 | `SW-CORE-MDF` | carga los trunks; recién ahí las subinterfaz del router suben |
| 3 | `SW-ACPIO` (piloto) | si el piloto tiene un error, no se propaga a los otros 9 |
| 4 | los otros 9 switches | de mayor a menor puerto |
| 5 | firewall (2811) | habilita la salida hacia el borde |
| 6 | `R1-EDGE` + carriers | NAT y rutas de Internet |
| 7 | servidores + hosts ISP (GUI) | los servicios de la VLAN 99 |
| 8 | los 135 equipos finales (GUI) | DHCP y estáticas, cuando ya hay pools |
| 9 | pruebas de las 6 consignas | la evidencia final |

---

## Paso 0 — Preparación (5 min)

1. **Guardá el archivo ahora:** `File → Save As` → `PapelMisionero_AE2.pkt`.
   Volvé a guardar tras cada paso grande. (MCP no puede guardar: si PT se cae sin
   archivo, se pierde todo.)
2. *Help → About*: versión `9.0.0`.
3. *Options → Preferences* → deseleccioná *Show Network Device Labels* y *End Device
   Labels*: con 156 equipos las etiquetas por defecto tapan los puertos.
4. Estado esperado de la red **antes** de empezar: ninguna VLAN creada, ninguna IP,
   ninguna subinterfaz, `show cdp neighbors` vacío de utilidad. Si algo tiene
   configuración, quedó de una sesión anterior: reseteá ese equipo.

---

## Paso 1 — `R1-INTERVLAN` (consigna 6)

**Qué hace:** 7 subinterfaz 802.1Q = gateway de las 7 VLANs, 4 pools DHCP con
`option 129` para los teléfonos, y una sola ruta por defecto hacia el firewall.
Este equipo es la consigna 6.

**Configuración a aplicar:**

```text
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
! [C2] next-hop corregido: el kit apuntaba a 172.16.1.1 (fuera del enlace
!      conectado a este router); el salto correcto es el inside del firewall
ip route 0.0.0.0 0.0.0.0 172.16.0.2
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
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
crypto key generate rsa modulus 1024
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

**Verificación:**

| # | Comando | Esperado |
|---|---|---|
| 1 | `show ip interface brief` | `Gi0/0` en **`unassigned`** up/up (la física no lleva IP) y las 7 subinterfaz `Gi0/0.10` … `Gi0/0.99` con `10.10.x.1` up/up |
| 2 | `show ip route` | 9 rutas `C` (7 VLANs + 2 `/30`) y **un solo** `S*` `0.0.0.0/0 → 172.16.0.2` (marcado `[C2]`). **Si hay ruta estática hacia una VLAN: error** |
| 3 | `ping 10.10.10.1` … `ping 10.10.99.1` (los 7 gateways) | los 7 responden; si alguno da `down`, es normal al principio: el trunk del core aún no está cargado — anotalo y revisalo tras el Paso 2 |

**No avances** si `Gi0/0` tiene dirección, si `show ip route` muestra más de una
ruta por defecto o alguna ruta estática a `10.10.x.0`, o si al terminar el Paso 2
algún gateway sigue sin responder.

---

## Paso 2 — `SW-CORE-MDF` (L2 puro)

**Qué hace:** las 8 VLANs (7 + 999 native), todos los trunks del backbone con
allowed/nativo correctos, costos 40000 en los 4 enlaces de respaldo, RSTP raíz
(priority 4096), y la **única** IP de capa 3 del core (SVI 99 = `10.10.99.2`).

**Configuración a aplicar:**

```text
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
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
crypto key generate rsa modulus 1024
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

**Verificación:**

| # | Comando | Esperado |
|---|---|---|
| 1 | `show ip interface brief` | **una sola línea de IP**: `Vlan99 10.10.99.2 up up`. Si aparece otra SVI, quedó config de AE1 |
| 2 | `show interfaces trunk` | `Gi0/2` con allowed `10,11,20,30,40,50,99` — **el único trunk de la red con las 7 VLANs** |
| 3 | `show spanning-tree vlan 10 \| include This bridge` | `This bridge is the root` |
| 4 | `show cdp neighbors` | 16 vecinos: 12 uplinks de switch + `R1-INTERVLAN` + 3 servidores (`SW-GUARD` y `SW-BASCU` aparecen **dos veces**) |
| 5 | `ping 10.10.99.1` | responde (falta el `ip default-gateway 10.10.99.1` si no) |
| 6 | volvé al `R1-INTERVLAN` y repetí los 7 `ping 10.10.x.1` | ahora los 7 responden up/up |

**No avances** si el core tiene más de una IP, si `Gi0/2` no muestra las 7 VLANs,
o si `show cdp neighbors` no da 16 vecinos (revisá los cables `D-01…D-09-R`).

---

## Paso 3 — `SW-ACPIO` (switch piloto)

Se configura **uno solo primero y se verifica en detalle**: si el piloto está mal,
nueve configuraciones quedan con el mismo error.

**Configuración a aplicar:**

```text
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
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
crypto key generate rsa modulus 1024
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

**Verificación del piloto (las 5 tienen que dar bien):**

| Comando | Esperado |
|---|---|
| `show vlan brief` | VLANs `11, 30, 40, 50, 99, 999` — **ni la 10 ni la 20** |
| `show interfaces trunk` | un solo trunk, `Gi0/1`, con `11,30,40,50,99` y **sin 999** en allowed |
| `show interfaces description \| include PM-` | 15 líneas, arrancando con `[PM-ACO-1-001-D]` |
| `ping 10.10.99.1` | responde (default-gateway OK) |
| `ping 10.10.11.1` | responde (subinterfaz VLAN 11 viva) |

**No avances** si falta cualquiera de las 5. Corregí el piloto antes de tocar los
otros 9.

---

## Paso 4 — Los otros 9 switches

Mismo procedimiento que el piloto, del edificio con más puertos al que menos: CLI →
pegar el bloque entero → la tabla de verificación de ese switch. La única verificación
compartida es la de los 4 alternates, al final del paso.

Los cuatro con doble uplink (respaldo) son `SW-ADM-B`, `SW-PROD-B`, `SW-GUARD` y
`SW-BASCU`: después de pegarlos comprobá que su `Gi0/2` tiene
`spanning-tree cost 40000` (`show running-config interface Gi0/2 | include cost`) —
ese costo es lo que hace determinista el bloqueo del respaldo (consigna 2).

---

### SW-ADM-A — 24 puertos de acceso

**Qué hace:** VLANs del edificio, trunks de uplink, SVI de gestión `10.10.99.21`,
puertos de acceso con la etiqueta `PM-…` en la descripción, y
`ip default-gateway 10.10.99.1` (sin esa línea el switch no responde al ping
de control: es el error más frecuente de AE2).

**Configuración a aplicar** (clic derecho → CLI → pegar entero):

```text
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
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
crypto key generate rsa modulus 1024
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

**Verificación (obligatoria):**

| Comando | Esperado |
|---|---|
| `show vlan brief` | VLANs `10, 30, 40, 50, 99` — **ni una VLAN fuera de esa lista** |
| `show interfaces trunk` | un trunk en el uplink con `10, 30, 40, 50, 99` y native 999 sin aparecer en allowed |
| `show interfaces description \| include PM-` | `24` líneas, cada una empezando con `[PM-` |
| `ping 10.10.99.1` | responde (el default-gateway está bien) |
| `ping 10.10.10.1` | responde (la subinterfaz del router en esa VLAN está viva) |
| `show cdp neighbors` | `SW-CORE-MDF` (+ el switch par, si tiene doble uplink: `Gi0/1 (core) y Gi0/2 (SW-ADM-B)`) |

**No avances** si `ping 10.10.99.1` falla (falta `ip default-gateway`), si el
trunk no muestra la lista completa de VLANs, o si `show interfaces description`
no devuelve `24` líneas.


---

### SW-ADM-B — 24 puertos de acceso

**Qué hace:** VLANs del edificio, trunks de uplink, SVI de gestión `10.10.99.22`,
puertos de acceso con la etiqueta `PM-…` en la descripción, y
`ip default-gateway 10.10.99.1` (sin esa línea el switch no responde al ping
de control: es el error más frecuente de AE2).

**Configuración a aplicar** (clic derecho → CLI → pegar entero):

```text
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
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
crypto key generate rsa modulus 1024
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

**Verificación (obligatoria):**

| Comando | Esperado |
|---|---|
| `show vlan brief` | VLANs `10, 30, 40, 50, 99` — **ni una VLAN fuera de esa lista** |
| `show interfaces trunk` | un trunk en el uplink con `10, 30, 40, 50, 99` y native 999 sin aparecer en allowed |
| `show interfaces description \| include PM-` | `24` líneas, cada una empezando con `[PM-` |
| `ping 10.10.99.1` | responde (el default-gateway está bien) |
| `ping 10.10.10.1` | responde (la subinterfaz del router en esa VLAN está viva) |
| `show cdp neighbors` | `SW-CORE-MDF` (+ el switch par, si tiene doble uplink: `Gi0/1 (SW-ADM-A) y Gi0/2 (core, respaldo)`) |

**No avances** si `ping 10.10.99.1` falla (falta `ip default-gateway`), si el
trunk no muestra la lista completa de VLANs, o si `show interfaces description`
no devuelve `24` líneas.


---

### SW-PROD-A — 13 puertos de acceso

**Qué hace:** VLANs del edificio, trunks de uplink, SVI de gestión `10.10.99.24`,
puertos de acceso con la etiqueta `PM-…` en la descripción, y
`ip default-gateway 10.10.99.1` (sin esa línea el switch no responde al ping
de control: es el error más frecuente de AE2).

**Configuración a aplicar** (clic derecho → CLI → pegar entero):

```text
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
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
crypto key generate rsa modulus 1024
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

**Verificación (obligatoria):**

| Comando | Esperado |
|---|---|
| `show vlan brief` | VLANs `11, 20, 30, 40, 50, 99` — **ni una VLAN fuera de esa lista** |
| `show interfaces trunk` | un trunk en el uplink con `11, 20, 30, 40, 50, 99` y native 999 sin aparecer en allowed |
| `show interfaces description \| include PM-` | `13` líneas, cada una empezando con `[PM-` |
| `ping 10.10.99.1` | responde (el default-gateway está bien) |
| `ping 10.10.20.1` | responde (la subinterfaz del router en esa VLAN está viva) |
| `show cdp neighbors` | `SW-CORE-MDF` (+ el switch par, si tiene doble uplink: `Gi0/1 (core) y Gi0/2 (SW-PROD-B)`) |

**No avances** si `ping 10.10.99.1` falla (falta `ip default-gateway`), si el
trunk no muestra la lista completa de VLANs, o si `show interfaces description`
no devuelve `13` líneas.


---

### SW-PROD-B — 13 puertos de acceso

**Qué hace:** VLANs del edificio, trunks de uplink, SVI de gestión `10.10.99.25`,
puertos de acceso con la etiqueta `PM-…` en la descripción, y
`ip default-gateway 10.10.99.1` (sin esa línea el switch no responde al ping
de control: es el error más frecuente de AE2).

**Configuración a aplicar** (clic derecho → CLI → pegar entero):

```text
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
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
crypto key generate rsa modulus 1024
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

**Verificación (obligatoria):**

| Comando | Esperado |
|---|---|
| `show vlan brief` | VLANs `11, 20, 30, 40, 50, 99` — **ni una VLAN fuera de esa lista** |
| `show interfaces trunk` | un trunk en el uplink con `11, 20, 30, 40, 50, 99` y native 999 sin aparecer en allowed |
| `show interfaces description \| include PM-` | `13` líneas, cada una empezando con `[PM-` |
| `ping 10.10.99.1` | responde (el default-gateway está bien) |
| `ping 10.10.20.1` | responde (la subinterfaz del router en esa VLAN está viva) |
| `show cdp neighbors` | `SW-CORE-MDF` (+ el switch par, si tiene doble uplink: `Gi0/1 (SW-PROD-A) y Gi0/2 (core, respaldo)`) |

**No avances** si `ping 10.10.99.1` falla (falta `ip default-gateway`), si el
trunk no muestra la lista completa de VLANs, o si `show interfaces description`
no devuelve `13` líneas.


---

### SW-CALID — 13 puertos de acceso

**Qué hace:** VLANs del edificio, trunks de uplink, SVI de gestión `10.10.99.26`,
puertos de acceso con la etiqueta `PM-…` en la descripción, y
`ip default-gateway 10.10.99.1` (sin esa línea el switch no responde al ping
de control: es el error más frecuente de AE2).

**Configuración a aplicar** (clic derecho → CLI → pegar entero):

```text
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
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
crypto key generate rsa modulus 1024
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

**Verificación (obligatoria):**

| Comando | Esperado |
|---|---|
| `show vlan brief` | VLANs `11, 30, 40, 50, 99` — **ni una VLAN fuera de esa lista** |
| `show interfaces trunk` | un trunk en el uplink con `11, 30, 40, 50, 99` y native 999 sin aparecer en allowed |
| `show interfaces description \| include PM-` | `13` líneas, cada una empezando con `[PM-` |
| `ping 10.10.99.1` | responde (el default-gateway está bien) |
| `ping 10.10.11.1` | responde (la subinterfaz del router en esa VLAN está viva) |
| `show cdp neighbors` | `SW-CORE-MDF` (+ el switch par, si tiene doble uplink: `Gi0/1 (core)`) |

**No avances** si `ping 10.10.99.1` falla (falta `ip default-gateway`), si el
trunk no muestra la lista completa de VLANs, o si `show interfaces description`
no devuelve `13` líneas.


---

### SW-EMPAQ — 13 puertos de acceso

**Qué hace:** VLANs del edificio, trunks de uplink, SVI de gestión `10.10.99.27`,
puertos de acceso con la etiqueta `PM-…` en la descripción, y
`ip default-gateway 10.10.99.1` (sin esa línea el switch no responde al ping
de control: es el error más frecuente de AE2).

**Configuración a aplicar** (clic derecho → CLI → pegar entero):

```text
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
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
crypto key generate rsa modulus 1024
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

**Verificación (obligatoria):**

| Comando | Esperado |
|---|---|
| `show vlan brief` | VLANs `11, 30, 40, 50, 99` — **ni una VLAN fuera de esa lista** |
| `show interfaces trunk` | un trunk en el uplink con `11, 30, 40, 50, 99` y native 999 sin aparecer en allowed |
| `show interfaces description \| include PM-` | `13` líneas, cada una empezando con `[PM-` |
| `ping 10.10.99.1` | responde (el default-gateway está bien) |
| `ping 10.10.11.1` | responde (la subinterfaz del router en esa VLAN está viva) |
| `show cdp neighbors` | `SW-CORE-MDF` (+ el switch par, si tiene doble uplink: `Gi0/1 (core)`) |

**No avances** si `ping 10.10.99.1` falla (falta `ip default-gateway`), si el
trunk no muestra la lista completa de VLANs, o si `show interfaces description`
no devuelve `13` líneas.


---

### SW-RECEP — 9 puertos de acceso

**Qué hace:** VLANs del edificio, trunks de uplink, SVI de gestión `10.10.99.29`,
puertos de acceso con la etiqueta `PM-…` en la descripción, y
`ip default-gateway 10.10.99.1` (sin esa línea el switch no responde al ping
de control: es el error más frecuente de AE2).

**Configuración a aplicar** (clic derecho → CLI → pegar entero):

```text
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
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
crypto key generate rsa modulus 1024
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

**Verificación (obligatoria):**

| Comando | Esperado |
|---|---|
| `show vlan brief` | VLANs `11, 30, 40, 50, 99` — **ni una VLAN fuera de esa lista** |
| `show interfaces trunk` | un trunk en el uplink con `11, 30, 40, 50, 99` y native 999 sin aparecer en allowed |
| `show interfaces description \| include PM-` | `9` líneas, cada una empezando con `[PM-` |
| `ping 10.10.99.1` | responde (el default-gateway está bien) |
| `ping 10.10.11.1` | responde (la subinterfaz del router en esa VLAN está viva) |
| `show cdp neighbors` | `SW-CORE-MDF` (+ el switch par, si tiene doble uplink: `Gi0/1 (core)`) |

**No avances** si `ping 10.10.99.1` falla (falta `ip default-gateway`), si el
trunk no muestra la lista completa de VLANs, o si `show interfaces description`
no devuelve `9` líneas.


---

### SW-GUARD — 7 puertos de acceso

**Qué hace:** VLANs del edificio, trunks de uplink, SVI de gestión `10.10.99.28`,
puertos de acceso con la etiqueta `PM-…` en la descripción, y
`ip default-gateway 10.10.99.1` (sin esa línea el switch no responde al ping
de control: es el error más frecuente de AE2).

**Configuración a aplicar** (clic derecho → CLI → pegar entero):

```text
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
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
crypto key generate rsa modulus 1024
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

**Verificación (obligatoria):**

| Comando | Esperado |
|---|---|
| `show vlan brief` | VLANs `11, 30, 40, 50, 99` — **ni una VLAN fuera de esa lista** |
| `show interfaces trunk` | un trunk en el uplink con `11, 30, 40, 50, 99` y native 999 sin aparecer en allowed |
| `show interfaces description \| include PM-` | `7` líneas, cada una empezando con `[PM-` |
| `ping 10.10.99.1` | responde (el default-gateway está bien) |
| `ping 10.10.11.1` | responde (la subinterfaz del router en esa VLAN está viva) |
| `show cdp neighbors` | `SW-CORE-MDF` (+ el switch par, si tiene doble uplink: `Gi0/1 (core) y Gi0/2 (respaldo)`) |

**No avances** si `ping 10.10.99.1` falla (falta `ip default-gateway`), si el
trunk no muestra la lista completa de VLANs, o si `show interfaces description`
no devuelve `7` líneas.


---

### SW-BASCU — 4 puertos de acceso

**Qué hace:** VLANs del edificio, trunks de uplink, SVI de gestión `10.10.99.30`,
puertos de acceso con la etiqueta `PM-…` en la descripción, y
`ip default-gateway 10.10.99.1` (sin esa línea el switch no responde al ping
de control: es el error más frecuente de AE2).

**Configuración a aplicar** (clic derecho → CLI → pegar entero):

```text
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
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
crypto key generate rsa modulus 1024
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

**Verificación (obligatoria):**

| Comando | Esperado |
|---|---|
| `show vlan brief` | VLANs `11, 30, 40, 50, 99` — **ni una VLAN fuera de esa lista** |
| `show interfaces trunk` | un trunk en el uplink con `11, 30, 40, 50, 99` y native 999 sin aparecer en allowed |
| `show interfaces description \| include PM-` | `4` líneas, cada una empezando con `[PM-` |
| `ping 10.10.99.1` | responde (el default-gateway está bien) |
| `ping 10.10.11.1` | responde (la subinterfaz del router en esa VLAN está viva) |
| `show cdp neighbors` | `SW-CORE-MDF` (+ el switch par, si tiene doble uplink: `Gi0/1 (core) y Gi0/2 (respaldo)`) |

**No avances** si `ping 10.10.99.1` falla (falta `ip default-gateway`), si el
trunk no muestra la lista completa de VLANs, o si `show interfaces description`
no devuelve `4` líneas.


**Verificación global de los 10 switches (en el core):**

| Comando | Esperado |
|---|---|
| `show spanning-tree inconsistentports` | **sin salida** (cualquier línea = BPDU descartada, error grave) |
| `show spanning-tree \| include Altn` | **exactamente 4** puertos `Altn Blk` (los 4 respaldos: NF-03, NF-04, D-06-R, D-09-R). 3 = falta un cable de respaldo; 5 = sobra un enlace |

**No avances** si no hay exactamente 4 alternates.

---

## Paso 5 — Firewall perimetral (sustituto 2811)

**Qué hace:** `outside 172.16.1.1/30` (hacia `R1-EDGE`) e `inside 172.16.0.2/30`
(hacia `R1-INTERVLAN`), ruta a la planta `10.10.0.0/16 → 172.16.0.1` y la política
perimetral (ACL `FW-OUT-IN`). **No hace NAT**: el NAT de la planta lo hace
`R1-EDGE` (el ASA original sí traducía; en este modelo ruteado queda en el borde).

**Configuración a aplicar:**

```text
!======================================================================
! ASA5505 - SUSTITUTO 2811 EN IOS (traduccion de configs/ASA5505.txt)   !
! El kit trae CLI de ASA (nameif/nat/fixup) que un 2811 rechaza: este  !
! bloque es la traduccion equivalente ya probada en el build previo.    !
!   outside Fa0/0 = 172.16.1.1/30   inside Fa0/1 = 172.16.0.2/30       !
! [C6] las publicaciones 203.0.113.3->10.10.99.11 quedan en R1-EDGE     !
!======================================================================
configure terminal
!
enable secret $1$PM$7tfZMpg/.zEVI.gF2jADq/
service password-encryption
hostname ASA-MDF
no ip domain-lookup
username netadmin privilege 15 secret $1$AD$Okv1J6bVs8CT0ETTNCVmg.
banner motd ^
  ASA-MDF - firewall perimetral (sustituto 2811 IOS) - Papel Misionero
  Habilitacion: netadmin / PapelMisionero2026
^
!
interface FastEthernet0/0
 description NF-02 -> R1-EDGE Gi0/0 - outside 172.16.1.0/30
 ip address 172.16.1.1 255.255.255.252
 no shutdown
!
interface FastEthernet0/1
 description NF-01B -> R1-INTERVLAN Gi0/1 - inside 172.16.0.0/30
 ip address 172.16.0.2 255.255.255.252
 no shutdown
!
! Ruta hacia la planta: el siguiente salto es el router inter-VLAN
ip route 10.10.0.0 255.255.0.0 172.16.0.1
!
! Politica perimetral (equivalente ACL del ASA): desde outside solo
! responde eco, y solo hacia el servidor publicado
ip access-list extended FW-OUT-IN
 permit icmp any any echo-reply
 permit tcp any host 10.10.99.11 eq www
 permit tcp any host 10.10.99.11 eq ftp
 deny   ip any any log
!
interface FastEthernet0/0
 ip access-group FW-OUT-IN in
!
! [C5] claves RSA para el SSH de gestion
ip ssh version 2
crypto key generate rsa modulus 1024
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

**Verificación:**

| Comando | Esperado |
|---|---|
| `show ip interface brief` | `Fa0/0 = 172.16.1.1` y `Fa0/1 = 172.16.0.2`, ambas up/up |
| `show ip route` | 2 `C` (los `/30`), 1 `S` `10.10.0.0/16 → 172.16.0.1` |
| `ping 172.16.0.1` | responde (`R1-INTERVLAN`) |
| `show ip access-lists` | `FW-OUT-IN` con echo-reply + www/ftp a `10.10.99.11` + deny |

**No avances** si alguno de los `/30` no está `up/up` (revisá los cables `NF-01B`
y `NF-02`) o si falta la ruta a `10.10.0.0/16`.

---

## Paso 6 — `R1-EDGE` y los dos carriers

### 6.1 `R1-EDGE`

**Qué hace:** NAT overload hacia los dos carriers (rutas separadas), ruta a la
planta vía firewall, y la publicación del servidor `[C6]`.

**Configuración a aplicar:**

```text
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
! [C1] marca NAT requerida (hacia firewall/planta) - el kit no la incluia
 ip nat inside
 no shutdown
!
! ---------------------------------------------------------------
! Acometida ISP 1 (principal) e ISP 2 (respaldo, ruta separada)
! ---------------------------------------------------------------
interface Gi0/1
 description ISP-1 -> Carrier A - 203.0.113.0/29
 ip address 203.0.113.2 255.255.255.248
! [C1] marca NAT requerida (hacia carrier A) - el kit no la incluia
 ip nat outside
 no shutdown
!
interface Gi0/2
 description ISP-2 -> Carrier B - 198.51.100.0/29
 ip address 198.51.100.2 255.255.255.248
! [C1] marca NAT requerida (hacia carrier B) - el kit no la incluia
 ip nat outside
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
! [C4] wildcard corregido: 0.0.255.0 no matcheaba la 10.10.0.0/16
 permit ip 10.10.0.0 0.0.255.255 any
 deny   ip any any
!
! [C6] publicacion movida desde el firewall: el /29 203.0.113.0/29 esta
!      conectado aca, no en el sustituto del firewall (ahi no responderia ARP)
ip nat inside source static tcp 10.10.99.11 80 203.0.113.3 80
ip nat inside source static tcp 10.10.99.11 21 203.0.113.3 21
!
ip ssh version 2
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
crypto key generate rsa modulus 1024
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

**Verificación:**

| Comando | Esperado |
|---|---|
| `show ip interface brief` | `Gi0/0 172.16.1.2`, `Gi0/1 203.0.113.2`, `Gi0/2 198.51.100.2` |
| `show ip route` | `S 10.10.0.0/16 → 172.16.1.1`, `S* 0.0.0.0/0 → 203.0.113.1` y el mismo con **AD 20** vía `198.51.100.1` |
| `ping 172.16.1.1` | responde (firewall) |
| `ping 203.0.113.1` | responde (carrier A) |
| `show ip nat statics` (o `show ip nat translations`) | las 2 entradas `10.10.99.11:80/21 → 203.0.113.3` `[C6]` |

### 6.2 `ISP-A`

**Configuración a aplicar:**

```text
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
! [C3] shorthand corregido: '192.168.101' IOS lo expande mal
 network 192.168.101.0 255.255.255.0
 default-router 192.168.101.1
 dns-server 8.8.8.8
 exit
!
interface Fa0/0
 description WAN -> R1-EDGE (203.0.113.0/29)
 ip address 203.0.113.1 255.255.255.248
! [C1] marca NAT requerida (WAN hacia R1-EDGE)
 ip nat outside
 no shutdown
!
interface Fa0/1
 description LAN de clientes del carrier
 ip address 192.168.101.1 255.255.255.0
! [C1] marca NAT requerida (LAN del carrier)
 ip nat inside
 no shutdown
!
ip route 0.0.0.0 0.0.0.0 203.0.113.2
ip nat inside source list ISP-A-ACL interface Fa0/0 overload
ip access-list extended ISP-A-ACL
! [C3] wildcard corregido: 0.0.0.0 solo matchea .0
 permit ip 192.168.101.0 0.0.0.255 any
 deny   ip any any
!
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
ip ssh version 2
crypto key generate rsa modulus 1024
line vty 0 4
 password PapelMisionero2026
 login
!
end
! copy running-config startup-config
```

**Verificación:**

| Comando | Esperado |
|---|---|
| `show ip interface brief` | `Fa0/0 203.0.113.1`, `Fa0/1 192.168.101.1` |
| `show ip dhcp pool` | pool `ISP-A-LAN`, network `192.168.101.0/24` (tras `[C3]`) |
| `ping 203.0.113.2` | responde (`R1-EDGE`) |

### 6.3 `ISP-B`

**Configuración a aplicar:**

```text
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
! [C3] shorthand corregido: '192.168.102' IOS lo expande mal
 network 192.168.102.0 255.255.255.0
 default-router 192.168.102.1
 dns-server 8.8.8.8
 exit
!
interface Fa0/0
 description WAN -> R1-EDGE (198.51.100.0/29)
 ip address 198.51.100.1 255.255.255.248
! [C1] marca NAT requerida (WAN hacia R1-EDGE)
 ip nat outside
 no shutdown
!
interface Fa0/1
 description LAN de clientes del carrier
 ip address 192.168.102.1 255.255.255.0
! [C1] marca NAT requerida (LAN del carrier)
 ip nat inside
 no shutdown
!
ip route 0.0.0.0 0.0.0.0 198.51.100.2
ip nat inside source list ISP-B-ACL interface Fa0/0 overload
ip access-list extended ISP-B-ACL
! [C3] wildcard corregido: 0.0.0.0 solo matchea .0
 permit ip 192.168.102.0 0.0.0.255 any
 deny   ip any any
!
! [C5] claves RSA: sin esto, el SSH del paso de pruebas no funciona (kit sin crypto key)
ip ssh version 2
crypto key generate rsa modulus 1024
line vty 0 4
 password PapelMisionero2026
 login
!
end
! copy running-config startup-config
```

**Verificación:** igual que ISP-A con `198.51.100.1` y `192.168.102.0/24`;
`ping 198.51.100.2` responde.

**No avances del Paso 6** si alguno de los `/29` no sube o si `show ip route` en
`R1-EDGE` no muestra la ruta por defecto de AD 20.

---

## Paso 7 — Servidores, Call Agent y hosts ISP (GUI)

Todos por **Config → Desktop → IP Configuration** (estático):

| Equipo | IP | Máscara | Gateway | DNS |
|---|---|---|---|---|
| `SRV-ARCHIVOS` | `10.10.99.11` | `/24` | `10.10.99.1` | `10.10.99.11` |
| `SRV-CORREO` | `10.10.99.12` | `/24` | `10.10.99.1` | `10.10.99.11` |
| `CALL-AGENT` | `10.10.99.10` | `/24` | `10.10.99.1` | `10.10.99.11` |
| `PC-ISP-A` | `192.168.101.10` | `/24` | `192.168.101.1` | — |
| `PC-ISP-B` | `192.168.102.10` | `/24` | `192.168.102.1` | — |

**Verificación:**

| Dónde | Comando | Esperado |
|---|---|---|
| `SRV-ARCHIVOS` | `ping 10.10.99.12` | responde (L2 en VLAN 99) |
| `SRV-ARCHIVOS` | `ping 10.10.99.1` | responde (llega al gateway por el trunk del router) |
| `SRV-ARCHIVOS` | `ping 10.10.10.1` | responde (ruteo inter-VLAN de la consigna 6) |
| `PC-ISP-A` | `ping 192.168.101.1` | responde (LAN del carrier) |

**No avances** si el servidor no alcanza `10.10.99.1` o `10.10.10.1`.

---

## Paso 8 — Los 135 equipos finales (GUI)

Fuente de verdad: columna `ip` de **`03_MAPA_PUERTOS_AE2.csv`** (switch, puerto,
VLAN, IP). Regla por familia:

| Familia | Cant. | Modo | Dónde |
|---|---|---|---|
| `PC-*` (41) | 41 | **DHCP** | Desktop → IP Configuration → DHCP |
| `TEL-*` (39) | 39 | **DHCP** (pool V40) | igual; en modo *realtime* el lease es confiable |
| `CAM-*` (33) | 33 | estática `10.10.30.10`–`.42` | gw `10.10.30.1`, DNS `10.10.99.11` |
| `IMPR-*` (8) | 8 | estática (ver CSV) | gw según VLAN, DNS `10.10.99.11` |
| `AP-*` (14) | 14 | estática `10.10.50.10`–`.23` | gw `10.10.50.1`, DNS `10.10.99.11` |

**Verificación:**

| Comando / dónde | Esperado |
|---|---|
| `ipconfig` en 2 PC de edificios distintos | IP `10.10.1x.100`–`.199` con su gateway |
| `show ip dhcp binding` en `R1-INTERVLAN` | **80 leases** (41 PC + 39 teléfonos) |
| `ping 10.10.30.1` desde una `CAM-*` (ipconfig + ping) | responde |
| `show power inline` en `SW-ADM-B` (si querés evidencia de PoE) | puertos de TEL/CAM/AP en `auto` |

> Si una PC DHCP no toma IP: pasá a modo *realtime*, esperá ~45 s (renovación) y
> volvé a intentar. En modo simulación el DHCP es poco confiable en PT.

**No avances** si los leases no suman 80 o si alguna familia no alcanza su gateway.

---

## Paso 9 — Pruebas de las 6 consignas (evidencia final)

Secuencia completa en `08_PLAN_PRUEBAS_AE2.md`; este es el mínimo que cierra la
guía. **Capturá pantalla de cada fila.**

| # | Qué probar | Comando | Esperado | Consigna |
|---|---|---|---|---|
| 1 | vecinos del core | `show cdp neighbors` (core) | 16 vecinos | 1 |
| 2 | las 7 VLANs L2 | `show vlan brief` (un acceso) | solo las VLANs de su edificio | 4 |
| 3 | trunks por interfaz | `show interfaces trunk` (core) | allowed correctos en los 15 puertos | 5 |
| 4 | router-on-a-stick | desde `PC-ADM-01`: `ping 10.10.11.1` y `ping 10.10.11.31` (PC de Acopio) | responden (V10 → V11 cruza el router) | 6 |
| 5 | DHCP de la planta | `show ip dhcp binding` | 80 leases | 6 |
| 6 | STP/RSTP (4 alternates) | core: `show spanning-tree \| include Altn` | exactamente 4 `Altn Blk` | 2 |
| 7 | conmutación de anillo | desconectá `NF-00` (`SW-ADM-A Gi0/1`<->core), esperá ~3 s, `ping 10.10.99.1` desde una PC de ADM | responde por `NF-03`/`SW-ADM-B`; reconectá y verificá que vuelva a bloquear | 2 |
| 8 | salida a Internet | desde `PC-ADM-01`: `ping 192.168.101.10` | responde (NAT + doble carrier) | 1 |
| 9 | SSH | desde una PC de la VLAN 99 o de datos: `ssh -l netadmin 10.10.99.21` con `N3t4dm1n` | entra al switch | consigna SSH |

**Criterio final de aceptación:** las 9 filas en verde y los 4 alternates exactos.
Si alguna falla, volvé al paso de la fila: la guía está ordenada para que la causa
quede atrás, no adelante.

---

## Ajustes Visuales y Estéticos

> Esta sección es sólo de recomendaciones para aplicar **a mano** en la interfaz de
> Packet Tracer antes de presentar. No cambia ninguna configuración.

### 1. Etiquetas en pantalla (anotaciones)

- Las `description` de los puertos **ya traen la etiqueta** (`[PM-ADM-A-001-D] …`):
  se ven con `show interfaces description`, no hay que agregar nada en la CLI.
- Para que se lea en pantalla al presentar, usá la **anotación de PT** (chincheta con
  ícono de nota, barra de herramientas) y pegá el código sobre cada equipo de red
  (los 19). **No pegues 135 anotaciones**: no se leen; el detalle va como anexo con
  `13_ETIQUETAS_IMPRIMIBLES.html`.
- Texto sugerido por anotación: el código arriba (`PM-GUA-1-001-D`) y el nombre
  corto abajo, igual que el sticker impreso.

### 2. Colores

Los colores del proyecto son los de **las etiquetas impresas** (Tabla 4 de
`04_ETIQUETADO.md`), con franja en el borde izquierdo del sticker:

| VLAN | Color | | VLAN | Color |
|---|---|---|---|---|
| 10 Datos/Adm. | azul `#1f4e9c` | | 40 VoIP | blanco `#f2f2f2` |
| 11 Datos generales | celeste `#2e9bd6` | | 50 Wi-Fi | violeta `#7a3fa0` |
| 20 Producción | verde `#1f7a3d` | | 99 Gestión | amarillo `#d9a400` |
| 30 CCTV | negro `#111111` | | 999 native | gris, **no se etiqueta** |

En pantalla Packet Tracer no recolorea dispositivos: el color "virtual" se logra con
las **notas de zona** (ver punto 3) y leyendo la franja de los stickers en las
capturas de las patcheras. El color no reemplaza al código: sirve para reconocer la
VLAN de un vistazo a contraluz.

### 3. Agrupaciones lógicas en el workspace

El layout ya está agrupado; acá van los ajustes para que se lea en una defensa:

- **Títulos de zona con Place Note** (mayúsculas, centradas arriba de cada grupo):
  `MDF — RACK 42U`, `PRODUCCIÓN`, `ADM (MDF)`, y una fila por IDF a la derecha:
  `ACOPIO`, `CALIDAD`, `EMPAQUE`, `GUARDIAS`, `RECEPCIÓN`, `BÁSCULAS`.
- **Regla de posición** (ya aplicada, mantenela): routers/firewall a la izquierda,
  core al centro, bancos ADM/PROD abajo del MDF, columna de IDF a la derecha, y los
  equipos de cada switch en su banda inmediata — un switch siempre "encabeza" a sus
  equipos.
- **Carrier a la extremeña izquierda** (`ISP-A`/`ISP-B` + sus hosts), separados con
  una nota `INTERNET / WAN`.
- Si agregás equipos a mano después, respetá la banda del switch: no los sueltes en
  el vacío entre zonas.

### 4. Limpieza de la pantalla

- *Options → Preferences*: ocultar *Network Device Labels* y *End Device Labels*
  (ya en Paso 0); las anotaciones propias sí quedan visibles.
- Los enlaces de respaldo (`NF-03`, `NF-04`, `D-06-R`, `D-09-R`) se pueden marcar
  con una nota corta `RESPALDO (RSTP alternate)` al lado de cada uno: es lo primero
  que se pregunta en la consigna 2.
- Para el rack: *Physical Workspace* muestra el MDF en su vista física; sirve como
  captura de "dónde vive" el equipo, pero el diagrama de la defensa es el lógico.
- Guardá `PapelMisionero_AE2.pkt` y exportá el diagrama lógico como imagen
  (la copia del diagrama ya existe en `12_DIAGRAMA_TOPOLOGIA_AE2.png`).

---

*Fuentes: `configs/*.txt` (bloques) con correcciones C1–C6 · `01_CABLEADO_AE2.csv` ·
`03_MAPA_PUERTOS_AE2.csv` · `04_ETIQUETADO.md` · `08_PLAN_PRUEBAS_AE2.md` ·
`00_TUTORIAL_MAESTRO_AE2.md` (orden y salidas esperadas).*
