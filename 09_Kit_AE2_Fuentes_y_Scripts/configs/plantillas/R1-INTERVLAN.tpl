! =====================================================================
!  PLANTILLA EN BLANCO - R1-INTERVLAN
!  Generada de configs/R1-INTERVLAN.txt. NO contiene valores: todo dato
!  concreto (IP, claves, rangos) esta como {{PLACEHOLDER}}.
!  El valor de cada placeholder esta en guia_configuracion.md (paso
!  correspondiente) y en el kit original (configs/R1-INTERVLAN.txt).
!  Rellenar en el orden de la guia y verificar tras cada paso.
! =====================================================================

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
enable secret {{CLAVE}}
service password-encryption
hostname R1-INTERVLAN
no ip domain-lookup
username netadmin privilege 15 secret {{CLAVE}}
banner motd ^
  R1-INTERVLAN  -  Router de interconexion inter-VLAN  -  Papel Misionero
  Gateway de las 7 VLANs. Gestion: {{DIR_IP}}   Habilitacion: netadmin / {{HABILITACION}}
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
 ip address {{DIR_IP_Gi0-0.10}} {{MASCARA}}
 no shutdown
!
interface Gi0/0.11
 description VLAN 11 - DATOS GENERALES - gateway de la VLAN
 encapsulation dot1Q 11
 ip address {{DIR_IP_Gi0-0.11}} {{MASCARA}}
 no shutdown
!
interface Gi0/0.20
 description VLAN 20 - PRODUCCION - gateway de la VLAN
 encapsulation dot1Q 20
 ip address {{DIR_IP_Gi0-0.20}} {{MASCARA}}
 no shutdown
!
interface Gi0/0.30
 description VLAN 30 - CCTV - gateway de la VLAN
 encapsulation dot1Q 30
 ip address {{DIR_IP_Gi0-0.30}} {{MASCARA}}
 no shutdown
!
interface Gi0/0.40
 description VLAN 40 - VOIP - gateway de la VLAN
 encapsulation dot1Q 40
 ip address {{DIR_IP_Gi0-0.40}} {{MASCARA}}
 no shutdown
!
interface Gi0/0.50
 description VLAN 50 - WI-FI - gateway de la VLAN
 encapsulation dot1Q 50
 ip address {{DIR_IP_Gi0-0.50}} {{MASCARA}}
 no shutdown
!
interface Gi0/0.99
 description VLAN 99 - GESTION - gateway de la VLAN
 encapsulation dot1Q 99
 ip address {{DIR_IP_Gi0-0.99}} {{MASCARA}}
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
 description NF-01B -> ASA5505 Gig0/1 (inside) - {{DIR_IP_Gi0-1}}/30
 ip address {{DIR_IP_Gi0-1}} {{MASCARA}}
 no shutdown
!
! ---------------------------------------------------------------
! Tabla de rutas: el default sale por el firewall hacia el borde
!
! Las 7 VLANs son redes directamente conectadas a las subinterfaz, y
! el unico destino que falta es Internet. No hace falta ninguna ruta
! estatica: esa es la ventaja de mover el gateway aca.
! ---------------------------------------------------------------
ip route {{DIR_IP}} {{DIR_IP}} {{DIR_IP}}
!
! ---------------------------------------------------------------
! Servidor DHCP de la planta (en AE1 lo era el core)
!
! El servidor esta en la VLAN 99 y los pedidos llegan por la
! subinterfaz Gi0/0.99, que ya esta en esa VLAN: por eso NO hace
! falta 'ip helper-address'. Si algun dia el DHCP se moviera a una
! sola maquina de la VLAN 99, se agrega en cada subinterfaz:
!   ip helper-address {{DIR_IP}}
!
! Las camaras (V30), los AP (V50) y las impresoras llevan IP
! estatica: en Packet Tracer no todos los clientes DHCP de camara y
! AP son confiables.
! ---------------------------------------------------------------
ip dhcp excluded-address {{EXCLUIDO_INICIO}} {{EXCLUIDO_FIN}}
ip dhcp pool V10
 network {{DIR_IP}} {{MASCARA}}
 default-router {{DIR_IP}}
 dns-server {{DIR_IP}} {{DIR_IP}}
 domain-name papelmisionero.local
 range {{RANGO_DHCP_INICIO}} {{RANGO_DHCP_FIN}}
 exit
!
ip dhcp excluded-address {{EXCLUIDO_INICIO}} {{EXCLUIDO_FIN}}
ip dhcp pool V11
 network {{DIR_IP}} {{MASCARA}}
 default-router {{DIR_IP}}
 dns-server {{DIR_IP}} {{DIR_IP}}
 domain-name papelmisionero.local
 range {{RANGO_DHCP_INICIO}} {{RANGO_DHCP_FIN}}
 exit
!
ip dhcp excluded-address {{EXCLUIDO_INICIO}} {{EXCLUIDO_FIN}}
ip dhcp pool V20
 network {{DIR_IP}} {{MASCARA}}
 default-router {{DIR_IP}}
 dns-server {{DIR_IP}} {{DIR_IP}}
 domain-name papelmisionero.local
 range {{RANGO_DHCP_INICIO}} {{RANGO_DHCP_FIN}}
 exit
!
ip dhcp excluded-address {{EXCLUIDO_INICIO}} {{EXCLUIDO_FIN}}
ip dhcp pool V40
 network {{DIR_IP}} {{MASCARA}}
 default-router {{DIR_IP}}
 dns-server {{DIR_IP}} {{DIR_IP}}
 domain-name papelmisionero.local
 range {{RANGO_DHCP_INICIO}} {{RANGO_DHCP_FIN}}
 option 129 ip {{DIR_IP}}
! option 129 = auto-registro de los telefonos IP contra el Call
! Agent; en el hardware real seria la central UCM6304 (Seccion IV)
 exit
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
