! =====================================================================
!  PLANTILLA EN BLANCO - R1-EDGE
!  Generada de configs/R1-EDGE.txt. NO contiene valores: todo dato
!  concreto (IP, claves, rangos) esta como {{PLACEHOLDER}}.
!  El valor de cada placeholder esta en guia_configuracion.md (paso
!  correspondiente) y en el kit original (configs/R1-EDGE.txt).
!  Rellenar en el orden de la guia y verificar tras cada paso.
! =====================================================================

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
enable secret {{CLAVE}}
service password-encryption
hostname R1-EDGE
no ip domain-lookup
username netadmin privilege 15 secret {{CLAVE}}
banner motd ^
  R1-EDGE  -  Router de borde  -  Papel Misionero
^
!
! ---------------------------------------------------------------
! Interfaz hacia el firewall perimetral (dentro del rack del MDF)
! ---------------------------------------------------------------
interface Gi0/0
 description NF-02 -> ASA5505 outside - {{DIR_IP_Gi0-0}}/30
 ip address {{DIR_IP_Gi0-0}} {{MASCARA}}
 no shutdown
!
! ---------------------------------------------------------------
! Acometida ISP 1 (principal) e ISP 2 (respaldo, ruta separada)
! ---------------------------------------------------------------
interface Gi0/1
 description ISP-1 -> Carrier A - {{DIR_IP_Gi0-1}}/29
 ip address {{DIR_IP_Gi0-1}} {{MASCARA}}
 no shutdown
!
interface Gi0/2
 description ISP-2 -> Carrier B - {{DIR_IP_Gi0-2}}/29
 ip address {{DIR_IP_Gi0-2}} {{MASCARA}}
 no shutdown
!
! ---------------------------------------------------------------
! Tabla de rutas: la red interna se alcanza por el firewall
! ---------------------------------------------------------------
ip route {{DIR_IP}} {{MASCARA}} {{DIR_IP}}
ip route {{DIR_IP}} {{DIR_IP}} {{DIR_IP}}
ip route {{DIR_IP}} {{DIR_IP}} {{DIR_IP}} 20
!
! ---------------------------------------------------------------
! NAT de salida de toda la planta hacia los dos carriers
! ---------------------------------------------------------------
ip nat inside source list RED-LOCAL interface Gi0/1 overload
ip nat inside source list RED-LOCAL interface Gi0/2 overload
ip access-list extended RED-LOCAL
 permit ip {{DIR_IP}} {{DIR_IP}} any
 deny   ip any any
!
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
