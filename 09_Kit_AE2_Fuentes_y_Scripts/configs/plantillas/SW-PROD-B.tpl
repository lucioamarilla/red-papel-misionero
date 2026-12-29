! =====================================================================
!  PLANTILLA EN BLANCO - SW-PROD-B
!  Generada de configs/SW-PROD-B.txt. NO contiene valores: todo dato
!  concreto (IP, claves, rangos) esta como {{PLACEHOLDER}}.
!  El valor de cada placeholder esta en guia_configuracion.md (paso
!  correspondiente) y en el kit original (configs/SW-PROD-B.txt).
!  Rellenar en el orden de la guia y verificar tras cada paso.
! =====================================================================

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
enable secret {{CLAVE}}
service password-encryption
hostname SW-PROD-B
no ip domain-lookup
username netadmin privilege 15 secret {{CLAVE}}
banner motd ^
  SW-PROD-B  -  IDF Produccion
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
 password {{CLAVE}}
line vty 0 4
 password {{CLAVE}}
 transport input ssh
 login local
!
end
! copy running-config startup-config
