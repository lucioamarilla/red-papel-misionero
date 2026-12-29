# 10 — Qué cambia respecto de AE1 (leé esto primero)

AE2 parte de una AE1 completa y le agrega tres cosas. Este documento es el que hay que
tener abierto al lado mientras se monta la topología, y el que resume qué se puede decir en
la defensa cuando pregunten «¿qué cambió y por qué?».

**Lo que NO cambia:** los 8 edificios, los 135 equipos, las 7 VLANs, las subredes, los
direccionamientos de los equipos finales, los gateways que usan las máquinas, los 8 ductos de
campo de AE1, los racks, las patcheras, las 137 tomas y la salida a Internet.

---

## 1. Resumen en una línea

| | AE1 | AE2 | Por qué |
|---|---|---|---|
| **Ruteo inter-VLAN** | switch core con SVI + `ip routing` | **router `R1-INTERVLAN` con 7 subinterfaz 802.1Q** | consigna 6 |
| **Redundancia** | 1 enlace de respaldo (Guardias) | **4 enlaces de respaldo**, 2 anillos | consigna 2 |
| **Etiquetado** | sólo `description` en los puertos | **135 stickers de terminal + 135 de patchera**, con color por VLAN | consigna 3 |

Y las tres cosas que quedaron como estaban, porque la consigna no las pedía cambiar:

| | Estado |
|---|---|
| VLANs y modos de puerto | iguales (las consignas 4 y 5 ya estaban resueltas en AE1) |
| Topología física | igual, **más** un ducto nuevo (D-09) |
| Borde: firewall, router de carriers, NAT | igual, con un cambio de numeración en el firewall |

---

## 2. Cambios en los equipos

### 2.1 Equipos nuevos

| Equipo | Modelo | Dónde | Configuración |
|---|---|---|---|
| `R1-INTERVLAN` | Cisco 2911 | rack 42U del MDF, entre el core y el firewall | `configs/R1-INTERVLAN.txt` |

Es el único equipo que se agrega. Todo lo demás son los mismos 18 equipos de AE1.

### 2.2 Cambios de configuración, equipo por equipo

| Equipo | Cambio en AE2 |
|---|---|
| `SW-CORE-MDF` | **deja de rutear**: `no ip routing`, y se borran las 6 SVI de datos. Se le suma el trunk `Gi0/2` hacia el router con las 7 VLANs, y 3 uplinks de respaldo (`Fa0/13`, `Fa0/14`, `Fa0/15`). La SVI de gestión pasa de `10.10.99.1` a `10.10.99.2` y aparece `ip default-gateway 10.10.99.1`. Se borra el enlace `Fa0/9` al firewall. |
| `SW-ADM-A` | sin cambios de direccionamiento; se le **documenta** el enlace `Gi0/2` al banco B |
| `SW-ADM-B` | **nuevo** `Gi0/2` (uplink de respaldo al core, `Fa0/13`) + `spanning-tree cost 40000`; `ip default-gateway 10.10.99.1` |
| `SW-PROD-A` | sin cambios de direccionamiento |
| `SW-PROD-B` | **nuevo** `Gi0/2` (uplink de respaldo al core, `Fa0/14`) + `spanning-tree cost 40000`; `ip default-gateway 10.10.99.1` |
| `SW-GUARD` | el enlace `Gi0/2` pasa de `cost 20000` a `cost 40000`; `ip default-gateway 10.10.99.1` |
| `SW-BASCU` | **nuevo** `Gi0/2` (ducto D-09 al core, `Fa0/15`) + `spanning-tree cost 40000`; `ip default-gateway 10.10.99.1` |
| `SW-ACPIO`, `SW-CALID`, `SW-EMPAQ`, `SW-RECEP` | sólo `ip default-gateway 10.10.99.1` y la etiqueta en las `description` |
| `ASA5505` | `inside` pasa de `172.16.0.1` a **`172.16.0.2`**; la ruta a la red interna pasa de `172.16.0.2` a **`172.16.0.1`**. `outside` y los NAT, sin cambios. |
| `R1-EDGE` | **sin ningún cambio** |
| `ISP-A`, `ISP-B` | **sin ningún cambio** |
| Los 135 equipos finales | **sin ningún cambio** de IP, gateway, VLAN ni nombre |

El cambio en el firewall tiene una sola razón: en AE1 el firewall estaba enchufado al core
(`Fa0/9` ↔ `Gig0/1`) y el core era el que ruteaba. En AE2 el firewall queda detrás del router
de interconexión, así que el `/30` interno invierte quién es `.1` y quién es `.2`. Fuera de ese
par de números, el firewall no se tocó.

### 2.3 Cambios de cables

| Acción | Cable | Detalle |
|---|---|---|
| **Se elimina** | `NF-01` | `SW-CORE-MDF Fa0/9` ↔ `ASA5505 Gig0/1` — ya no hay firewall en el core |
| **Se agrega** | `NF-01` (se reutiliza la etiqueta) | `SW-CORE-MDF Gi0/2` ↔ `R1-INTERVLAN Gi0/0` — trunk de las 7 VLANs |
| **Se agrega** | `NF-01B` | `R1-INTERVLAN Gi0/1` ↔ `ASA5505 Gig0/1` — 172.16.0.0/30 |
| **Se agrega** | `NF-03` | `SW-ADM-B Gi0/2` ↔ `SW-CORE-MDF Fa0/13` — anillo 1, in-rack |
| **Se agrega** | `NF-04` | `SW-PROD-B Gi0/2` ↔ `SW-CORE-MDF Fa0/14` — anillo 2, in-rack |
| **Se agrega** | `D-09-R` | `SW-BASCU Gi0/2` ↔ `SW-CORE-MDF Fa0/15` — fibra, 165 m, ducto nuevo |
| **Se renombra** | `NF-00B` | pasa a `NF-00B1` (Administración) y `NF-00B2` (Producción): dos cables distintos no pueden tener la misma etiqueta |

Total: 155 cables en AE1 → **159 cables en AE2** (24 de red + 135 de equipo final).

---

## 3. Cambios de direccionamiento

Sólo tres direcciones cambian en toda la planta, y ninguna es de un equipo final:

| Dirección | AE1 | AE2 | Quién la toma ahora |
|---|---|---|---|
| `10.10.99.1` | SVI del core | **subinterfaz `Gi0/0.99` del router** | el gateway de la VLAN 99 y de la red |
| `10.10.99.2` | libre | **SVI del core** | gestión del switch core |
| `172.16.0.1` | `ASA5505 Gig0/1` (inside) | **`R1-INTERVLAN Gi0/1`** | lado del router en el enlace con el firewall |
| `172.16.0.2` | `SW-CORE-MDF Fa0/9` | **`ASA5505 Gig0/1` (inside)** | lado del firewall |

Los gateways de las 7 VLANs de datos (`10.10.10.1`, `10.10.11.1`, `10.10.20.1`, `10.10.30.1`,
`10.10.40.1`, `10.10.50.1`) **no cambian de valor**: sólo cambia el equipo que los tiene. Por eso
ninguna PC, ningún teléfono, ninguna cámara y ningún AP hay que reconfigurarlos, y ese es el
punto fuerte del diseño: la migración de AE1 a AE2 no toca los 135 equipos finales.

---

## 4. Puertos del core: los 24 antes y después

| Puerto | AE1 | AE2 |
|---|---|---|
| `Gi0/1` | `SW-ADM-A Gi0/1` (in-rack) | igual |
| `Gi0/2` | **libre** | **`R1-INTERVLAN Gi0/0`** — trunk de las 7 VLANs |
| `Fa0/1` | `SW-ACPIO Gi0/1` — D-02, 242 m | igual |
| `Fa0/2` | `SW-PROD-A Gi0/1` — D-01, 245 m | igual |
| `Fa0/3` | `SW-CALID Gi0/1` — D-03, 111 m | igual |
| `Fa0/4` | `SW-EMPAQ Gi0/1` — D-04, 117 m | igual |
| `Fa0/5` | `SW-GUARD Gi0/1` — D-05, 236 m | igual (principal del par) |
| `Fa0/6` | `SW-GUARD Gi0/2` — D-06, 80 m | igual (**respaldo**, cost 40000) |
| `Fa0/7` | `SW-RECEP Gi0/1` — D-07, 176 m | igual |
| `Fa0/8` | `SW-BASCU Gi0/1` — D-08, 165 m | igual (principal del par) |
| `Fa0/9` | `ASA5505 Gig0/1` | **libre** (reservado) |
| `Fa0/10` | `SRV-ARCHIVOS` (access 99) | igual |
| `Fa0/11` | `SRV-CORREO` (access 99) | igual |
| `Fa0/12` | `CALL-AGENT` (access 99) | igual |
| `Fa0/13` | libre | **`SW-ADM-B Gi0/2`** — anillo 1 (respaldo, cost 40000) |
| `Fa0/14` | libre | **`SW-PROD-B Gi0/2`** — anillo 2 (respaldo, cost 40000) |
| `Fa0/15` | libre | **`SW-BASCU Gi0/2`** — D-09, 165 m (respaldo, cost 40000) |
| `Fa0/16` – `Fa0/24` | libres | libres |

El core sigue teniendo 9 puertos libres después de agregar las 3 uplinks y el router: un switch
de 24 puertos con 12 troncales y 3 servidores es un dimensionamiento con margen, y en AE2
incluso sobrado. Igual se deja constancia de que un modelo de 48 puertos habría permitido
duplicar el uplink de los 8 IDF, si se quisiera redundancia en todos.

---

## 5. Los cuatro errores que hay que evitar al montar AE2

Están en el orden de probabilidad de cometerlos, y todos se detectan con un comando.

### Error 1 — Olvidar el `ip default-gateway` en los switches

El síntoma: la IP de gestión está puesta (el `show ip interface brief` muestra
`10.10.99.22 up/up`) pero el switch no responde a ningún ping y no acepta SSH.

La causa: en AE1 no hacía falta porque el core ruteaba y los switches llegaban a todo a través
de él. En AE2 el switch es L2, y para salir de su propia VLAN necesita un default-gateway.

El arreglo: `ip default-gateway 10.10.99.1` en los 11 switches. Está en la configuración de
cada uno, y `verificar_ae2.py` falla si falta en alguno.

### Error 2 — Dejar el `ip routing` en el core

El síntoma: hay **dos** gateways para la misma VLAN (la SVI del core y la subinterfaz del
router), y las máquinas que toman la del core no llegan a las otras VLANs.

La causa: se pegó la configuración de AE1 del core sin sacarle el `ip routing` ni las SVI.

El arreglo: `no ip routing` y borrar las 6 SVI de datos. Queda sólo `Vlan99` para gestión, con
`10.10.99.2`.

### Error 3 — No cargar las 7 VLANs en el trunk del core al router

El síntoma: los equipos de una VLAN se ven entre sí, pero no llegan a las otras. Y el ping al
`10.10.11.1` desde una PC de Administración no responde.

La causa: el trunk `Gi0/2` del core quedó con la lista de VLANs por defecto o con una lista
copiada de otro trunk (por ejemplo `10,30,40,50,99`, que es la de Administración, sin la 11 ni
la 20).

El arreglo: `switchport trunk allowed vlan 10,11,20,30,40,50,99` en el core `Gi0/2`. Es el
único trunk de la red que lleva las 7.

### Error 4 — Confundir la numeración del `/30` con el firewall

El síntoma: la salida a Internet no funciona, y `show ip route` en `R1-INTERVLAN` muestra la
ruta por defecto como `unreachable` o `administratively down`.

La causa: se dejó el firewall con `inside 172.16.0.1` (que era lo de AE1) y además se le puso
`172.16.0.2` al router, con lo que los dos tienen la misma dirección en el mismo enlace.

El arreglo: el **router** es `.1` y el **firewall** es `.2`, al revés que en AE1.

---

## 6. Cómo presentarlo

Si hay que resumir AE2 en un párrafo, es este:

> AE2 reutiliza íntegramente la topología física y la segmentación de AE1 — 11 switches, 135
> puestos, 7 VLANs, 8 edificios — y agrega tres cosas. Primero, mueve el ruteo entre VLANs
> desde el switch core a un router nuevo, el `R1-INTERVLAN`, que entra al core con un solo
> trunk y crea una subinterfaz 802.1Q por VLAN: el core queda como conmutador de capa 2 puro y
> los 135 equipos finales no cambian ni una dirección. Segundo, amplía la tolerancia a fallos
> de un enlace de respaldo a cuatro — dos anillos dentro del rack del MDF y un segundo ducto
> de fibra para Básculas por traza separada —, y configura RSTP con la raíz en el core y costos
> 40000 en los enlaces de respaldo, que quedan bloqueados y conmutan solos si se
> corta el principal. Y tercero, implementa el etiquetado con una nomenclatura que repite el
> mismo código en los tres puntos de cada interconexión: la roseta o el periscopio del puesto,
> el puerto de la patchera y la descripción del puerto del switch, con un color por VLAN.
