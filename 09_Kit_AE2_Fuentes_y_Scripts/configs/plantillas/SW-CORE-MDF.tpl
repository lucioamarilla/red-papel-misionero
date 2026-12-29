! =====================================================================
!  PLANTILLA EN BLANCO - SW-CORE-MDF
!  Generada de configs/SW-CORE-MDF.txt. NO contiene valores: todo dato
!  concreto (IP, claves, rangos) esta como {{PLACEHOLDER}}.
!  El valor de cada placeholder esta en guia_configuracion.md (paso
!  correspondiente) y en el kit original (configs/SW-CORE-MDF.txt).
!  Rellenar en el orden de la guia y verificar tras cada paso.
! =====================================================================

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
enable secret {{CLAVE}}
service password-encryption
hostname SW-CORE-MDF
no ip domain-lookup
username netadmin privilege 15 secret {{CLAVE}}
banner motd ^
  SW-CORE-MDF  -  Centro de Computo Principal  -  Papel Misionero
  Switch Core L2 (AE2). Gestion: {{DIR_IP}}   Habilitacion: netadmin / {{HABILITACION}}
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
! que ahora es {{DIR_IP}} porque el .1 lo quedo el router.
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
 description Servidor de Archivos (FTP/HTTP) + DNS, IP {{DIR_IP_Fa0-10}}
 switchport mode access
 switchport access vlan 99
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
!
interface Fa0/11
 description Servidor de Correo (SMTP/POP3), IP {{DIR_IP_Fa0-11}}
 switchport mode access
 switchport access vlan 99
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
!
interface Fa0/12
 description Central IP emulada en Packet Tracer (sustituye a la UCM6304), IP {{DIR_IP_Fa0-12}}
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
 ip address {{DIR_IP_Vlan99}} {{MASCARA}}
 no shutdown
!
ip default-gateway {{DIR_IP}}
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
 password {{CLAVE}}
 logging synchronous
line vty 0 4
 password {{CLAVE}}
 transport input ssh
 login local
!
end
! copy running-config startup-config
