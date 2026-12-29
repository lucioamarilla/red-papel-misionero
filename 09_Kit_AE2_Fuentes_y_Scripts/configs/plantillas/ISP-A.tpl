! =====================================================================
!  PLANTILLA EN BLANCO - ISP-A
!  Generada de configs/ISP-A.txt. NO contiene valores: todo dato
!  concreto (IP, claves, rangos) esta como {{PLACEHOLDER}}.
!  El valor de cada placeholder esta en guia_configuracion.md (paso
!  correspondiente) y en el kit original (configs/ISP-A.txt).
!  Rellenar en el orden de la guia y verificar tras cada paso.
! =====================================================================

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
enable secret {{CLAVE}}
service password-encryption
hostname ISP-A
no ip domain-lookup
ip dhcp pool ISP-A-LAN
 network 192.168.101 {{MASCARA}}
 default-router {{DIR_IP}}
 dns-server {{DIR_IP}}
 exit
!
interface Fa0/0
 description WAN -> R1-EDGE ({{DIR_IP_Fa0-0}}/29)
 ip address {{DIR_IP_Fa0-0}} {{MASCARA}}
 no shutdown
!
interface Fa0/1
 description LAN de clientes del carrier
 ip address {{DIR_IP_Fa0-1}} {{MASCARA}}
 no shutdown
!
ip route {{DIR_IP}} {{DIR_IP}} {{DIR_IP}}
ip nat inside source list ISP-A-ACL interface Fa0/0 overload
ip access-list extended ISP-A-ACL
 permit ip 192.168.101 {{DIR_IP}} any
 deny   ip any any
!
line vty 0 4
 password {{CLAVE}}
 login
!
end
! copy running-config startup-config
