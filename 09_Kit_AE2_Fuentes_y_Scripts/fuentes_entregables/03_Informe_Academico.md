---
title: "Informe Académico"
subtitle: "Actividad de Evaluación 2 — Red de Datos y Cableado Estructurado · Proyecto «Papel Misionero»"
author: "Lucio Amarilla — Ingeniería en Sistemas"
date: "7 de octubre de 2026"
---

| Institución | Detalle |
|---|---|
| Universidad | Universidad de la Cuenca del Plata |
| Facultad | Facultad de Ingeniería |
| Carrera | Ingeniería en Sistemas |
| Materia | Redes de Datos |
| Actividad | AE2 — Diseño de red de datos y cableado estructurado |
| Herramienta principal | Cisco Packet Tracer |

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

[[INDICE]]

# Qué se hizo como trabajo académico

Este trabajo aplicó, sobre un caso de industria real modelado (Papel Misionero), los contenidos de la materia Redes de Datos: segmentación en VLANs, enrutamiento entre redes, redundancia de capa 2 con STP/RSTP, seguridad perimetral, direccionamiento y documentación técnica de una red de planta.

En concreto, el trabajo:

1. **Diseñó** la topología completa de la red: 8 edificios, 19 equipos de red, 135 puestos de trabajo, 7 VLANs y 159 enlaces, documentados en planillas de cableado, mapa de puertos y matriz de trunks.
2. **Configuró** los 16 equipos de red con Cisco IOS: router-on-a-stick con 7 subinterfaz 802.1Q, DHCP, RSTP con raíz y costos, firewall con ACL, NAT dual-carrier y publicación de servicios.
3. **Verificó** el comportamiento con el plan de pruebas: conectividad extremo a extremo, conmutación de enlaces redundantes, obtención de direcciones y salida a Internet.
4. **Documentó** la obra con cuatro documentos de entrega (ejecutivo, As-Built, manual de operación y este informe), configuraciones, anexos y etiquetas imprimibles.

El alcance del ejercicio es académico: el objetivo es demostrar dominio de los protocolos y de la metodología de diseño, no operar una red productiva real.

# Herramientas utilizadas

## Cisco Packet Tracer

Se utilizó **Cisco Packet Tracer 9.x** (versión de la Networking Academy) como entorno de diseño, configuración y prueba. Permite construir la topología con los dispositivos del catálogo, aplicar configuración IOS por CLI y simular el tráfico (PDUs ICMP, ARP, cortes de enlace en tiempo simulado).

**Limitaciones del simulador** que condicionaron el trabajo:

- No incluye todos los modelos de hardware real (se detallan en la sección siguiente).
- La simulación no modela tiempos de propagación ni cargas reales: las pruebas validan la **lógica** de la configuración, no el rendimiento.
- Algunos comandos IOS avanzados o modelos de switch concretos no están disponibles en su CLI.
- El simulador no implementa el cableado físico como elemento verificable (distancias, atenuación): esas validaciones son de diseño documental, apoyadas en las normas TIA/EIA.

## Otras herramientas

- **Planillas de cálculo** para el plan de datos, el mapa de puertos (135 filas) y el cableado (159 filas), con verificaciones cruzadas automáticas.
- **Documentación normativa** (TIA/EIA, RFC) para las decisiones de diseño de la sección 4.
- **Documentación oficial de Cisco IOS** para los comandos y la semántica de cada configuración.

# Limitaciones encontradas en Packet Tracer y sustituciones

| Elemento real del proyecto | Sustitución en Packet Tracer | Motivo | Efecto sobre el trabajo |
|---|---|---|---|
| Cisco ASA 5505 (firewall) | Router 2811 con IOS (`ASA-MDF`) | el ASA de PT no admite la topología diseñada | la función perimetral se replica con ACL extendida y rutas; la lógica de filtrado queda demostrada igual |
| UCM6304 (central telefónica IP) | Server-PT `CALL-AGENT` (10.10.99.10) | la UCM no existe en PT | la telefonía se valida hasta el registro por DHCP; la llamada no se simula |
| Switch de 48 puertos (ADM, PROD) | Dos bancos de 24 puertos unidos por trunk | PT 9 no ofrece switches de 48 puertos en su catálogo | misma cantidad de puertos y VLANs; el troncal in-rack documenta la diferencia |
| Fibra OS2 en el backbone | Cables cobre en PT | PT permite pocos módulos SFP por switch | el medio real (ducto, longitud, tipo de fibra) queda declarado en las `description` de las interfaces y en la planilla de cableado |
| Teléfonos, cámaras y AP reales | PC-PT / impresoras con la IP correspondiente | modelos equivalentes funcionales | se valida el direccionamiento y la VLAN de cada servicio |

Ninguna sustitución altera el direccionamiento, las VLAN ni la topología: la red que se pruebe en PT es la misma que la documentada para el hardware físico.

# Decisiones de diseño y su justificación

## Gateway dedicado en router (router-on-a-stick)

El ruteo entre las 7 VLANs se resuelve con un router (`R1-INTERVLAN`) con una subinterfaz 802.1Q por VLAN, en lugar de SVI en el switch core. Justificación teórica y práctica:

- **Separación de funciones**: el core queda como conmutador L2 puro; un error de configuración en un switch de acceso no puede afectar el ruteo de toda la planta.
- **Tolerancia a fallos de operación**: el router se puede reemplazar por un equipo igual sin tocar los 135 puertos de acceso.
- **Control de acceso**: al concentrar el ruteo en un equipo, las políticas entre VLANs se aplican en un solo lugar (evolución natural hacia ACLs entre zonas).

## Redundancia con Rapid-PVST y costos forzados

La tolerancia a fallos se diseña con **4 enlaces de respaldo** (dos anillos in-rack y dos pares de fibra por traza separada) bloqueados por RSTP:

- **RSTP (802.1w)** en lugar de STP clásico (802.1D): convergencia de 2–6 s contra 30–50 s; medido y documentado en el material de la asignatura.
- **Raíz fija en el core** (`priority 4096`): hace determinístico el árbol; todos los uplinks de acceso son root port directo.
- **`spanning-tree cost 40000` en los respaldos** (doble del default 20000 de 1 Gb): con costos iguales, STP desempata por bridge/port ID (dependiente de direcciones MAC, impredecible); con costos distintos, el bloqueo es predecible y verificable.
- **`portfast` + `bpduguard` en los 135 puertos de acceso**: los equipos finales no esperan timers de STP y un switch ajeno enchufado por error bloquea el puerto en lugar de comprometer el árbol.

Justificación del **número** de enlaces: un respaldo por tipo de riesgo real de tendido (traza separada para Básculas, que cruza el playón de maniobras; anillos in-rack para Administración y Producción, que no suman fibra de campo), sin duplicar ductos donde el segundo enlace compartiría el mismo riesgo (Acopio, Recepción).

## Segmentación en 7 VLANs

Criterio de segmentación por **función y riesgo**, no por departamento: datos de oficina (10), datos generales de planta (11), producción (20), CCTV (30), VoIP (40), Wi-Fi (50) y gestión (99). Justificación:

- el tráfico de cámaras y voz no compite con el de las PC (dominios de broadcast acotados);
- la Wi-Fi (borde de confianza) queda en red propia, con puertos de acceso `bpduguard`;
- la gestión (99) separa la administración de los equipos de los datos de usuario.

## Seguridad perimetral

Firewall con **lista explícita de permisos** (`deny ip any any` al final): sólo eco ICMP de respuesta y web/FTP del servidor de archivos. PAT (NAT overload) en el router de borde sobre las dos interfaces de carrier, con ACL `RED-LOCAL` que traduce únicamente la red privada `10.10.0.0/16`. Publicación de servicios con NAT estático hacia la IP documentación pública del carrier A (RFC 5737), lo que mantiene el laboratorio enrutablesmente seguro.

## Direccionamiento

Red privada `10.10.0.0/16` (RFC 1918) con `/24` por VLAN; enlaces punto a punto en `/30`; acometidas de carrier en `/29` de documentación (RFC 5737). El esquema es extensible (254 hosts por área) y no depende de la topología física.

## Doble acometida de carrier

Dos rutas por defecto en `R1-EDGE`, la principal con distancia administrativa 1 y la de respaldo con 20: el failover de salida es automático y no requiere protocolo adicional. Es un mecanismo distinto del RSTP (capa 3 contra capa 2) y complementario.

# Supuestos establecidos

- **Carriers modelados**: `ISP-A` y `ISP-B` son routers que emulan a los operadores; los bloques `203.0.113.0/29` y `198.51.100.0/29` pertenecen al rango de documentación de la RFC 5737.
- **Direccionamiento privado**: toda la planta usa `10.10.0.0/16` (RFC 1918); la salida a Internet se resuelve con PAT.
- **Equipo existente**: el inventario de hardware físico del proyecto (definido al inicio) es el que se modela; los 135 puestos y sus direcciones no cambian respecto de la primera etapa del proyecto (AE1).
- **Sin credenciales en la entrega**: la versión de las configuraciones entregadas no incluye claves de acceso (criterio académico del ejercicio); la variante endurecida se documenta como alternativa.
- **Costos y presupuesto**: las cifras del Informe Ejecutivo son estimaciones referenciales ancladas a los volúmenes del proyecto, no presupuestos cotizados.

# Alcance del trabajo en Packet Tracer

Dentro de PT se construyó y verificó:

- los 156 dispositivos del workspace (19 de red + 137 finales) con sus 159 enlaces;
- la configuración CLI de los 16 equipos de red;
- pruebas de conectividad: gateway propio, ruteo entre VLANs, VLAN→servidor, salida al borde→carrier;
- pruebas de redundancia: corte de enlace con conmutación RSTP y failover de carrier;
- el direccionamiento por DHCP y estáticos de los 135 equipos finales.

Fuera del alcance de la simulación (y declarado como tal): tiempos reales de convergencia, rendimiento con carga, pruebas de atenuación de fibra, voz end-to-end sobre la central emulada y la instalación física (zanjas, ductos, terminación óptica), esta última documentada según las normas de la sección de bibliografía.

# Aclaración de alcance: simulación y hardware físico

**El caso se modela y verifica en Cisco Packet Tracer, pero la configuración final se aplica sobre los dispositivos físicos definidos al inicio del proyecto.** Los archivos de configuración entregados (`04_Configuraciones/`) están redactados en IOS estándar, sin depender de comandos propios del simulador, de modo que puedan aplicarse directamente sobre el hardware real de la planta. Las sustituciones propias de PT (sección 3) son de modelado, no de diseño: la topología, el direccionamiento y la lógica de seguridad documentados son los que rigen para el equipo físico.

# Bibliografía y referencias

## Normas

1. ANSI/TIA-568.2-D, *Balanced Twisted-Pair and Optical Fiber Cabling and Components*, Telecommunications Industry Association, 2018.
2. ANSI/TIA-569-E, *Pathways and Spaces for Communications and Building Infrastructures*, TIA, 2020.
3. ANSI/TIA-606-C, *Administration Standard for Telecommunications Infrastructure*, TIA, 2017. *(Identificación y etiquetado: base de la nomenclatura `PM-…` de la entrega.)*
4. ISO/IEC 11801-1, *Generic cabling for customer premises*, 2017.

## Estándares de red

5. IEEE 802.1Q-2022, *Bridges and Bridged Networks — VLAN tagging*.
6. IEEE 802.1D-2004, *Media Access Control (MAC) Bridges* (STP).
7. IEEE 802.1w, *Rapid Spanning Tree Protocol* (enmienda a 802.1D).
8. IEEE 802.3, *Ethernet* (base del enlace físico y del PoE 802.3af/at).

## RFC

9. RFC 1918, *Address Allocation for Private Internets* (direccionamiento privado 10.0.0.0/8).
10. RFC 5737, *Documentation IPv4 Address Blocks* (203.0.113.0/24, 198.51.100.0/24).
11. RFC 3022, *Traditional IP Network Address Translator (Traditional NAT)* (PAT/NAT overload).

## Documentación técnica

12. Cisco Systems, *Cisco IOS Switching Configuration Guide* — VLANs, 802.1Q y RSTP.
13. Cisco Systems, *Security Configuration Guide for Cisco IOS* — ACL y NAT.
14. Cisco Systems, *Packet Tracer — Tutorials de la Networking Academy*.
15. Cisco Press, *Interconnecting Cisco Network Devices (ICND)* — fundamentos de enrutamiento y conmutación.

# Anexos

## Anexo A — Tabla de direccionamiento (resumen)

| VLAN | Subred | Gateway | Equipos | Modo |
|---|---|---|---|---|
| 10 — Administración | 10.10.10.0/24 | 10.10.10.1 | 21 (PC/IMPR) | DHCP .100–.199 |
| 11 — Datos generales | 10.10.11.0/24 | 10.10.11.1 | 21 (PC/IMPR) | DHCP .100–.199 |
| 20 — Producción | 10.10.20.0/24 | 10.10.20.1 | 7 (PC/IMPR) | DHCP .100–.199 |
| 30 — CCTV | 10.10.30.0/24 | 10.10.30.1 | 33 cámaras | estática .11–.43 |
| 40 — VoIP | 10.10.40.0/24 | 10.10.40.1 | 39 teléfonos | DHCP .100–.199 |
| 50 — Wi-Fi | 10.10.50.0/24 | 10.10.50.1 | 14 AP | estática .11–.24 |
| 99 — Gestión | 10.10.99.0/24 | 10.10.99.1 | 12 SVI + 3 servidores | estática |
| Enlaces | 172.16.0.0/30 y 172.16.1.0/30 | — | router ↔ firewall ↔ borde | punto a punto |
| WAN | 203.0.113.0/29 · 198.51.100.0/29 | — | borde ↔ carriers | punto a punto |

El detalle puerto a puerto (135 filas: equipo, switch, puerto, etiqueta, IP) está en `05_Anexos/Etiquetas_Datos.csv` y en el As-Built, sección de direccionamiento.

## Anexo B — Evidencias y capturas

- **Diagrama de topología**: `05_Anexos/Diagrama_Topologia_AE2.pdf` (300 dpi).
- **Checklist de pruebas ejecutadas**: `05_Anexos/Checklist_Verificacion.pdf` — cada bloque indica el comando, la salida esperada y el criterio de aceptación.
- **Capturas de pantalla de la simulación**: se incorporan en el Manual de Operación (placeholders numerados) y como evidencia de la defensa: corte de enlace con conmutación RSTP, `show spanning-tree` con raíz en el core, DHCP con asignaciones en rango, y `show ip nat translations` con ambas salidas.
- **Configuraciones verificadas**: los 16 archivos de `04_Configuraciones/`, con los tres hallazgos corregidos documentados en el As-Built.
