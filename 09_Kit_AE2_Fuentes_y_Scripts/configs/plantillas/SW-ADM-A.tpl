! =====================================================================
!  PLANTILLA EN BLANCO - SW-ADM-A
!  Generada de configs/SW-ADM-A.txt. NO contiene valores: todo dato
!  concreto (IP, claves, rangos) esta como {{PLACEHOLDER}}.
!  El valor de cada placeholder esta en guia_configuracion.md (paso
!  correspondiente) y en el kit original (configs/SW-ADM-A.txt).
!  Rellenar en el orden de la guia y verificar tras cada paso.
! =====================================================================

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
enable secret {{CLAVE}}
service password-encryption
hostname SW-ADM-A
no ip domain-lookup
username netadmin privilege 15 secret {{CLAVE}}
banner motd ^
  SW-ADM-A  -  Administracion (MDF, mismo rack que el Core)
  Gestion: {{DIR_IP}}   Habilitacion: netadmin / {{HABILITACION}}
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
 description SVI Gestion - {{DIR_IP_Vlan99}}
 ip address {{DIR_IP_Vlan99}} {{MASCARA}}
 no shutdown
!
ip default-gateway {{DIR_IP}}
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
 password {{CLAVE}}
line vty 0 4
 password {{CLAVE}}
 transport input ssh
 login local
!
end
! copy running-config startup-config
