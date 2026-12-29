! =====================================================================
!  PLANTILLA EN BLANCO - SW-GUARD
!  Generada de configs/SW-GUARD.txt. NO contiene valores: todo dato
!  concreto (IP, claves, rangos) esta como {{PLACEHOLDER}}.
!  El valor de cada placeholder esta en guia_configuracion.md (paso
!  correspondiente) y en el kit original (configs/SW-GUARD.txt).
!  Rellenar en el orden de la guia y verificar tras cada paso.
! =====================================================================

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
enable secret {{CLAVE}}
service password-encryption
hostname SW-GUARD
no ip domain-lookup
username netadmin privilege 15 secret {{CLAVE}}
banner motd ^
  SW-GUARD  -  IDF Guardias de Seguridad
  Gestion: {{DIR_IP}}   Habilitacion: netadmin / {{HABILITACION}}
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
 description SVI Gestion - {{DIR_IP_Vlan99}}
 ip address {{DIR_IP_Vlan99}} {{MASCARA}}
 no shutdown
!
ip default-gateway {{DIR_IP}}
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
 password {{CLAVE}}
line vty 0 4
 password {{CLAVE}}
 transport input ssh
 login local
!
end
! copy running-config startup-config
