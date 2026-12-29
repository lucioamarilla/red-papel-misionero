# 07 — Redundancia física, STP y RSTP (consigna 2)

> «Prever enlaces redundantes para tolerancia a fallos. Tanto físicos como con la
> implementación del protocolo STP y RSTP.»

La consigna pide tres cosas distintas y conviene no mezclarlas al hablar:

1. **Redundancia física:** que exista un segundo camino, por un conducto que no se rompa
   junto con el primero.
2. **Un protocolo de bloqueo:** que ese segundo camino no provoque un bucle de capa 2. Eso es
   STP (802.1D) y su versión rápida, RSTP (802.1w).
3. **Que el cambio sea automático:** que cuando se corte el camino principal, el de respaldo
   pase a retransmitir sin que haya que ir a la sala a tocar un cable.

Este documento cubre las tres.

---

## 1. Los cuatro enlaces de respaldo

En AE1 había **un** enlace redundante: el de Guardias de Seguridad, con el ducto D-06 como
traza separada del D-05. AE2 suma tres, y con eso la red deja de ser una estrella extendida
pura y pasa a tener dos anillos y dos pares de enlaces paralelos.

| # | Etiqueta | Enlace | Tipo | Traza | Origen |
|---|---|---|---|---|---|
| 1 | `D-06` | `SW-GUARD Gi0/2` ↔ `SW-CORE-MDF Fa0/6` | fibra OS2 12 hilos, **80 m** | separada del D-05 | AE1 |
| 2 | `D-09` | `SW-BASCU Gi0/2` ↔ `SW-CORE-MDF Fa0/15` | fibra OS2 12 hilos, **165 m** | separada del D-08 | **AE2** |
| 3 | `NF-03` | `SW-ADM-B Gi0/2` ↔ `SW-CORE-MDF Fa0/13` | cobre UTP Cat6A, in-rack | anillo 1 del MDF | **AE2** |
| 4 | `NF-04` | `SW-PROD-B Gi0/2` ↔ `SW-CORE-MDF Fa0/14` | cobre UTP Cat6A, in-rack | anillo 2 del MDF | **AE2** |

### Por qué estos cuatro y no otros

La lógica de diseño es: **un enlace redundante por cada tipo de riesgo real**.

| Edificio | Enlace de campo | Riesgo del tendido | ¿Doble uplink? |
|---|---|---|---|
| Guardias de Seguridad | D-05 / D-06 (236 m / 80 m) | dos trazas: la zanja principal y una traza corta por el lado opuesto | sí, ya en AE1 |
| Básculas | D-08 / D-09 (165 m / 165 m) | zanja que cruza el playón de maniobras de camiones | **sí, nuevo en AE2** |
| Recepción | D-07 (176 m) | comparte traza con Básculas | no: comparten el mismo riesgo, un backbone doble no aporta |
| Acopio | D-02 (242 m) | zanja principal del predio | no: es un backbone simple, falla el IDF completo |
| Producción | D-01 (245 m) | EMI de motores y variadores | no: el medio ya es fibra inmune |
| Control de Calidad | D-03 (111 m) | — | no |
| Empaque | D-04 (117 m) | — | no |
| Administración | in-rack | ninguno: está en el mismo rack que el core | **sí, anillo con `SW-ADM-B`** |
| Producción (banco B) | in-rack | ninguno: mismo rack | **sí, anillo con `SW-PROD-B`** |

Básculas es el mejor candidato para un backbone doble por una razón concreta: es el único
edificio cuya zanja **cruza el playón de maniobras de camiones**, que es donde se produces el
daño mecánico. Un solo cable de fibra que pasa por abajo de un montacargas es un punto
único de falla.

Los anillos `NF-03` y `NF-04` no agregan riesgo de tendido (van dentro del rack 42U, a menos
de un metro del switch al core), pero sí **redundancia de equipo**: si el `SW-ADM-A` se
requema, el banco B de Administración sigue conectados al core por su propio cable. Y son
también la forma más barata de tener un segundo camino: no suman ni un metro de fibra de
campo, ni un solo ítem de la planilla de materiales.

### Los dos anillos, en ascii

```
                          ┌──────────────────────────┐
   ANILLO 1 (Administración)                          │
   ┌──────────┐ Gi0/1  ┌────────────┐ Gi0/2  ┌──────────┐
   │ SW-CORE  │◄───────►│  SW-ADM-A  │◄───────►│ SW-ADM-B │
   │   MDF    │         └────────────┘         └────┬─────┘
   │          │ Gi0/2                               │ Gi0/2
   │  (Gi0/1 ─┼────────── anillo cerrado ──────────┘ Fa0/13
   │   Fa0/13)│
   └──────────┘                          el corte está en este punto

   ANILLO 2 (Producción)
   ┌──────────┐ Fa0/2  ┌────────────┐ Gi0/2  ┌──────────┐
   │ SW-CORE  │◄───────►│ SW-PROD-A  │◄───────►│ SW-PROD-B │
   │   MDF    │         └────────────┘         └────┬─────┘
   │          │                                      │ Gi0/2
   │          │◄───────── anillo cerrado ───────────┘ Fa0/14
   └──────────┘
```

Y los dos pares de enlaces paralelos, que no son anillos sino dos cables entre el mismo par
de equipos:

```
   PAR 1 (Guardias)                      PAR 2 (Básculas)
   SW-CORE Fa0/5 ◄── D-05 236m ──► Gi0/1 SW-GUARD     SW-CORE Fa0/8 ◄── D-08 165m ──► Gi0/1 SW-BASCU
   SW-CORE Fa0/6 ◄── D-06  80m ──► Gi0/2 (respaldo)    SW-CORE Fa0/15 ◄── D-09 165m ──► Gi0/2 (respaldo)
```

---

## 2. La raíz y los costos

### La raíz es el core

```
   spanning-tree vlan 10-99 priority 4096        ! en SW-CORE-MDF
```

Con prioridad 4096 en las 7 VLANs, el core es la raíz del árbol. La consecuencia práctica es
que **ningún uplink de los IDF puede ser alternate por culpa del camino**: todos llegan
directamente a la raíz, así que todos son root port. Los únicos alternate son los enlaces de
respaldo, que están bloqueados a propósito.

Si la raíz fuera un IDF, el tráfico entre dos IDF diferentes tendría que subir hasta ese IDF y
volver a bajar, y con 40 m de latencia entre AECIO y Empaque, más el consumo de ancho de banda
de los enlaces de campo. Poner la raíz donde está el concentrador de todo el tráfico evita eso.

### El costo de los enlaces de respaldo

```
   spanning-tree cost 40000                        ! en los DOS extremos de los 4 enlaces
```

El costo por defecto de un enlace de 1 Gb es **20000**. El de respaldo se pone en **40000**,
el doble, y por un motivo que conviene explicar en la defensa:

> Si los dos enlaces del par tuvieran el mismo costo, STP elige entre ellos por un desempate
> que depende del **ID de bridge** y del **ID de puerto** de los switches vecinos. Eso funciona,
> pero el resultado no es predecible a simple vista: depende de las direcciones MAC de los
> equipos, que cambian si se cambia el modelo de switch. Con costos distintos, la elección es
> determinística y se puede afirmar en la mesa de examen que el enlace nuevo es exactamente el
> que queda bloqueado, sin lugar a discusión.

Y el costo va en **los dos extremos** (el del switch de acceso y el del core) por la misma
razón: si el STP se recalcula desde cualquiera de los dos lados, el resultado tiene que ser el
mismo.

### Tabla de roles esperados

| Switch | Puerto | Extremo | Rol esperado en RSTP | Motivo |
|---|---|---|---|---|
| `SW-CORE-MDF` | `Gi0/1` | `SW-ADM-A Gi0/1` | designated forwarding | es la raíz |
| `SW-CORE-MDF` | `Fa0/13` | `SW-ADM-B Gi0/2` | designated forwarding | es la raíz (el otro extremo está bloqueado) |
| `SW-CORE-MDF` | `Fa0/14` | `SW-PROD-B Gi0/2` | designated forwarding | ídem |
| `SW-CORE-MDF` | `Fa0/15` | `SW-BASCU Gi0/2` | designated forwarding | ídem |
| `SW-CORE-MDF` | `Fa0/6` | `SW-GUARD Gi0/2` | designated forwarding | ídem |
| `SW-ADM-A` | `Gi0/1` | core `Gi0/1` | **root port** | camino más corto a la raíz |
| `SW-ADM-B` | `Gi0/1` | `SW-ADM-A Gi0/2` | **root port** | vía ADM-A: costo 40000 contra 80000 del directo |
| `SW-ADM-B` | `Gi0/2` | core `Fa0/13` | **alternate / blocking** | costo 40000 en su extremo |
| `SW-PROD-A` | `Gi0/1` | core `Fa0/2` | **root port** | camino más corto |
| `SW-PROD-B` | `Gi0/1` | `SW-PROD-A Gi0/2` | **root port** | vía PROD-A |
| `SW-PROD-B` | `Gi0/2` | core `Fa0/14` | **alternate / blocking** | costo 40000 |
| `SW-GUARD` | `Gi0/1` | core `Fa0/5` | **root port** | camino más corto |
| `SW-GUARD` | `Gi0/2` | core `Fa0/6` | **alternate / blocking** | costo 40000 |
| `SW-BASCU` | `Gi0/1` | core `Fa0/8` | **root port** | camino más corto |
| `SW-BASCU` | `Gi0/2` | core `Fa0/15` | **alternate / blocking** | costo 40000 |
| los otros 5 IDF | `Gi0/1` | su puerto del core | **root port** | un solo camino |
| los 135 puertos de acceso | `Fa0/x` | equipo final | **edge / portfast** | `portfast` + `bpduguard` |

Los 135 puertos de acceso están en modo `portfast`, así que pasan a forwarding en
**inmediato**, sin esperar los timers de STP. Sin eso, cada PC tardaría 30 segundos en
conectar después de un reinicio del switch: es la razón por la que `portfast` existe, y la
razón por la que va acompañado de `bpduguard` (si alguien enchufa un switch donde va una PC, el
puerto se bloquea en vez de arrastrar a toda la red).

---

## 3. STP contra RSTP: la demostración

La consigna pide los dos protocolos. En producción corre **RSTP**, que es la versión
acelerada de STP: mismo algoritmo, mismos BPDU, pero con temporizadores que no dependen del
número de saltos.

### Los dos modos

| | STP (802.1D) | RSTP (802.1w) |
|---|---|---|
| Modo en Cisco | `spanning-tree mode pvst` | `spanning-tree mode rapid-pvst` |
| Temporizador por defecto | Max Age 20 s, Hello 2 s, **Forward Delay 15 s** | sin forward delay: hay handshake |
| Convergencia con enlace de 1 Gb | **30 a 50 s** (2 × forward delay, y hay que esperar el Max Age) | **2 a 6 s**, y con los BPDU de propuesta/acuerdo, del orden de 1 a 3 s en un enlace |
| Qué bloquea | con RSTP, nada: el puerto bloqueado no envía BPDU, así que no waste tiempo | — |
| Topología modificada | el puerto alternate no anuncia cambio hasta que expira Max Age | el switch manda un BPDU de superioridad en el instante en que cambia el rol del puerto |

En AE2 los **11 switches** (el core más los 10 de acceso) corren `spanning-tree mode
rapid-pvst`, y con `portfast` en los puertos de acceso la convergencia real de la red es
prácticamente inmediata.

### La medición, paso a paso

Esta es la prueba que hay que hacer delante del profesor, y hay que **cronometrarla**: la
diferencia entre 30 s y 3 s se ve, no se explica.

**Preparación.** En `SW-GUARD`, `SW-CORE-MDF` y `R1-INTERVLAN` dejá un ping continuo hacia un
equipo de otro edificio (por ejemplo `PC-BASCU-01`, que está en otra VLAN y pasa por el
router), y en otra terminal un `ping` con marca de tiempo:

```
   SW-GUARD> ping 10.10.11.101 repeat 100
   ! (10.10.11.101 = PC-BASCU-01, VLAN 11)
```

**Prueba A — RSTP (802.1w), el estado normal.**

1. `SW-GUARD(config)# spanning-tree mode rapid-pvst`
2. Con la red estable, `SW-GUARD# show spanning-tree vlan 11` → anotá que `Gi0/2` está en
   `Altn Blk` y `Gi0/1` en `Root/Desg/Fwd`.
3. Cortá el enlace principal: en Packet Tracer, clic derecho sobre el cable `D-05` y **Delete**.
   Si se está haciendo en cableado, sacá el patch cord del ODF del core.
4. El ping se interrumpe y vuelve. **Anotá los segundos que tarda.**
5. `SW-GUARD# show spanning-tree vlan 11` → ahora `Gi0/2` pasó a `Root/Desg/Fwd` y el
   otro alternate.
6. Volvé a conectar el `D-05` y verificá que el `Gi0/2` vuelve a bloquearse solo.

**Prueba B — STP (802.1D), el modo clásico.**

1. En `SW-GUARD` y en `SW-CORE-MDF`: `spanning-tree mode pvst`
2. Esperá a que la red se estabilice (esta vez tarda: contá también este tiempo, es el
   tiempo de convergencia **inicial** de STP).
3. Repetí los pasos 3 a 5 de la prueba A. **Anotá los segundos.**
4. Volvé a `spanning-tree mode rapid-pvst` en los dos equipos.

**Lo que hay que ver, y cómo se anota:**

| Medición | RSTP (esperado) | STP (esperado) |
|---|---|---|
| Convergencia al cortar D-05 | 2 a 6 s | 30 a 50 s |
| Bloqueo de `Gi0/2` al volver D-05 | 2 a 6 s | 30 a 50 s |
| Paquetes perdidos en el corte | pocos | decenas |
| `show spanning-tree` durante el bloqueo | el puerto alterno **no envía** BPDU | el puerto alterno **sigue enviando** BPDU con costo alto |

Esa última fila es la más fácil de demostrar y la más convincente: en STP clásico el puerto
bloqueado sigue emitiendo BPDU porque el estándar no contempla «puertos mudos», y en RSTP no.
Se ve en `show spanning-tree` mirando el contador de BPDU recibidos, o directamente en la
configuración por VLAN con `show spanning-tree vlan 11 detail`.

### Cómo se documenta en el informe

Una tabla por cada VLAN relevante, con la hora y el segundo exacto del corte y de la
recuperación, y las dos salidas de `show spanning-tree` (antes y después). Si además se
muestra la terminal con el ping durante el corte, se ve el hueco en el propio log: no hace
falta explicar nada.

---

## 4. Qué pasa cuando se corta cada enlace

| Se corta | Consecuencia inmediata | Convergencia | Servicio afectado |
|---|---|---|---|
| `D-05` (Guardias, principal) | RSTP desbloquea `Gi0/2` y pasa por `D-06` (80 m) | 2 a 6 s (RSTP) | **cero**: los puestos de Guardias siguen trabajando |
| `D-06` (Guardias, respaldo) | nada cambia: el enlace ya estaba bloqueado | 0 s | ninguno |
| `D-08` (Básculas, principal) | RSTP desbloquea `Gi0/2` y pasa por `D-09` | 2 a 6 s | **cero** |
| `D-09` (Básculas, respaldo) | nada cambia | 0 s | ninguno |
| `Fa0/13` (anillo de Administración) | nada cambia: ya estaba bloqueado | 0 s | ninguno |
| `Fa0/14` (anillo de Producción) | nada cambia | 0 s | ninguno |
| `Gi0/1` (core ↔ SW-ADM-A) | RSTP desbloquea `SW-ADM-B Gi0/2` hacia `Fa0/13` | 2 a 6 s | **cero**: Administración y Producción siguen |
| `Gi0/1` (core ↔ `R1-INTERVLAN`) | **sin redundancia**: cae el ruteo inter-VLAN | — | toda la interconexión entre VLANs |

El último caso es el límite del diseño, y conviene decirlo con todas las letras. El enlace del
core al router **no tiene respaldo**, por dos razones:

- El router tiene 3 puertos gigabit y los dos libres (en `R1-INTERVLAN`) y ninguno en el core
  que libre de verdad (`Fa0/9` sí, pero está en el mismo rack, y un cable dentro del mismo
  rack no es un riesgo de tendido).
- Un segundo enlace **sí** se puede agregar (`SW-CORE-MDF Fa0/9` ↔ `R1-INTERVLAN Gi0/2`, que
  están libres), y STP lo bloquearía automáticamente. Lo que **no** se puede es garantizar que
  los dos Extreme switches no fallen a la vez, y eso no lo resuelve ni HSRP ni VRRP: hace falta
  un segundo router, que excede el alcance de la consigna.

Está anotado en la configuración del core como puerto reservado, con el motivo.

---

## 5. El otro bloque de redundancia: la salida a Internet

Además de los cuatro enlaces de inside, el Centro de Cómputo tiene **doble acometida de
carrier** con dos rutas físicamente separadas (de AE1, sin cambios en AE2):

| Enlace | Carrier | Red | Distancia administrativa |
|---|---|---|---|
| `R1-EDGE Gi0/1` | `ISP-A` | 203.0.113.0/29 | 1 (principal) |
| `R1-EDGE Gi0/2` | `ISP-B` | 198.51.100.0/29 | 20 (respaldo) |

Las dos rutas por defecto se escriben con `ip route 0.0.0.0 0.0.0.0 <salto>` y, para la de
respaldo, con la distancia administrativa 20. Si el carrier principal deja de responder, el
router pasa al segundo sin que nadie intervenga, y como el NAT de salida está declarado sobre
las dos interfaces, la salida sigue funcionando.

Es un caso distinto al de STP: acá no hay protocolo de árbol, hay dos rutas por defecto y la
que tiene menor distancia administrativa gana. Vale la pena mencionarlo porque muestra que la
red tiene dos mecanismos de failover distintos y con propósitos distintos: STP para los bucles
de capa 2, y distancia administrativa para el camino de salida.

---

## 6. Verificación

Tres comandos, en este orden. Los tres tienen que dar exactamente lo que dice abajo; si algo
difiere, hay un error de configuración y hay que volver a la sección 2.

**1. Que existe el bloqueo (el alternate).**

```
   SW-GUARD# show spanning-tree vlan 11
   !
   Interface        Role Sts Cost      Prio.Nbr Type
   ---------------- ---- --- --------- -------- --------------------------------
   Gi0/1            Root FWD 20000     128.8    P2p Shared
   Gi0/2            Altn BLK 40000     128.8    P2p Shared
   Fa0/1            Desg FWD 20000     128.8    P2p Edge
   Fa0/2            Desg FWD 20000     128.8    P2p Edge
   ...
```

Lo importante: `Gi0/2` en `Altn BLK` con costo 40000, y los puertos de acceso en
`P2p Edge` (que es como muestra el `portfast`).

**2. Que la raíz es el core.**

```
   SW-ADM-B# show spanning-tree vlan 10 | include Root ID|This bridge
   Root ID    Priority    4096         <- la raíz tiene prioridad 4096: es el core
   This bridge is the root
   ! en cualquier switch de acceso tiene que aparecer "is not the root"
```

**3. Que no hay ports inconsistentes.** Este es el comando que hay que correr siempre, porque
un puerto en `BKN` (broken) significa que los BPDU se están descartando, y el síntoma es
exactamente el que más cuesta diagnosticar: dos máquinas de la misma VLAN que no se ven entre
sí aunque tengan todo en su sitio.

```
   SW-CORE-MDF# show spanning-tree inconsistentports
   ! Esperado: sin salida. Cualquier línea acá es un error.
```

**4. Que la topología es la que se diseñó.**

```
   SW-CORE-MDF# show spanning-tree | include Fa0/13|Fa0/14|Fa0/15|Fa0/6|Gi0/2
   Fa0/6    Desg FWD 40000  128.8   P2p Shared
   Fa0/13   Desg FWD 40000  128.8   P2p Shared
   Fa0/14   Desg FWD 40000  128.8   P2p Shared
   Fa0/15   Desg FWD 40000  128.8   P2p Shared
   Gi0/2    Desg FWD 20000  128.8   P2p Shared
```

En el core los cuatro enlaces de respaldo aparecen como `Desg FWD`: es normal y no es un
error. El core es la raíz, y la raíz siempre pone sus puertos en «designated»; el que está
bloqueado es el extremo del otro lado. Bloquear de los dos lados a la vez rompería el
enlace, y STP nunca lo hace.

---

## 7. Sobre el medio físico del enlace de respaldo

Los cuatro enlaces de respaldo están modelados en Packet Tracer con **cobre**, igual que el
resto del backbone, por una limitación de la herramienta: Packet Tracer sólo permite instalar
uno o dos módulos SFP de fibra por switch, y con 9 enlaces saliendo del core es imposible
representarlos en fibra. La `description` de **cada interfaz de los dos extremos** declara el
ducto, la longitud y el medio real instalado (`BACKBONE D-09 -> SW-BASCU (165 m) - fibra OS2
12 hilos en ducto HDPE`), y `01_CABLEADO_AE2.csv` tiene dos columnas: `medio_en_packet_tracer` y
`medio_real_instalado`.

Para **ver** la fibra en Packet Tracer hay que cambiar de modelo de switch, porque el
`3560-24PS` del diseño *no admite módulos agregables*. Los dos caminos verificados, con los
nombres exactos que aparecen en la paleta:

| Camino | Modelo | Módulo | Puerto resultante |
|---|---|---|---|
| **recomendado** | `3650-24PS` | `GLC-LH-SMD` (SFP 1000BASE-LX/LH, óptico) | `GigabitEthernet1/0/1` |
| alterno | `Switch-PT` | `PT-SWITCH-NM-1FGE` (o `-1FFE` a FastEthernet) | `GigabitEthernet0/1` |

Se agrega el módulo desde *Physical → Modules* y después se usa un cable **Fiber** entre los
dos extremos. Ojo: el `3650-24PS` numera sus uplinks con el formato `GigabitEthernet1/0/1`, así
que hay que adaptar los archivos de configuración (sección 5 de `14_ADAPTADOR_PT9.md`).

Los dos enlaces de Guardias (`D-05` y `D-06`) son los más claros para la demostración: se ve
que son dos cables distintos y que los dos van por trazas distintas.
