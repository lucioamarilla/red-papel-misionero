# 09 — Guía de armado de AE2 en Cisco Packet Tracer

La secuencia completa para montar la topología, con la verificación obligatoria de cada paso.

**Estructura en 10 fases.** El orden importa: se arma el MDF, después el router, después el
core, y recién después los switches de acceso. Al revés se pierde tiempo, porque hasta que el
`R1-INTERVLAN` no está configurado ninguna VLAN tiene gateway y no se puede probar nada.

> **Tiempo estimado: 3 h 15**, más 45 min de etiquetado y 60 min de pruebas. Si ya tenés la
> topología de AE1 armada, Phase 0 a 2 se reduce a 30 min: sólo agregás el router, los tres
> uplinks de respaldo y cambiás dos configuraciones.

| Fase | Qué se hace | Verificación |
|---|---|---|
| 0 | Preparación del proyecto | versión y nombre del archivo |
| 1 | MDF: core, bancos, servidores, router, firewall, borde | los 9 equipos del rack se ven por CDP |
| 2 | Los 8 IDF y el backbone, con los 3 uplinks de respaldo | 9 enlaces de campo + 3 in-rack nuevos |
| 3 | **`R1-INTERVLAN` (consigna 6)** | 7 subinterfaz up, los 7 gateways responden |
| 4 | `SW-CORE-MDF` como L2 puro | sin `ip routing`, sólo la SVI de gestión |
| 5 | Un switch de acceso piloto, después los otros 9 | 135 puertos con la VLAN correcta |
| 6 | Firewall, router de borde y carriers | salida a Internet |
| 7 | Los 135 equipos finales | 135 IP asignadas |
| 8 | Etiquetado (consigna 3) | 135 stickers en los dos extremos |
| 9 | Pruebas de las 6 consignas | `08_PLAN_PRUEBAS_AE2.md` completo |
| 10 | Guardar y documentar | capturas y anexos |

---

## Fase 0 — Preparación

### Paso 0.1 — Crear el proyecto

**New**, nombre `PapelMisionero_AE2.pkt`, ubicación vacía.

Si venís de AE1: **File → Open** el `.pkt` de AE1 y **Save As** `PapelMisionero_AE2.pkt`.
Todo lo de AE1 queda y se le agrega lo de AE2.

### Paso 0.2 — Anotar los nombres de puerto de tu versión

Antes de esto, leé `14_ADAPTADOR_PT9.md` §3: son dos minutos con `show ip interface brief` en
un switch y un router de prueba, y es el paso que evita el único error que rompe el kit.

Cada configuración trae un aviso sobre el nombre de las interfaces. Antes de pegar nada,
anotá qué nombres muestra **tu** Packet Tracer, porque si tu versión rotula distinto hay que
reemplazar el prefijo en bloque dentro de los archivos.

| Equipo | Nombre esperado | Si tu versión muestra |
|---|---|---|
| switches | `Fa0/x` y `Gi0/x` | `F0/x` y `G0/x` |
| routers | `Gi0/0`, `Gi0/1`, `Gi0/2` | `GigabitEthernet0/0` (abreviado igual) |
| ASA | `Gig0/0`, `Gig0/1` | `Port 1`, `Port 2` |

El IOS acepta las dos formas (`Gi0/0` y `GigabitEthernet0/0` son la misma interfaz), así que
en los routers y en el firewall no hay nada que cambiar. Sólo hay que tocar los archivos si tu
versión **no expone** los puertos que usamos.

### Paso 0.3 — Verificar los puertos libres del core

En `SW-CORE-MDF` (modelo `Cisco 3560-24PS`):

```
   show ip interface brief
   show interfaces status
```

**Esperado:** `Gi0/1` y `Gi0/2` disponibles, `Fa0/1` a `Fa0/24` disponibles, nada conectado.
Anotá qué número de puerto es el último que aparece en `Fa0/x`: si tu modelo tiene menos de 24,
el reparto de uplinks hay que recalcularlo según la tabla del Apéndice A.

---

## Fase 1 — Centro de Cómputo (MDF)

Son 9 equipos en el rack 42U. En Packet Tracer no hace falta que se vean juntos, pero
colocarlos juntos hace más fácil el diagrama final.

### Paso 1.1 — Colocar y renombrar el switch core

1. *Switch → Switches → 2960 / 3560*, elegí **`Cisco 3560-24PS`**.
2. Arrastralo al centro-derecha de la pantalla.
3. Clic derecho → **Display Name** → `SW-CORE-MDF`.

### Paso 1.2 — Colocar los cuatro switches de Administración y Producción

Cuatro `Cisco 3560-24PS`, con estos nombres exactos:

| Nombre en PT | Building | Puertos que va a tener |
|---|---|---|
| `SW-ADM-A` | Administración, banco 1 | 24 |
| `SW-ADM-B` | Administración, banco 2 | 24 |
| `SW-PROD-A` | Producción, banco 1 | 13 |
| `SW-PROD-B` | Producción, banco 2 | 13 |

Colocá `SW-ADM-A` y `SW-ADM-B` uno al lado del otro (son el mismo edificio), y lo mismo con
`SW-PROD-A` y `SW-PROD-B`.

### Paso 1.3 — Colocar los dos servidores y el Call Agent

| Nombre en PT | Modelo | Patch de red | Conectar en |
|---|---|---|---|
| `SRV-ARCHIVOS` | Server-PT | FastEthernet0 | `SW-CORE-MDF Fa0/10` |
| `SRV-CORREO` | Server-PT | FastEthernet0 | `SW-CORE-MDF Fa0/11` |
| `CALL-AGENT` | End Devices → Call Agent | FastEthernet0 | `SW-CORE-MDF Fa0/12` |

**Verificación:** no hay nada todavía, pero anotá los tres nombres, que aparecen en
`show cdp neighbors` más adelante.

### Paso 1.4 — Colocar el `R1-INTERVLAN` (el nuevo de AE2)

1. *Router → 2900*, elegí **`Cisco 2911`**.
2. Display Name → **`R1-INTERVLAN`**.
3. Colocalo a la izquierda del core, entre el firewall y el core.

**Éste es el equipo de la consigna 6.** Si lo saltás, ninguna VLAN tiene gateway y nada más de
este documento funciona.

### Paso 1.5 — Colocar el firewall y el router de borde

| Nombre en PT | Modelo | Dónde va |
|---|---|---|
| `ASA5505` | Security → Firewall → Cisco ASA 5505 | a la izquierda del `R1-INTERVLAN` |
| `R1-EDGE` | Router 2911 | a la izquierda del firewall |

### Paso 1.6 — Cablear el MDF

Son 9 conexiones. **Seguí las filas `NF-*` de `01_CABLEADO_AE2.csv`**; el resumen es:

| Cable | Desde | Hasta | Modo |
|---|---|---|---|
| `NF-00` | `SW-ADM-A Gi0/1` | `SW-CORE-MDF Gi0/1` | copper straight-through |
| `NF-00B1` | `SW-ADM-A Gi0/2` | `SW-ADM-B Gi0/1` | copper straight-through |
| `NF-01` | **`SW-CORE-MDF Gi0/2`** | **`R1-INTERVLAN Gi0/0`** | copper straight-through |
| `NF-01B` | **`R1-INTERVLAN Gi0/1`** | **`ASA5505 Gig0/1` (Port 2)** | copper straight-through |
| `NF-02` | `ASA5505 Gig0/0` (Port 1) | `R1-EDGE Gi0/0` | copper straight-through |
| `NF-00B2` | `SW-PROD-A Gi0/2` | `SW-PROD-B Gi0/1` | copper straight-through |
| `NF-SRV-ARCHIVOS` | `SW-CORE-MDF Fa0/10` | `SRV-ARCHIVOS Fa0` | copper straight-through |
| `NF-SRV-CORREO` | `SW-CORE-MDF Fa0/11` | `SRV-CORREO Fa0` | copper straight-through |
| `NF-CALL-AGENT` | `SW-CORE-MDF Fa0/12` | `CALL-AGENT Fa0` | copper straight-through |

Tres avisos de esta tabla, que son las trampas de AE2:

- **`NF-01` va a `Gi0/2` del core, no a `Fa0/9`.** En AE1 el firewall estaba en `Fa0/9`; en AE2
  ese puerto queda libre y el del router es `Gi0/2`.
- **El firewall `Gig0/1` es el que va al router**, no al core. Su `outside` (`Gig0/0`) sigue yendo
  al `R1-EDGE`, igual que en AE1.
- **Falta el enlace a `SW-ADM-A` desde el otro lado**: el core todavía no está conectado a
  `SW-PROD-A` ni a `SW-PROD-B`. Eso es la Fase 2.

**Verificación (obligatoria antes de seguir):**

```
   SW-CORE-MDF# show cdp neighbors
```

**Esperado:** `SW-ADM-A`, `R1-INTERVLAN`, `SRV-ARCHIVOS`, `SRV-CORREO`, `CALL-AGENT`. Cinco
vecinos. Si falta `R1-INTERVLAN`, el cable del router está mal.

### Paso 1.7 — Colocar los dos carriers

| Nombre en PT | Modelo | Patch de red |
|---|---|---|
| `ISP-A` | Router-PT | FastEthernet0 |
| `ISP-B` | Router-PT | FastEthernet0 |

Y sus hosts de prueba: `PC-ISP-A` y `PC-ISP-B` (PC-PT).

Cables: `R1-EDGE Gi0/1` ↔ `ISP-A Fa0/0`, `R1-EDGE Gi0/2` ↔ `ISP-B Fa0/0`,
`ISP-A Fa0/1` ↔ `PC-ISP-A`, `ISP-B Fa0/1` ↔ `PC-ISP-B`.

---

## Fase 2 — Los 8 IDF y el backbone

### Paso 2.1 — Colocar y renombrar los 8 IDF

Seis `Cisco 3560-24PS`, uno por edificio, más los dos que ya están del MDF:

| Nombre en PT | Edificio | Puertos | Patch de red |
|---|---|---|---|
| `SW-ACPIO` | Acopio | 15 | `Gi0/1` |
| `SW-PROD-A` | Producción (ya colocado) | 13 | `Gi0/1` y `Gi0/2` |
| `SW-PROD-B` | Producción banco 2 (ya colocado) | 13 | `Gi0/1` y `Gi0/2` |
| `SW-CALID` | Control de Calidad | 13 | `Gi0/1` |
| `SW-EMPAQ` | Empaque | 13 | `Gi0/1` |
| `SW-GUARD` | Guardias de Seguridad | 7 | `Gi0/1` y `Gi0/2` |
| `SW-RECEP` | Recepción y Control de Camiones | 9 | `Gi0/1` |
| `SW-BASCU` | Básculas | 4 | `Gi0/1` y `Gi0/2` |

Colocalos en una columna a la derecha del MDF, uno por fila. El orden vertical es el del
diagrama, y no importa para nada más.

### Paso 2.2 — Cablear el backbone de campo

**9 conexiones de fibra, todas desde el core.** Es la lista del Apéndice A; los tres
marcados como *nuevos de AE2* son los que hay que verificar con más cuidado.

| Cable | IDF (puerto) | Core (puerto) | Ducto | Longitud | Nuevo |
|---|---|---|---|---|---|
| `D-02` | `SW-ACPIO Gi0/1` | `Fa0/1` | D-02 | 242 m | AE1 |
| `D-01` | `SW-PROD-A Gi0/1` | `Fa0/2` | D-01 | 245 m | AE1 |
| `D-03` | `SW-CALID Gi0/1` | `Fa0/3` | D-03 | 111 m | AE1 |
| `D-04` | `SW-EMPAQ Gi0/1` | `Fa0/4` | D-04 | 117 m | AE1 |
| `D-05` | `SW-GUARD Gi0/1` | `Fa0/5` | D-05 | 236 m | AE1 |
| `D-06-R` | `SW-GUARD Gi0/2` | `Fa0/6` | D-06 | 80 m | AE1 |
| `D-07` | `SW-RECEP Gi0/1` | `Fa0/7` | D-07 | 176 m | AE1 |
| `D-08` | `SW-BASCU Gi0/1` | `Fa0/8` | D-08 | 165 m | AE1 |
| **`D-09-R`** | **`SW-BASCU Gi0/2`** | **`Fa0/15`** | **D-09** | **165 m** | **AE2** |

En Packet Tracer se conectan con **cobre directo** (la limitación de los módulos SFP está
explicada en `07_STP_RSTP.md`, sección 7). La fibra real se declara en las `description`.

### Paso 2.3 — Cablear los uplinks in-rack

**4 conexiones**, todas dentro del rack 42U. Las dos primeras son de AE1:

| Cable | Desde | Hasta | Nuevo |
|---|---|---|---|
| `NF-00` | `SW-ADM-A Gi0/1` | `SW-CORE-MDF Gi0/1` | AE1 |
| `NF-00B1` | `SW-ADM-A Gi0/2` | `SW-ADM-B Gi0/1` | AE1 |
| **`NF-03`** | **`SW-ADM-B Gi0/2`** | **`SW-CORE-MDF Fa0/13`** | **AE2** |
| **`NF-04`** | **`SW-PROD-B Gi0/2`** | **`SW-CORE-MDF Fa0/14`** | **AE2** |

Estos cuatro son los que **crean los anillos**. Si se olvida `NF-03` o `NF-04`, la red sigue
funcionando pero no hay redundancia en Administración ni en Producción, y el paso 7 de las
pruebas no da lo esperado.

**Verificación (obligatoria):**

```
   SW-CORE-MDF# show cdp neighbors
```

**Esperado: 13 vecinos.** Once switches (contando los pares de Guardias y Básculas por
separado) más el `R1-INTERVLAN`, más los 3 servidores. Contando en detalle:

```
   SW-ADM-A   SW-ADM-B   SW-ACPIO   SW-PROD-A  SW-PROD-B   SW-CALID
   SW-EMPAQ   SW-GUARD   SW-RECEP   SW-BASCU   R1-INTERVLAN
   SRV-ARCHIVOS  SRV-CORREO  CALL-AGENT
```

`SW-GUARD` y `SW-BASCU` aparecen **dos veces** cada uno, en puertos distintos: son los pares
redundantes. Si no aparecen duplicados, falta un cable de respaldo.

---

## Fase 3 — El router de interconexión (consigna 6)

**Es la fase más importante de AE2.** Se configura antes que el core y antes que los switches,
porque es el que le da vida a las VLANs.

### Paso 3.1 — Pegar la configuración del `R1-INTERVLAN`

1. Clic derecho en el router → **CLI**.
2. `enable` (pede `enable secret`: `PapelMisionero2026`).
3. `configure terminal`.
4. Pegá **desde la primera línea `enable secret` hasta `copy running-config startup-config`**.
   El bloque termina en `!`, así que si el pegado masivo falla, pegá bloque por bloque.

**Si tu Packet Tracer no acepta el pegado masivo**, la alternativa es escribir a mano sólo
estas líneas, que son las que hacen el trabajo:

```
   interface Gi0/0
    no ip address
    no shutdown
   interface Gi0/0.10
    encapsulation dot1Q 10
    ip address 10.10.10.1 255.255.255.0
    no shutdown
   interface Gi0/0.11
    encapsulation dot1Q 11
    ip address 10.10.11.1 255.255.255.0
    no shutdown
   interface Gi0/0.20
    encapsulation dot1Q 20
    ip address 10.10.20.1 255.255.255.0
    no shutdown
   interface Gi0/0.30
    encapsulation dot1Q 30
    ip address 10.10.30.1 255.255.255.0
    no shutdown
   interface Gi0/0.40
    encapsulation dot1Q 40
    ip address 10.10.40.1 255.255.255.0
    no shutdown
   interface Gi0/0.50
    encapsulation dot1Q 50
    ip address 10.10.50.1 255.255.255.0
    no shutdown
   interface Gi0/0.99
    encapsulation dot1Q 99
    ip address 10.10.99.1 255.255.255.0
    no shutdown
   interface Gi0/1
    ip address 172.16.0.1 255.255.255.252
    no shutdown
   ip route 0.0.0.0 0.0.0.0 172.16.1.1
```

Los 4 pools DHCP y la seguridad van después; se pueden pegar más tarde sin romper nada.

### Paso 3.2 — Verificar el router (no avances sin esto)

```
   R1-INTERVLAN# show ip interface brief
```

**Esperado:** `Gi0/0` con `unassigned` y `up/up`; las 7 subinterfaz con sus direcciones y
`up/up`; `Gi0/1` con `172.16.0.1` y `up/up`.

> **Si las subinterfaz aparecen `down` en lugar de `up`**, el problema **no** es del router: el
> core todavía no tiene cargadas las VLANs en el trunk `Gi0/2`, y una subinterfaz no sube si la
> VLAN no está permitida en el otro extremo. Es un error esperable en este punto de la guía, y
> se resuelve en la Fase 4. Anotá que es normal y seguí.

```
   R1-INTERVLAN# show ip route
```

**Esperado:** 9 rutas connected (las 7 VLANs + los dos `/30`) y `0.0.0.0/0 → 172.16.1.1`.
**Ninguna ruta estática a una VLAN**: si aparece, algo está mal.

---

## Fase 4 — El switch core como L2 puro

### Paso 4.1 — Pegar la configuración del core

Igual que en el router: `enable`, `configure terminal`, y pegar desde `enable secret` hasta
`copy running-config startup-config`.

**Lo que cambia respecto de AE1 y hay que comprobar que efectivamente se aplicó:**

| Línea | Tiene que estar | No tiene que estar |
|---|---|---|
| Ruteo | `no ip routing` | `ip routing` |
| SVI de datos | — | `interface Vlan10` … `interface Vlan50` |
| SVI de gestión | `interface Vlan99` con `10.10.99.2` | `10.10.99.1` |
| Default-gateway | `ip default-gateway 10.10.99.1` | — |
| DHCP | — | `ip dhcp pool ...` |
| Rutas estáticas | — | `ip route ...` |
| Trunk al router | `interface Gi0/2` con las 7 VLANs | — |
| Enlace al firewall | — | `interface Fa0/9` con el ASA |

### Paso 4.2 — Verificar el core

```
   SW-CORE-MDF# show ip interface brief
```

**Esperado: una sola línea de IP**, `Vlan99  10.10.99.2  up  up`. Si aparece algo más, quedó
configuración de AE1.

```
   SW-CORE-MDF# show interfaces trunk
```

**Esperado:** la línea de `Gi0/2` con `10,11,20,30,40,50,99`, más los 13 troncales de los IDF
y los 2 internos.

```
   SW-CORE-MDF# show spanning-tree vlan 10 | include This bridge
   This bridge is the root
```

**Esperado: es la raíz.** Y con `Gi0/2` ya permitiendo las 7 VLANs, las subinterfaz del router
`suben a up/up`: volvé al router y confirmá.

```
   R1-INTERVLAN# show ip interface brief | include Gi0/0.
```

**Esperado: las 7 subinterfaz ahora `up/up`.** Éste es el momento en que la consigna 6 queda
funcional: sin el trunk del core, el router no tiene VLANs y sin el router no hay gateway.

### Paso 4.3 — La primera prueba de ruteo inter-VLAN

Todavía no hay equipos finales, así que se prueba desde el propio router y desde un switch:

```
   R1-INTERVLAN# ping 10.10.10.1
   R1-INTERVLAN# ping 10.10.99.2
```

El segundo ping va al core. Si responde, hay un paquete que sale del router, sube por el trunk,
llega al core y vuelve por el mismo trunk: eso ya es router-on-a-stick funcionando.

```
   SW-CORE-MDF# ping 10.10.99.1
```

**Esperado: responde.** Si no, al core le falta el `ip default-gateway` (es el error más común
y está en la sección de troubleshooting del Apéndice C).

---

## Fase 5 — Los 10 switches de acceso

### Paso 5.1 — Configurar el switch piloto `SW-ACPIO`

Se configura **uno** y se verifica en detalle antes de tocar los otros nueve: si el piloto tiene
un error, nueve configuraciones quedan con el mismo error.

1. `enable` → `configure terminal`
2. Pegar `configs/SW-ACPIO.txt`
3. `end` → `write memory`

### Paso 5.2 — Verificar el piloto en detalle

```
   SW-ACPIO# show vlan brief
```

**Esperado:** las VLANs 11, 30, 40, 50, 99 y 999. **La 20 no debe aparecer** (Producción es el
único edificio con esa VLAN), y la 10 tampoco.

```
   SW-ACPIO# show interfaces trunk
```

**Esperado:** un solo trunk, el `Gi0/1` hacia el core, con `11,30,40,50,99`. La 999 **no** tiene
que estar en la lista de permitidas.

```
   SW-ACPIO# show interfaces status
```

**Esperado:** 15 puertos en `connected` (todavía sin equipo, `notconnect` es normal hasta que
cablees), y `Gi0/1` en `connected` con VLAN 11.

```
   SW-ACPIO# show interfaces description
```

**Esperado:** las descripciones arrancan con la etiqueta, por ejemplo
`[PM-ACO-1-001-D] Puesto 1 - datos - PC-ACPIO-01`. Esto ya es la consigna 3, y se repite en los
135 puertos.

```
   SW-ACPIO# show ip interface brief
```

**Esperado:** `Vlan99  10.10.99.23  up  down` antes de configurar el router, y `up  up` después.

```
   SW-ACPIO# ping 10.10.99.1
```

**Esperado: responde.** Es la prueba de que el `ip default-gateway` está bien puesto.

### Paso 5.3 — Configurar los otros 9

En este orden, y pegando el archivo correspondiente de `configs/`:

| # | Archivo | Puertos | Trunk |
|---|---|---|---|
| 1 | `SW-ADM-A.txt` | 24 | `10,30,40,50,99` |
| 2 | `SW-ADM-B.txt` | 24 | `10,30,40,50,99` |
| 3 | `SW-PROD-A.txt` | 13 | `11,20,30,40,50,99` |
| 4 | `SW-PROD-B.txt` | 13 | `11,20,30,40,50,99` |
| 5 | `SW-CALID.txt` | 13 | `11,30,40,50,99` |
| 6 | `SW-EMPAQ.txt` | 13 | `11,30,40,50,99` |
| 7 | `SW-RECEP.txt` | 9 | `11,30,40,50,99` |
| 8 | `SW-GUARD.txt` | 7 | `11,30,40,50,99` |
| 9 | `SW-BASCU.txt` | 4 | `11,30,40,50,99` |

`SW-ADM-B`, `SW-PROD-B`, `SW-GUARD` y `SW-BASCU` son los cuatro con enlace de respaldo: al
terminar de pegarlos, tienen que tener `spanning-tree cost 40000` en `Gi0/2`. Verificá eso en
cada uno antes de seguir.

### Paso 5.4 — Confirmar que los 10 se ven entre sí

```
   SW-ACPIO# show cdp neighbors
```

**Esperado:** `SW-CORE-MDF` y nada más: los switches no se ven directo entre sí, sino a través
del core, que es el diseño de estrella extendida.

```
   SW-CORE-MDF# show spanning-tree inconsistentports
```

**Esperado: sin salida.** Si hay alguna línea, hay un problema de cableado en el anillo o en un
par redundante: se arregla antes de seguir.

```
   SW-CORE-MDF# show spanning-tree | include Altn
```

**Esperado: 4 puertos en `Altn Blk`.** Ni 3 ni 5. Ese número es la prueba de que la
redundancia quedó como dice el diseño.

---

## Fase 6 — Firewall, router de borde y carriers

### Paso 6.1 — Configurar el `ASA5505`

1. Clic derecho → **CLI** → `enable` → `configure terminal`
2. Pegar `configs/ASA5505.txt` completo (el ASA no acepta `copy run start`; terminá con
   `write memory`)

**Lo único que hay que comprobar** es que el `inside` quedó en `172.16.0.2` y la ruta a la red
interna en `172.16.0.1`. Son los dos números que se invirtieron respecto de AE1.

### Paso 6.2 — Configurar `R1-EDGE` y los dos carriers

`configs/R1-EDGE.txt` y `configs/ISP-A.txt`, `configs/ISP-B.txt`. **Estos tres archivos no
cambian respecto de AE1**: se pegan y listo.

### Paso 6.3 — Probar el camino completo

Desde un router, que no necesita equipos finales:

```
   R1-INTERVLAN# ping 172.16.0.2
   R1-INTERVLAN# ping 172.16.1.1
   R1-INTERVLAN# ping 203.0.113.1
   R1-INTERVLAN# ping 192.168.101.10
```

**Esperado: los 4 responden.** El último es la prueba de que toda la cadena de borde sirve:
router → firewall → router de borde → carrier → host de Internet. Si el último falla, el
problema está en el firewall o en el `R1-EDGE`, no en AE2.

---

## Fase 7 — Los 135 equipos finales

### Paso 7.1 — Convenciones antes de empezar

- **Orden:** por switch, y dentro del switch por bloques: primero todas las PC, después los
  teléfonos, luego impresoras, cámaras y AP. Es el orden de `03_MAPA_PUERTOS_AE2.csv`.
- **Un equipo por puerto.** No hay dos equipos en un mismo puerto.
- **Nombre en Packet Tracer:** exactamente el de la columna `nombre_dispositivo_pt` del mapa.
- **Patch de red:** `FastEthernet0` para PC, teléfonos, impresoras y cámaras; para los AP,
  `Port0` (que es el puerto de red del AccessPoint-PT).

### Paso 7.2 — Cablear los 135 equipos

Desde `03_MAPA_PUERTOS_AE2.csv`, que ya trae el puerto exacto del switch para cada equipo. La
columna `etiqueta_roseta_periscopio` es el sticker que hay que pegar en el equipo (Fase 8).

| Edificio | Equipos | Patch de red |
|---|---|---|
| Administración (A + B) | 48 | FastEthernet0 |
| Producción (A + B) | 26 | FastEthernet0 |
| Acopio | 15 | FastEthernet0 |
| Control de Calidad | 13 | FastEthernet0 |
| Empaque | 13 | FastEthernet0 |
| Guardias | 7 | FastEthernet0 |
| Recepción | 9 | FastEthernet0 |
| Básculas | 4 | FastEthernet0 |
| **Total** | **135** | |

Los 14 AP van aparte, en *Wireless Devices → AccessPoint-PT*.

### Paso 7.3 — Configurar las 41 PC

*Desktop → IP Configuration → DHCP*. **No tocar nada más**: el router manda el gateway, el DNS y
el nombre de dominio.

**Esperado:** IP de `10.10.10.x` (Administración), `10.10.11.x` (los 6 IDF) o `10.10.20.x`
(Producción), con máscara /24 y gateway el `.1` de esa VLAN.

### Paso 7.4 — Configurar las 33 cámaras, los 14 AP y las 8 impresoras

IP estática, según la columna `ip` del mapa. **No por DHCP**, y la razón conviene saberla para
la defensa: los clientes DHCP de cámara y de AP de Packet Tracer no son confiables, y en
producción la cámara es un equipo que tiene que conservar la misma IP para que el grabador y
el sistema de gestión la encuentren siempre en el mismo lugar.

Para las cámaras, además: dejar la grabación local activada y desactivar el acceso por HTTP si
el modelo lo permite.

### Paso 7.5 — Configurar y registrar los 39 teléfonos IP

Seguí `configs/CALL_AGENT.md`. Lo esencial: los teléfonos toman la IP por DHCP de la VLAN 40 y se
registran solos contra el Call Agent gracias a la `option 129` que manda el router.

### Paso 7.6 — Chequeo final de los 135 puertos

En cada switch:

```
   show interfaces status
   show interfaces description
```

**Esperado:** 135 puertos con equipo y con descripción, en total. Un filtro lo cuenta:

```
   show interfaces description | include PM-
```

tiene que devolver **exactamente 135 líneas** entre los 10 switches.

---

## Fase 8 — Etiquetado (consigna 3)

### Paso 8.1 — Imprimir las etiquetas

1. Abrí `13_ETIQUETAS_IMPRIMIBLES.html` en el navegador.
2. Ctrl+P → destino «Guardar como PDF», o directo a la impresora.
3. Tamaño de página **A4**, márgenes **ninguno**, y **escala 100 %** (si ponés «ajustar a la
   página», el sticker sale más chico y la última parte del código se lee regular).
4. Son 6 hojas: 135 ÷ 24 = 5,625.

Imprimí en papel adhesivo blanco mate de 25 × 18 mm, y usá la etiquetadora
(`MAT-ACC-003` en la planilla de AE1).

### Paso 8.2 — Rotular el lado terminal

Por jack, con el sticker de `…-D` en la roseta y el de `…-V` en el periscopio. Un sticker por
puesto, en la cara visible de la placa.

### Paso 8.3 — Rotular el lado rack

Por puerto de patchera, con el sticker de `PP-xxx-y`. Un sticker por puerto, en orden
correlativo, **antes** de patchear: si se rotula después, es mucho más fácil equivocar un
número.

### Paso 8.4 — Verificar

Elegí 5 puertos al azar y seguí la cadena completa: sticker de la roseta → sticker de la patchera
→ `show interfaces description` → fila de `05_ETIQUETAS_AE2.csv`. Los cuatro tienen que decir
lo mismo.

En Packet Tracer, además, se pueden agregar anotaciones (la chincheta con el ícono de nota) sobre
cada dispositivo con el código de la patchera, para que en la presentación se vea la
identificación. El detalle está en `04_ETIQUETADO.md`, nota 4.

---

## Fase 9 — Pruebas

Ejecutá `08_PLAN_PRUEBAS_AE2.md` completo, en orden, y **guardá una captura por paso**. La
secuencia va de la consigna 1 a la 6, y termina con los dos tests que más valen para la
defensa: el corte de los enlaces redundantes (paso 7) y la medición de STP contra RSTP (paso 8).

---

## Fase 10 — Guardar y documentar

1. **File → Save As** → `PapelMisionero_AE2.pkt`.
2. Creá una carpeta `capturas/` y nombrá cada captura con el paso del plan de pruebas
   (`07-deteccion-D05.png`, `08-tabla-STP-vs-RSTP.png`, etc.).
3. Como anexos al informe: la hoja de etiquetas impresa, la tabla de puertos
   (`06_TABLA_PUERTOS_AE2.pdf`) y el diagrama (`12_DIAGRAMA_TOPOLOGIA_AE2.png`).
4. Verificá que la planilla de materiales tenga el delta del ducto D-09
   (`11_DELTA_SGTE_D09.md`).

---

## Apéndice A — Resumen de uplinks (una sola tabla para todo el proyecto)

**Del core hacia afuera.** Con `A` = activo y `R` = respaldo bloqueado por RSTP.

| Puerto del core | Extremo | Ducto | Distancia | VLANs | Estado |
|---|---|---|---|---|---|
| `Gi0/1` | `SW-ADM-A Gi0/1` | NF-00 | in-rack | 10,30,40,50,99 | A |
| `Gi0/2` | `R1-INTERVLAN Gi0/0` | NF-01 | 1 m | **10,11,20,30,40,50,99** | A |
| `Fa0/1` | `SW-ACPIO Gi0/1` | D-02 | 242 m | 11,30,40,50,99 | A |
| `Fa0/2` | `SW-PROD-A Gi0/1` | D-01 | 245 m | 11,20,30,40,50,99 | A |
| `Fa0/3` | `SW-CALID Gi0/1` | D-03 | 111 m | 11,30,40,50,99 | A |
| `Fa0/4` | `SW-EMPAQ Gi0/1` | D-04 | 117 m | 11,30,40,50,99 | A |
| `Fa0/5` | `SW-GUARD Gi0/1` | D-05 | 236 m | 11,30,40,50,99 | A |
| `Fa0/6` | `SW-GUARD Gi0/2` | D-06-R | 80 m | 11,30,40,50,99 | **R** |
| `Fa0/7` | `SW-RECEP Gi0/1` | D-07 | 176 m | 11,30,40,50,99 | A |
| `Fa0/8` | `SW-BASCU Gi0/1` | D-08 | 165 m | 11,30,40,50,99 | A |
| `Fa0/9` | — | — | — | — | libre |
| `Fa0/10` | `SRV-ARCHIVOS` | NF-SRV-ARCHIVOS | 1 m | 99 (access) | A |
| `Fa0/11` | `SRV-CORREO` | NF-SRV-CORREO | 1 m | 99 (access) | A |
| `Fa0/12` | `CALL-AGENT` | NF-CALL-AGENT | 1 m | 99 (access) | A |
| `Fa0/13` | `SW-ADM-B Gi0/2` | NF-03 | in-rack | 10,30,40,50,99 | **R** |
| `Fa0/14` | `SW-PROD-B Gi0/2` | NF-04 | in-rack | 11,20,30,40,50,99 | **R** |
| `Fa0/15` | `SW-BASCU Gi0/2` | D-09-R | 165 m | 11,30,40,50,99 | **R** |
| `Fa0/16-24` | — | — | — | — | libres |

**Los 4 enlaces en `R` son los únicos que RSTP bloquea.** Si aparece un quinto alternate, hay
un uplink mal calculado o un cable de más.

**Enlaces fuera del core:**

| Desde | Hasta | Ducto | Rol |
|---|---|---|---|
| `SW-ADM-A Gi0/2` | `SW-ADM-B Gi0/1` | NF-00B1 | troncal interno, activo |
| `SW-PROD-A Gi0/2` | `SW-PROD-B Gi0/1` | NF-00B2 | troncal interno, activo |
| `R1-INTERVLAN Gi0/1` | `ASA5505 Gig0/1` | NF-01B | 172.16.0.0/30 |
| `ASA5505 Gig0/0` | `R1-EDGE Gi0/0` | NF-02 | 172.16.1.0/30 |
| `R1-EDGE Gi0/1` | `ISP-A Fa0/0` | ISP-1 | carrier principal |
| `R1-EDGE Gi0/2` | `ISP-B Fa0/0` | ISP-2 | carrier respaldo |

---

## Apéndice B — Lista de control final

Antes de entregar, verificar **todo** esto:

- [ ] 19 equipos de red, todos con nombre (ninguno con el nombre por defecto)
- [ ] 159 cables conectados (24 de red + 135 de equipo final)
- [ ] `show cdp neighbors` en el core: 13 vecinos de red
- [ ] `SW-CORE-MDF`: `no ip routing`, sin SVI de datos, `Vlan99 = 10.10.99.2`
- [ ] `SW-CORE-MDF Gi0/2`: trunk con las 7 VLANs
- [ ] `R1-INTERVLAN`: 7 subinterfaz con `dot1Q` y `up/up`, `Gi0/0` sin IP
- [ ] `R1-INTERVLAN`: 4 pools DHCP, `option 129` en el de la VLAN 40
- [ ] Los 11 switches: `ip default-gateway 10.10.99.1`
- [ ] `show ip dhcp pool` en el router: 4 pools
- [ ] `show ip dhcp binding`: una entrada por equipo
- [ ] Los 135 puertos con `access` + `portfast` + `bpduguard` y su VLAN correcta
- [ ] 19 troncales con la lista de VLANs correcta y sin la 999
- [ ] `show spanning-tree`: 4 puertos en `Altn Blk`, todos con `cost 40000`
- [ ] `show spanning-tree inconsistentports`: sin salida en los 11
- [ ] `show spanning-tree` en el core: `This bridge is the root`
- [ ] `show spanning-tree mode`: `rapid-pvst` en los 11
- [ ] `show spanning-tree vlan 11` en los 10 de acceso: `Gi0/1` es `Root/Desg/Fwd`
- [ ] 4 cortes de enlace probados, con el tiempo anotado
- [ ] Medición de STP contra RSTP, con la tabla completa
- [ ] `show interfaces description | include PM-`: 135 líneas
- [ ] 5 cadenas de etiquetado verificadas de punta a punta
- [ ] `ping 192.168.101.10` desde una PC de datos
- [ ] SSH a los 13 equipos de infraestructura
- [ ] Capturas de los 10 pasos del plan de pruebas
- [ ] Planilla de materiales con el delta del D-09

---

## Apéndice C — Diagnóstico rápido

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| Las subinterfaz del router quedan `down` | el core no tiene la VLAN en el trunk `Gi0/2` | `SW-CORE-MDF# show interfaces trunk` |
| El switch tiene la IP de gestión `up/up` pero no responde al ping | falta `ip default-gateway 10.10.99.1` | agregarlo (es el error 1 de `10_CAMBIOS_vs_AE1.md`) |
| Dos gateways para la misma VLAN | quedó `ip routing` en el core | `no ip routing` y borrar las SVI de datos |
| Las máquinas de una VLAN no llegan a otra | el trunk del core al router no lleva esa VLAN | revisar la lista de `Gi0/2` |
| Una VLAN anda y otra no, y las dos están en el trunk | falta la subinterfaz en el router | `show running-config \| include Gi0/0.` |
| No sale a Internet | el `/30` con el firewall quedó invertido | router `.1` = 172.16.0.1, firewall `.2` = 172.16.0.2 |
| Hay **5** puertos `Altn Blk` en vez de 4 | un enlace que debía estar activo quedó bloqueado | `show spanning-tree` y revisar los costos 40000 |
| Hay **3** puertos `Altn Blk` en vez de 4 | falta un uplink de respaldo físico | revisar los cables `NF-03`, `NF-04`, `D-09-R`, `D-06-R` |
| `show spanning-tree inconsistentports` devuelve algo | dos switches conectados dos veces, o un cable al switch equivocado | `show cdp neighbors` en los dos extremos |
| Una VLAN anda en un edificio y en otro no | el patch cord está en la toma equivocada | comparar `description` con `05_ETIQUETAS_AE2.csv` |
| El teléfono IP no se registra en la central | falta la `option 129` en el pool de la VLAN 40 | `show run \| include option 129` en el router |
| Un puerto de acceso no enciende | falta `no shutdown`, o el equipo no tiene energía (PoE) | `show interfaces status` y `show power inline` |
| Un AP no toma PoE | el puerto está en `power inline never` | debe estar en `auto` (o `static`, si el modelo lo pide) |
