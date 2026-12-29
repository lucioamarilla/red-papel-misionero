! =====================================================================
!  PLANTILLA EN BLANCO - SW-CALID
!  Generada de configs/SW-CALID.txt. NO contiene valores: todo dato
!  concreto (IP, claves, rangos) esta como {{PLACEHOLDER}}.
!  El valor de cada placeholder esta en guia_configuracion.md (paso
!  correspondiente) y en el kit original (configs/SW-CALID.txt).
!  Rellenar en el orden de la guia y verificar tras cada paso.
! =====================================================================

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
enable secret {{CLAVE}}
service password-encryption
hostname SW-CALID
no ip domain-lookup
username netadmin privilege 15 secret {{CLAVE}}
banner motd ^
  SW-CALID  -  IDF Control de Calidad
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
 description SVI Gestion - {{DIR_IP_Vlan99}}
 ip address {{DIR_IP_Vlan99}} {{MASCARA}}
 no shutdown
!
ip default-gateway {{DIR_IP}}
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
 password {{CLAVE}}
line vty 0 4
 password {{CLAVE}}
 transport input ssh
 login local
!
end
! copy running-config startup-config
