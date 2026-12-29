! =====================================================================
!  PLANTILLA EN BLANCO - ASA5505
!  Generada de configs/ASA5505.txt. NO contiene valores: todo dato
!  concreto (IP, claves, rangos) esta como {{PLACEHOLDER}}.
!  El valor de cada placeholder esta en guia_configuracion.md (paso
!  correspondiente) y en el kit original (configs/ASA5505.txt).
!  Rellenar en el orden de la guia y verificar tras cada paso.
! =====================================================================

!======================================================================
!         ASA5505 - Firewall perimetral del Centro de Computo          !
!inside {{DIR_IP}}/30 · outside {{DIR_IP}}/30 · NAT + servicios publicados!
!======================================================================
enable
configure terminal

! ---------------------------------------------------------------
! Administracion del firewall
! ---------------------------------------------------------------
enable password {{CLAVE}}
passwd {{HABILITACION}}
enable secret {{CLAVE}}
hostname ASA-MDF
no names
service password-encryption
name {{DIR_IP}} {{MASCARA}} RED-INTERNA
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
 ip address {{DIR_IP_Gig0-0}} {{MASCARA}}
 no shutdown
exit
!
interface Gig0/1
 nameif inside
 security-level 100
 ip address {{DIR_IP_Gig0-1}} {{MASCARA}}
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
route inside {{DIR_IP}} {{MASCARA}} {{DIR_IP}}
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
access-list PUB-WEB extended permit tcp any host {{DIR_IP}} eq www
access-list PUB-WEB extended permit tcp any host {{DIR_IP}} eq ftp
static (inside,outside) tcp {{DIR_IP}} 80 {{DIR_IP}} 80
static (inside,outside) tcp {{DIR_IP}} 21 {{DIR_IP}} 21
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
ssh {{DIR_IP}} {{MASCARA}} management
ssh timeout 30
no http {{DIR_IP}} {{DIR_IP}}
no http enable
crypto key generate rsa modulus 2048
logging host inside {{DIR_IP}}
!
write memory
end
copy running-config startup-config
