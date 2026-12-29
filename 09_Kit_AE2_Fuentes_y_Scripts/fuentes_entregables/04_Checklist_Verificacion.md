# Checklist de verificación — AE2 «Papel Misionero»

Secuencia de verificación de la topología de Packet Tracer. Cada bloque indica **qué ejecutar**,
**dónde** y **qué resultado tiene que aparecer**. Hacé una captura de pantalla de cada bloque:
son la evidencia de que la red funciona.

**Versión de entrega:** adaptado a las configuraciones de esta entrega (acceso remoto
`line vty 0 4` con `no login`, sin credenciales). Cada bloque indica comando, salida
esperada y criterio de no-avance.

Los tests están en el mismo orden que las consignas, así que la revisión se puede hacer
consigna por consigna. **No avances al bloque siguiente sin que el actual dé exactamente lo que
dice acá**: los errores de configuración en capa 2 se muestran más tarde y más caros.

| # | Consigna | Bloque | Qué demuestra |
|---|---|---|---|
| 1 | Topología en Packet Tracer | Paso 1 | la red está cableada y los 19 equipos se ven entre sí |
| 4 | VLANs en capa 2 | Paso 2 | las 7 VLANs existen donde corresponde |
| 5 | Acceso / trunk por interfaz | Paso 3 | cada puerto está en el modo correcto |
| 6 | Router con subinterfaces | Paso 4 | el router es el gateway y rutea entre las 7 VLANs |
| 6 (cont.) | DHCP | Paso 5 | los equipos finales reciben IP del router |
| 3 | Etiquetado | Paso 6 | las 135 etiquetas coinciden en los tres puntos |
| 2 | Redundancia + STP/RSTP | Paso 7 | hay 4 enlaces bloqueados y convergen |
| 2 | Laboratorio STP vs RSTP | Paso 8 | la diferencia de 30 s contra 3 s, medida |
| 1 | Borde e Internet | Paso 9 | la salida a Internet no se rompió al cambiar el firewall |
| 1 | Administración remota | Paso 10 | los 13 equipos se alcanzan en remoto (Telnet sin autenticación) |

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

[[INDICE]]

---

## Paso 0 — Estado de la topología antes de configurar

Con la red cableada y todavía sin configuraciones:

- No hay VLANs creadas, así que los enlaces del backbone aparecen como **trunks con la VLAN 1**.
- Los switches de acceso no tienen SVI, así que todavía no se puede hacer SSH a ninguno.
- El `R1-INTERVLAN` no tiene subinterfaz, así que ninguna VLAN tiene gateway.
- Los equipos finales muestran la interfaz sin protocolo y sin IP.

Si eso es lo que ves, seguí con el paso 1.

---

## Paso 1 — Consigna 1: la topología está armada

### 1.a — Los 19 equipos de red están presentes y con nombre

```
   show version
```

O, más rápido, en Packet Tracer: el panel de la izquierda tiene que mostrar **19 equipos de
red**: 4 routers (`ISP-A`, `ISP-B`, `R1-EDGE`, `R1-INTERVLAN`), 1 firewall, 11 switches
(`SW-CORE-MDF` más los 10 de acceso), 2 servidores y 1 Call Agent.

**Esperado:** ningún equipo muestra el nombre por defecto (`Router`, `Switch-PT`, `PC`, `Server`).

### 1.b — Los 159 cables están conectados

```
   show cdp neighbors
```

en cada switch, uno por uno.

**Esperado en `SW-CORE-MDF`:**

```
   Device ID        Local Intrfce  Hold-time  Capability  Platform  Port ID
   SW-ADM-A         Gig 0/1        167        R S I      3560-24  Gig 0/1
   SW-ACPIO         Fas 0/1        167        R S I      3560-24  Gig 0/1
   SW-PROD-A        Fas 0/2        167        R S I      3560-24  Gig 0/1
   SW-CALID         Fas 0/3        167        R S I      3560-24  Gig 0/1
   SW-EMPAQ         Fas 0/4        167        R S I      3560-24  Gig 0/1
   SW-GUARD         Fas 0/5        167        R S I      3560-24  Gig 0/1
   SW-GUARD         Fas 0/6        167        R S I      3560-24  Gig 0/2
   SW-RECEP         Fas 0/7        167        R S I      3560-24  Gig 0/1
   SW-BASCU         Fas 0/8        167        R S I      3560-24  Gig 0/1
   SW-ADM-B         Fas 0/13       167        R S I      3560-24  Gig 0/2
   SW-PROD-B        Fas 0/14       167        R S I      3560-24  Gig 0/2
   SW-BASCU         Fas 0/15       167        R S I      3560-24  Gig 0/2
   R1-INTERVLAN     Gig 0/2        178        R S I      2911     Gig 0/0
```

**Los tres datos que hay que mirar con atención:**

- **`SW-GUARD` aparece dos veces** (en `Fa0/5` y en `Fa0/6`), y **`SW-BASCU` también dos veces**
  (en `Fa0/8` y en `Fa0/15`). No es un error: son los pares de enlaces redundantes.
- `SW-ADM-B` y `SW-PROD-B` aparecen **directamente en el core**, y no sólo a través de los bancos
  A. Son los anillos.
- `R1-INTERVLAN` aparece con capacidad `R` (router) y no `S`. Si aparece como switch, el cable
  está mal conectado.

**Esperado en `R1-INTERVLAN`:** un solo vecino, `SW-CORE-MDF Gig 0/2`. El router tiene **un solo
enlace** hacia la red: es el router-on-a-stick.

### 1.c — Los 135 equipos finales están cableados

En cada switch:

```
   show interfaces status
```

**Esperado:** 135 líneas con equipo en la última columna, en 10 switches distintos. Con un
script sobre `05_Anexos/Etiquetas_Datos.csv` se puede llevar la cuenta; el total tiene que dar 135.

*Alternativa rápida:* en Packet Tracer, sobre cada switch, la lista de puertos encendidos tiene
que coincidir con la última columna de `05_Anexos/Etiquetas_Datos.csv`.

---

## Paso 2 — Consigna 4: las VLANs

```
   show vlan brief
```

**Esperado:** las VLANs 10, 11, 20, 30, 40, 50, 99 y 999 en cada switch según su lista, con
`Fa0/x` en `access` y los uplinks en `trunk`.

*Repetir en los 11 switches.* En `SW-EMPAQ` la VLAN 20 **no** debe aparecer: Producción es el
único edificio con esa VLAN. En `SW-ADM-A` y `SW-ADM-B` la VLAN 11 tampoco debe aparecer.

```
   show interfaces trunk
```

**Esperado:** en `SW-CORE-MDF`, la línea de `Gi0/2` tiene que mostrar **las 7 VLANs**:

```
   Port        Mode         Encapsulation  Status        Native vlan
   Gi0/2       on           802.1q         trunking      999
   Vlans allowed on trunk: 10,11,20,30,40,50,99
```

Esa línea es la que hace funcionar la consigna 6: si le falta una VLAN, el router no puede ser
el gateway de esa VLAN y las máquinas de ella no llegan a las otras.

Ningún trunk debe incluir la 999 en la lista de permitidas: es sólo el nativo. Los troncales
internos entre bancos (`Gi0/2` ↔ `Gi0/1` de Administración y de Producción) también tienen que
aparecer, aunque no lleguen al core.

---

## Paso 3 — Consigna 5: cada interfaz, acceso o trunk

```
   show interfaces status
   show running-config | include switchport mode
```

**Esperado — la cuenta tiene que dar exacto:**

| Categoría | Cantidad | Cómo se reconoce |
|---|---|---|
| puertos de acceso | **135** | `access` en la columna Mode |
| troncales de uplink al core | **13** | `trunk` (incluye los 4 de respaldo) |
| troncales internos entre bancos | **2** | `trunk` (ADM-A↔ADM-B, PROD-A↔PROD-B) |
| trunk al router | **1** | `trunk` en `SW-CORE-MDF Gi0/2` |
| puertos de acceso a servidor | **3** | `access` en `Fa0/10`, `Fa0/11`, `Fa0/12` |
| puertos libres | 10 | `Fa0/9`, `Fa0/16`–`Fa0/24` del core |

Los 135 puertos de acceso tienen que estar **exactamente** en la VLAN que dice
`05_Anexos/Etiquetas_Datos.csv`, y **ninguno** puede ser trunk. Un error típico es dejar un puerto de
PC en el modo dynamic o en el nativo sin configurar: se detecta acá.

Un chequeo que vale la pena hacer, porque es el que más rápido delata un puerto mal patcheado:

```
   show mac address-table | include Vlan
```

Los 135 puertos de acceso tienen que tener al menos una MAC aprendida (la del equipo que está
enchufado). Si un puerto aparece sin MAC y con la VLAN equivocada, es que el equipo está en otra
toma.

---

## Paso 4 — Consigna 6: el router es el gateway de las 7 VLANs

### 4.a — Las 7 subinterfaces

En `R1-INTERVLAN`:

```
   show ip interface brief
```

**Esperado:**

```
   Interface              IP-Address      OK? Method Status                Protocol
   Gi0/0                  unassigned      YES NVRAM  up                    up
   Gi0/0.10               10.10.10.1      YES NVRAM  up                    up
   Gi0/0.11               10.10.11.1      YES NVRAM  up                    up
   Gi0/0.20               10.10.20.1      YES NVRAM  up                    up
   Gi0/0.30               10.10.30.1      YES NVRAM  up                    up
   Gi0/0.40               10.10.40.1      YES NVRAM  up                    up
   Gi0/0.50               10.10.50.1      YES NVRAM  up                    up
   Gi0/0.99               10.10.99.1      YES NVRAM  up                    up
   Gi0/1                  172.16.0.1      YES NVRAM  up                    up
```

Dos cosas que se miran acá y que valen por sí solas:

- **`Gi0/0` figura `unassigned`.** Si tuviera dirección, el diseño estaría mal: la interfaz
  física que sube al core no lleva IP, la llevan las subinterfaz.
- **Las 7 subinterfaz están `up/up`.** Si alguna queda `down`, es que el core no tiene
  cargada esa VLAN en el trunk `Gi0/2` (ver paso 2) o que el cable está mal.

### 4.b — La encapsulación

```
   show running-config | include encapsulation
```

**Esperado:** exactamente 7 líneas, `encapsulation dot1Q 10` … `encapsulation dot1Q 99`, y cada
número de VLAN tiene que coincidir con el número de la subinterfaz.

### 4.c — El core tiene que ser L2

En `SW-CORE-MDF`:

```
   show ip interface brief
```

**Esperado:** `Vlan99` con `10.10.99.2` en `up/up`, y **nada más**. No aparecen `Vlan10`,
`Vlan11`, `Vlan20`, `Vlan30`, `Vlan40` ni `Vlan50`.

```
   show ip route
```

**Esperado:** una sola línea, la connected de `10.10.99.0/24`. Si aparece `0.0.0.0/0` o una
ruta a `10.10.0.0/16`, quedó configuración de AE1 en el core.

### 4.d — Ruteo entre VLANs, la prueba de fondo

Desde `PC-ADM-01` (VLAN 10, Administración), en el *Command Prompt*:

```
   C:\>ping 10.10.10.1
   C:\>ping 10.10.11.1
   C:\>ping 10.10.20.1
   C:\>ping 10.10.30.1
   C:\>ping 10.10.40.1
   C:\>ping 10.10.50.1
   C:\>ping 10.10.99.1
```

**Esperado:** los 7 responden. Este es el test que demuestra la consigna 6: 7 gateways
distintos, todos en el mismo router, todos alcanzables desde una VLAN que no es la suya.

Y al revés, el camino completo de una PC a otra en otra VLAN:

```
   C:\>ping 10.10.11.101
```

desde `PC-ADM-01`, donde `10.10.11.101` es `PC-ACPIO-01` (VLAN 11, otro edificio). Si responde,
el paquete hizo: `SW-ADM-A` → core `Gi0/1` → core `Gi0/2` → `R1-INTERVLAN Gi0/0.11` → de vuelta
por el mismo trunk → core `Fa0/1` → `SW-ACPIO` → la PC. O sea, **salió a la red, volvió a
entrar por el mismo cable y llegó a otra VLAN**. Eso es router-on-a-stick, y verlo funcionar
una vez vale más que toda la teoría.

En `R1-INTERVLAN`, mientras se hace el ping:

```
   show ip route 10.10.11.101
```

**Esperado:** `10.10.11.0/24 is variably subnetted, 1 subnets, 1 masks` con
`[110000000.101/32 via 10.10.99.1]` — aparece la ruta *host* que el router aprendió del ARP del
gateway. Y:

```
   show arp
```

tiene que mostrar la MAC de `PC-ADM-01` aprendida en la subinterfaz `Gi0/0.10`. Eso confirma
que el router está resolviendo por cada VLAN.

### 4.e — La tabla de rutas del router

```
   show ip route
```

**Esperado:** 7 rutas `C` (las VLANs), 2 rutas `C` de los `/30` (172.16.0.0 y 172.16.1.0), y un
`S*` con `0.0.0.0/0 → 172.16.0.2`. **Ninguna ruta estática a una VLAN**: si aparece una, está
mal configurado.

---

## Paso 5 — DHCP (el router ahora es el servidor)

En una PC, en *Desktop → IP Configuration → DHCP*:

```
   show ip interface brief
```

**Esperado:** una dirección de `10.10.10.100` a `10.10.10.199` con máscara /24 y gateway
`10.10.10.1`.

En `R1-INTERVLAN`:

```
   show ip dhcp binding
```

**Esperado:** una línea por equipo que pidió direcciones, con la IP, el MAC y el nombre de
cliente. Y:

```
   show ip dhcp pool
```

**Esperado:** 4 pools (`V10`, `V11`, `V20`, `V40`), cada uno con su rango `.100` – `.199` y su
`default-router` apuntando a la subinterfaz correcta.

**La prueba que demuestra que el DHCP viene del router y no del core:** en `SW-CORE-MDF`, el
comando `show ip dhcp binding` tiene que dar **error**: no existe. Y `show running-config |
include ip dhcp` no devuelve nada. Si aparece un pool en el core, quedó la configuración de AE1.

**Nota de versión:** los pools de esta entrega no declaran `option 129` (auto-registro de
teléfonos). Si la consigna lo pide, se agrega `option 129 ip 10.10.99.10` en el pool `V40` y
se reverifica este paso contra el Call Agent.

---

## Paso 6 — Consigna 3: el etiquetado

### 6.a — Desde el switch

En cualquier switch de acceso:

```
   show interfaces description
```

**Esperado:** 135 líneas en total entre los 10 switches, y **cada una empieza con la etiqueta
de la roseta entre corchetes**:

```
   Fa0/1    PC data 1            down    PC-ADM-01          [PM-ADM-A-001-D] Puesto 1 - datos - PC-ADM-01
   Fa0/3    Phone 1              up      TEL-ADM-01         [PM-ADM-A-003-V] Telefono IP puesto 1 - voz - TEL-ADM-01
```

Un filtro rápido:

```
   show interfaces description | include PM-
```

tiene que devolver exactamente 135 líneas. Si devuelve menos, faltan descripciones: son los
puertos que se cablearon sin pegar la configuración del switch.

### 6.b — Los tres puntos coinciden

Elegí 3 puertos al azar y verificá la cadena completa. Por ejemplo:

| Punto | Dónde mirar | Qué tiene que decir |
|---|---|---|
| terminal | `PM-ADM-A-007-D` | sticker en la roseta del puesto 7 |
| rack | `PP-ADM-A` puerto `007` | `PM-ADM-A-007` y debajo `SW-ADM-A Fa0/7 · VLAN 10` |
| switch | `show interfaces description` en `Fa0/7` | `[PM-ADM-A-007-D]` |
| planilla | `05_Anexos/Etiquetas_Datos.csv` | fila con `PM-ADM-A-007-D` / `PP-ADM-A` / `007` / `SW-ADM-A` / `Fa0/7` |

**El número de la toma tiene que ser el mismo en los cuatro.** Si en algún punto no coincide,
la etiqueta mal pegada es la causa más probable de un error de patcheo posterior.

### 6.c — El color se corresponde

| Puerto | VLAN | Color esperado de la etiqueta |
|---|---|---|
| `SW-ADM-A Fa0/1` (PC) | 10 | azul |
| `SW-GUARD Fa0/1` (PC) | 11 | celeste |
| `SW-PROD-A Fa0/1` (PC) | 20 | verde |
| `SW-ACPIO Fa0/8` (cámara) | 30 | negro |
| `SW-ADM-A Fa0/20` (teléfono) | 40 | blanco |
| `SW-ADM-B Fa0/22` (AP) | 50 | violeta |

### 6.d — Las 2 tomas de reserva

`SW-ADM-A Fa0/23` y `Fa0/24` tienen etiqueta `PM-ADM-A-023-V` y `PM-ADM-A-024-V` con la leyenda
«libre», y su puerto en la patchera también está rotulado aunque no tenga nada patcheado.

---

## Paso 7 — Consigna 2: los cuatro enlaces redundantes

### 7.a — Los enlaces bloqueados

En `SW-GUARD`, `SW-BASCU`, `SW-ADM-B` y `SW-PROD-B`:

```
   show spanning-tree vlan 11
   show spanning-tree vlan 20
   show spanning-tree vlan 10
```

**Esperado, en cada uno de los cuatro, `Altn Blk` en el puerto de respaldo:**

| Switch | Puerto bloqueado | VLAN | Extremo |
|---|---|---|---|
| `SW-GUARD` | `Gi0/2` (cost 40000) | 11, 30, 40, 50, 99 | core `Fa0/6`, D-06 |
| `SW-BASCU` | `Gi0/2` (cost 40000) | 11, 30, 40, 50, 99 | core `Fa0/15`, D-09 |
| `SW-ADM-B` | `Gi0/2` (cost 40000) | 10, 30, 40, 50, 99 | core `Fa0/13`, anillo |
| `SW-PROD-B` | `Gi0/2` (cost 40000) | 11, 20, 30, 40, 50, 99 | core `Fa0/14`, anillo |

**Que haya 4 y no 5 es lo importante.** Si aparece un quinto alternate, hay un uplink más
redundante de lo que dice el diseño, y eso significa que un enlace que debía estar en servicio
está bloqueado: se está perdiendo capacidad.

Y que sean **exactamente** 4, ni 3 ni 5, es la prueba de que la determinancia del diseño
funcionó: los costos 40000 resolvieron todos los empates en la dirección prevista.

### 7.b — La raíz es el core

```
   SW-CORE-MDF# show spanning-tree vlan 10 | include Root ID|This bridge
   Root ID    Priority    4096
   This bridge is the root
```

```
   SW-BASCU# show spanning-tree vlan 11 | include Root ID|This bridge
   Root ID    Priority    4096
   This bridge is not the root
   ! en cualquier switch de acceso tiene que decir "is not the root"
```

### 7.c — No hay puertos inconsistentes

```
   show spanning-tree inconsistentports
```

**Esperado: sin salida, en los 11 switches.** Cualquier línea acá es un error grave: significa
que el switch está descartando BPDU. El síntoma típico es que dos máquinas de la misma VLAN no
se ven entre sí, y la causa casi siempre es un cable patcheado al switch equivocado.

### 7.d — Los puertos de acceso no generan BPDU

```
   show spanning-tree vlan 11 | include Fa0
```

**Esperado:** `Fa0/x` en `Desg FWD` con tipo `Edge`. Con `portfast` los 135 puertos de acceso
pasan a forwarding de inmediato. Sin `portfast`, un reinicio de switch dejaría 30 segundos sin
red en cada piso, y eso se nota.

### 7.e — La prueba de corte, enlace por enlace

Esta es la prueba que demuestra tolerancia a fallos. Se hace **una vez por cada uno de los 4
enlaces de respaldo**, y se anota el tiempo.

Preparación, en el switch del edificio afectado:

```
   SW-GUARD# ping 10.10.11.101 repeat 200
   ! 10.10.11.101 = PC-BASCU-01, en otra VLAN y en otro edificio
   ! el destino tiene que ser de otro edificio: si fuera local, el corte del uplink
   ! no se notaría y la prueba no probaría nada
```

| # | Se corta | A dónde cae el tráfico | Ping se corta | `show spanning-tree` después |
|---|---|---|---|---|
| 1 | `D-05` (core `Fa0/5`) | `D-06`, por `Gi0/2` | sí, 2 a 6 s | `Gi0/2` pasa a `Root/Desg/Fwd` |
| 2 | `D-08` (core `Fa0/8`) | `D-09`, por `Gi0/2` | sí, 2 a 6 s | `Gi0/2` pasa a `Root/Desg/Fwd` |
| 3 | `Fa0/13` (nada, ya está bloqueado) | no cambia | **no** | todo igual |
| 4 | `Gi0/1` de `SW-ADM-A` | `NF-03`, por `SW-ADM-B Gi0/2` | sí, 2 a 6 s | `SW-ADM-B Gi0/2` pasa a `Root/Desg/Fwd` |

El caso 3 es el que más cuesta explicar y el más importante: **cortar un enlace de respaldo no
corta el servicio**, porque ese enlace no estaba transportando tráfico. Un diseño de
redundancia bien hecho hace que la mitad de los enlaces sea «invisible» en operación normal.

**El caso 4 es el que demuestra el anillo:** con `SW-ADM-A` desconectado, los 24 puestos de
Administración (18 PC y 6 teléfonos) siguen funcionando, y llegan al core por el banco B. Eso no
hubiera pasado con la topología de AE1.

Después de cada prueba, **reconectar el enlace y verificar que vuelve a bloquearse solo**. Si
después de reconectar el enlace principal el otro queda transmitiendo, hay un problema de costos y hay que
volver a la redundancia del As-Built (sección 2.2).

---

## Paso 8 — Consigna 2: STP contra RSTP, medido

Este bloque es el que demuestra que se implementaron los dos protocolos. Va después del paso 7,
con la red estable.

**Preparación:** una terminal con `ping 10.10.11.101 repeat 200` desde `SW-GUARD`, con la marca
de tiempo visible, y otra terminal libre para los comandos de spanning tree.

### Prueba A — RSTP (802.1w)

1. En `SW-GUARD` y `SW-CORE-MDF`: `spanning-tree mode rapid-pvst`
2. Confirmá que `Gi0/2` está en `Altn Blk`:
   `show spanning-tree vlan 11`
3. **Cortá el `D-05`.** Anotá la hora y el segundo exacto.
4. Esperá a que el ping vuelva. Anotá cuánto tardó.
5. `show spanning-tree vlan 11` → `Gi0/2` ahora `Root/Desg/Fwd`.
6. **Reconectá el `D-05`.** Anotá cuánto tarda en volver a bloquearse `Gi0/2`.
7. `show spanning-tree vlan 11 detail | include edge` — el puerto alternate **no está** enviando
   BPDU.

**Esperado: 2 a 6 s en cada transición.**

### Prueba B — STP (802.1D)

1. En `SW-GUARD` y `SW-CORE-MDF`: `spanning-tree mode pvst`
2. **Cronometrá la estabilización inicial.** Esta vez la red tarda: es la convergencia de
   arranque de STP clásico, y es un dato que también sirve para la tabla.
3. Repetí los puntos 3 a 6 de la prueba A, con los mismos destinos.
4. `show spanning-tree vlan 11 detail` — el puerto alternate **sí** sigue enviando BPDU.
5. Volvé a `spanning-tree mode rapid-pvst` en los dos equipos y verificá que la red se
   estabiliza.

**Esperado: 30 a 50 s en cada transición.**

### La tabla que hay que entregar

| Medición | RSTP (802.1w) | STP (802.1D) | Diferencia |
|---|---|---|---|
| Convergencia al cortar `D-05` | ___ s | ___ s | ___ s |
| Bloqueo al reconectar `D-05` | ___ s | ___ s | ___ s |
| Estabilización inicial al cambiar de modo | ___ s | ___ s | ___ s |
| Paquetes perdidos en el corte | ___ | ___ | ___ |
| El alternate envía BPDU | no | sí | — |

Las dos salidas de `show spanning-tree` (antes del corte y después) van como anexo, y también
la captura de la terminal con el ping: el hueco en el log se ve solo, sin necesidad de
explicación.

---

## Paso 9 — El borde: firewall, router de carriers e Internet

### 9.a — La numeración del /30 con el firewall

En `R1-INTERVLAN`:

```
   show ip route 172.16.0.0
```

**Esperado:** `172.16.0.0/30 is directly connected, 172.16.0.0, 255.255.255.252` y
`172.16.1.0/30 is directly connected`. Más la ruta por defecto:

```
   S*    0.0.0.0/0 is variably subnetted, 2 subnets, 2 masks
   C        172.16.0.0/30 is directly connected, GigabitEthernet0/1
   L        172.16.0.1/32 is directly connected, GigabitEthernet0/1
   C        172.16.1.0/30 is directly connected, GigabitEthernet0/1
   S*    0.0.0.0/0 [1/0] via 172.16.0.2
```

En el firewall, `show route`:

**Esperado:** `10.10.0.0/16 via 172.16.0.1` (el **router**, no el core) y las dos subredes
`inside` y `outside` como directly connected.

> Si en el firewall aparece `via 172.16.0.2`, quedó la configuración de AE1, y el firewall está
> apuntando a un puerto del core que ya no existe.

### 9.b — Salida a Internet

Desde `PC-ADM-01`:

```
   C:\>ping 8.8.8.8
```

En Packet Tracer, `8.8.8.8` no existe: se usa **la otra red de pruebas**, o mejor, el propio
`PC-ISP-A`:

```
   C:\>ping 192.168.101.10
```

**Esperado: responde.** El camino es: `PC-ADM-01` → `SW-ADM-A` → core → `R1-INTERVLAN
Gi0/0.10` → default por `Gi0/1` → `ASA-MDF` (ACL perimetral) → `R1-EDGE` (PAT) → `ISP-A` → `PC-ISP-A`.

Verificar el NAT en el router de borde y el filtro en el firewall:

```
   R1-EDGE# show ip nat translations
   ASA-MDF# show access-lists FW-OUT-IN
```

**Esperado:** una traducción activa mientras el ping corre hacia `Gi0/1` (carrier A, menor
distancia administrativa), y contadores creciendo en las reglas de `FW-OUT-IN`.

### 9.c — La conmutación de carriers

En `R1-EDGE`, con el carrier A desconectado (`ISP-1`):

```
   R1-EDGE# ping 192.168.102.10 repeat 20
   R1-EDGE# show ip route 0.0.0.0
```

**Esperado:** las dos rutas por defecto siguen en la tabla, la activa pasa a ser la del carrier
B (`198.51.100.1`, distancia 20) y el ping a `PC-ISP-B` responde. Al reconectar el carrier A,
la tabla vuelve a la principal sin que nadie intervenga.

Esto **no cambió en AE2** y conviene decirlo: es el otro mecanismo de failover de la red, y no
tiene nada que ver con STP.

### 9.d — El servicio publicado

Desde `PC-ISP-A`:

```
   C:\>ping 203.0.113.3
```

En `R1-EDGE`:

**Esperado:** las dos entradas estáticas
`tcp 10.10.99.11 80 203.0.113.3 80` y `tcp 10.10.99.11 21 203.0.113.3 21`. Desde el
navegador, `http://203.0.113.3` tiene que mostrar la página del servidor de archivos. Los
servidores de correo y la central **no** están publicados: la tabla no muestra ninguna entrada
para `10.10.99.12` ni para `10.10.99.10`.

---

## Paso 10 — Administración remota (Telnet sin autenticación)

Desde `PC-ADM-01`:

```
   C:\>telnet 10.10.99.22
```

**Esperado:** entra directamente a `SW-ADM-B` **sin pedir contraseña**: la versión de entrega
declara `line vty 0 4` con `no login` en los 16 equipos.

Repetir con los 13 equipos de infraestructura:

| Equipo | Dirección | Equipo | Dirección |
|---|---|---|---|
| `R1-INTERVLAN` | 10.10.99.1 | `SW-EMPAQ` | 10.10.99.27 |
| `SW-CORE-MDF` | 10.10.99.2 | `SW-GUARD` | 10.10.99.28 |
| `SW-ADM-A` | 10.10.99.21 | `SW-RECEP` | 10.10.99.29 |
| `SW-ADM-B` | 10.10.99.22 | `SW-BASCU` | 10.10.99.30 |
| `SW-ACPIO` | 10.10.99.23 | `ASA-MDF` | desde la VLAN 99 |
| `SW-PROD-A` | 10.10.99.24 | | |
| `SW-PROD-B` | 10.10.99.25 | | |
| `SW-CALID` | 10.10.99.26 | | |

**Este bloque es el que detecta el error más común al montar AE2.**
Si el Telnet no entra pero `show ip interface brief` muestra la IP con `up/up`, lo que falta es
el `ip default-gateway 10.10.99.1`.

En `SW-CORE-MDF`, después de la sesión:

```
   show users
```

**Esperado:** la sesión remota activa. Y `show run | include default-gateway` tiene que dar
`ip default-gateway 10.10.99.1` en los 11 switches.


---

## Chequeo final, todo junto

Si todo lo anterior dio bien, esta secuencia resumen tiene que pasar entera sin un solo fallo:

| # | Prueba | Resultado esperado |
|---|---|---|
| 1 | `show cdp neighbors` en el core | 16 vecinos: 12 uplinks de switch (10 switches de acceso, con Guardias y Básculas duplicados) + `R1-INTERVLAN` + 3 servidores |
| 2 | `show vlan brief` en los 11 switches | las 7 VLANs + 999 donde corresponde |
| 3 | `show interfaces trunk` en el core | `Gi0/2` con las 7 VLANs |
| 4 | `show ip interface brief` en el router | `Gi0/0` unassigned + 7 subinterfaz up |
| 5 | `show ip interface brief` en el core | sólo `Vlan99` con `10.10.99.2` |
| 6 | `ping 10.10.1x.1` desde una PC | los 7 gateways responden |
| 7 | `show ip dhcp binding` en el router | una entrada por equipo |
| 8 | `show interfaces description \| include PM-` en los 10 switches | 135 líneas |
| 9 | `show spanning-tree` en los 4 switches con respaldo | 4 alternate, uno cada uno |
| 10 | `show spanning-tree inconsistentports` en los 11 | sin salida |
| 11 | corte del `D-05` | el ping se recupera en 2 a 6 s |
| 12 | corte del `D-08` | el ping se recupera en 2 a 6 s |
| 13 | desconexión del `SW-ADM-A` | Administración sigue funcionando |
| 14 | `ping 192.168.101.10` desde una PC | responde |
| 15 | `telnet 10.10.99.2` | entra al core sin contraseña |

Guardá el proyecto como `PapelMisionero_AE2.pkt` y dejá las capturas en una carpeta
`capturas/` con el nombre del paso, que es como se entienden después.
