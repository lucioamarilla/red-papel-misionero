# 07 — Guía de armado paso a paso, con verificación en cada paso

Guía de construcción de la topología de **Papel Misionero** en Cisco Packet Tracer 9, con la
configuración de **los 18 equipos de red y los 137 equipos finales**.

---

## Cómo usar esta guía

Cada paso tiene tres partes:

- **Qué hacés** — la acción concreta, con los nombres y puertos exactos.
- **Verificación** — el comando (o lo que tenés que mirar) y el resultado que tiene que aparecer.
- **Si falla** — qué revisar antes de seguir.

> **Regla de oro: no pases al paso siguiente hasta que la verificación dé verde.**
> Saltarse una verificación es la forma más rápida de terminar con una topología que parece
> andando y en realidad tiene medio cableado en la VLAN equivocada. Cada verificación de esta
> guía tarda 30 segundos y te ahorra veinte minutos de depuración.

Los nombres de todos los equipos, los puertos y las direcciones salen de:
`00_INVENTARIO.md` (equipos), `01_CABLEADO.csv` (cables), `03_MAPA_PUERTOS.csv` (135 puertos) y
`02_PLAN_DATOS.md` (direccionamiento). Si en algún momento cambiás algo, esos archivos son la
fuente y esta guía se regenerate con `python3 tools/generar_kit.py`.

**Tiempo estimado: 2 h 30 de armado + 40 min de pruebas.** Te lo vas a tomar más la primera vez
si nunca usaste PT, y menos si ya lo conocés.

**Credenciales** (aparecen en todos los archivos de configuración):
`enable` = `PapelMisionero2026` · usuario SSH = `netadmin` / `N3t4dm1n`

---

# FASE 0 — Preparación

## Paso 0.1 — Crear el proyecto y nombrar el archivo

1. Abrí Packet Tracer.
2. Menú **File → New**.
3. Menú **File → Save As…** y guardalo como `PapelMisionero.pkt` en la carpeta de trabajo.

**Verificación** — la barra de título dice `PapelMisionero.pkt` y abajo a la izquierda aparece la
ventana *New* (rectángulo rojo punteado) con el ícono de "razor".

**Si falla** — si Packet Tracer pregunta dónde guardar, elegí la carpeta; no uses el Escritorio
si tiene el nombre en español con tildes, a veces rompe el guardado de PT.

## Paso 0.2 — Comprobar la versión y el modo de trabajo

1. Menú **Help → About** (o mirá el splash al abrir).

**Verificación** — dice **Cisco Packet Tracer 9.0.0**, y abajo a la derecha el modo es
**Realtime** (no Simulation).

**Si falla** — si estás en *Simulation*, abajo a la derecha clickeá el ícono y volvé a Realtime:
en Simulation no converge DHCP ni RSTP y vas a perder la mitad de las verificaciones.

---

# FASE 1 — Centro de Cómputo (MDF): colocar y renombrar

Vamos a montar primero todo el rack del MDF. Es el centro de la red y todo lo demás depende de él.

## Paso 1.1 — Colocar y renombrar el switch core

1. En **Network Devices → Switches**, arrastrá un **Cisco 3560-24PS** al workspace.
2. Click sobre el ícono → pestaña **Config** → en **Global Settings**, escribí en *Display Name*:
   `SW-CORE-MDF` → **Apply**.
3. Movelo a la zona izquierda del workspace (por ejemplo x≈540, y≈220).

**Verificación** — el ícono muestra debajo el texto `SW-CORE-MDF`, y en **Physical → Modules**
te aparece el modelo 3560 con 24 puertos `Fa0/1…Fa0/24` y 2 puertos `Gi0/1`, `Gi0/2`.

**Si falla** — si no aparece el campo *Display Name*, estás en la pestaña **Physical** en lugar de
**Config**: volvé a **Config**, la sección *Global Settings* está arriba de todo. Si el modelo
3560-24PS no aparece en tu librería, usá el 3560-24TS que es idéntico salvo por la PoE (y en ese
caso tendrías que revisar la Fase 4 con `power inline` deshabilitado).

## Paso 1.2 — Colocar los dos switches de Administración

1. Arrastrá **dos** Cisco 3560-24PS más.
2. Renombralos `SW-ADM-A` y `SW-ADM-B`.
3. Ponelos uno al lado del otro, debajo y a la izquierda del core (x≈330 y x≈560, y≈300).

**Verificación** — los tres íconos dicen su nombre. En total tenés 3 switches en el workspace.

**Si falla** — es normal que los nombres se pisen si los escribís rápido: usá **Apply** en cada
uno y esperá un segundo antes de renombrar el siguiente.

## Paso 1.3 — Colocar los dos servidores y la central telefónica

1. En **End Devices**, arrastrá **dos Server-PT**: renombralos `SRV-ARCHIVOS` y `SRV-CORREO`.
2. Arrastrá un **Call Agent** (*End Devices → Phone*): renombralo `CALL-AGENT`.
3. Ponelos en una fila debajo de los switches (y≈470).

**Verificación** — los tres íconos con nombre. El Call Agent puede aparecer en la categoría
*Phone* o *End Devices*: es el mismo equipo, no el teléfono 7960 (que es el otro ícono de esa
misma categoría).

**Si falla** — si tu Packet Tracer no trae Call Agent, dejá ese hueco por ahora: la Fase 7.3 lo
resuelve y la topología no depende de él. Todo lo demás funciona igual.

## Paso 1.4 — Colocar el router de borde y el firewall

1. En **Network Devices → Routers**, arrastrá un **Cisco 2911**: renombralo `R1-EDGE`.
2. En **Network Devices → Security**, arrastrá un **Cisco ASA 5505**: renombralo `ASA5505`.
3. Ponelos a la izquierda del core (x≈300 el router, x≈440 el firewall, y≈290).

**Verificación** — 4 íconos con nombre en el rack. El 2911 muestra 3 puertos `Gi0/0`, `Gi0/1`,
`Gi0/2`; el ASA 5505 muestra 8 puertos.

**Si falla** — el 2911 a veces aparece con las interfaces apagadas hasta que lo encendés con el
botón del ícono: eso es normal, se enciende solo al aplicar la configuración.

## Paso 1.5 — Cablear todo el MDF (7 conexiones)

Con la herramienta de cable (ícono del rayo ⚡), hacé estas 7 conexiones, **cobre directo
(copper straight-through)** en todas. Para cada una: click en el puerto de origen, mové el mouse,
click en el puerto de destino.

| # | Desde | Puerto | Hasta | Puerto | Etiqueta |
|---|---|---|---|---|---|
| 1 | `SW-ADM-A` | `Gi0/1` | `SW-CORE-MDF` | `Gi0/1` | NF-00 |
| 2 | `SW-ADM-A` | `Gi0/2` | `SW-ADM-B` | `Gi0/1` | NF-00B |
| 3 | `SW-CORE-MDF` | `Fa0/9` | `ASA5505` | `Gig0/1` | NF-01 |
| 4 | `ASA5505` | `Gig0/0` | `R1-EDGE` | `Gi0/0` | NF-02 |
| 5 | `SW-CORE-MDF` | `Fa0/10` | `SRV-ARCHIVOS` | `Fa0` | NF-SRV-ARCHIVOS |
| 6 | `SW-CORE-MDF` | `Fa0/11` | `SRV-CORREO` | `Fa0` | NF-SRV-CORREO |
| 7 | `SW-CORE-MDF` | `Fa0/12` | `CALL-AGENT` | `Fa0` | NF-CALL-AGENT |

Ojo con el cable 2: va **entre los dos switches de Administración**, no al core. El banco B
(`SW-ADM-B`) no tiene uplink propio: recibe todo por ese troncal, igual que un módulo de
expansión de un switch.

**Verificación** — hay **7 cables** en el workspace, y los 9 puertos usados quedan con **LED
verde**: en `SW-CORE-MDF` los puertos `Gi0/1`, `Fa0/9`, `Fa0/10`, `Fa0/11` y `Fa0/12`; en
`SW-ADM-A` los dos `Gi0/1` y `Gi0/2`; en `SW-ADM-B` el `Gi0/1`; en `ASA5505` el `Gig0/0` y el
`Gig0/1`; en `R1-EDGE` el `Gi0/0`.

**Si falla** — LED rojo o ámbar fijo = el cable está mal conectado o el otro extremo no existe.
Un puerto que no acepta el cable ya está ocupado: revisá la tabla. Para borrar un cable
equivocado: clic derecho sobre él → *Delete*.

---

# FASE 2 — Los dos carriers (servicio externo)

## Paso 2.1 — Colocar y renombrar los carriers y sus hosts

1. Arrastrá **dos Router-PT**: renombralos `ISP-A` e `ISP-B`.
2. Arrastrá **dos PC-PT**: renombralos `PC-ISP-A` y `PC-ISP-B`.
3. Ponelos a la izquierda de `R1-EDGE` (x≈120, y≈240 y y≈340 para los routers; los PCs debajo de
   cada uno).

**Verificación** — 4 íconos nuevos con nombre. Total del workspace: **10 equipos de red**
(los 8 del MDF más los 2 carriers), más los 2 PCs de prueba.

**Si falla** — el Router-PT tiene puertos `Fa0/0` y `Fa0/1`: si tu modelo muestra 3 puertos
`Fa0/0…Fa0/2`, usá `Fa0/0` para el enlace al router y `Fa0/1` para el host, como indica la tabla.

## Paso 2.2 — Cablear los carriers (4 conexiones)

| Desde | Puerto | Hasta | Puerto | Etiqueta |
|---|---|---|---|---|
| `R1-EDGE` | `Gi0/1` | `ISP-A` | `Fa0/0` | ISP-1 |
| `R1-EDGE` | `Gi0/2` | `ISP-B` | `Fa0/0` | ISP-2 |
| `ISP-A` | `Fa0/1` | `PC-ISP-A` | `Fa0` | ISP-1T |
| `ISP-B` | `Fa0/1` | `PC-ISP-B` | `Fa0` | ISP-2T |

**Verificación** — 4 cables nuevos con LED verde. Contá **11 cables en total** en el workspace.

**Si falla** — igual que en el Paso 1.5: puerto ocupado o nombre de puerto equivocado.

---

# FASE 3 — Los 8 IDF: colocar y cablear el backbone

## Paso 3.1 — Colocar y renombrar los 8 switches de los IDF

Arrastrá **8 switches 3560-24PS** más y renombralos. Ponelos en una columna a la derecha del
workspace, separados:

| Nombre | Dónde va | Puertos que va a usar |
|---|---|---|
| `SW-ACPIO` | IDF Acopio | 15 |
| `SW-PROD-A` | IDF Producción, banco 1 | 13 |
| `SW-PROD-B` | IDF Producción, banco 2 (al costado de `SW-PROD-A`) | 13 |
| `SW-CALID` | IDF Control de Calidad | 13 |
| `SW-EMPAQ` | IDF Empaque | 13 |
| `SW-GUARD` | IDF Guardias de Seguridad | 7 |
| `SW-RECEP` | IDF Recepción y Camiones | 9 |
| `SW-BASCU` | IDF Básculas | 4 |

**Verificación** — contá **18 equipos de red** en el workspace: los 10 del MDF y los carriers
del Paso 1, más estos 8 IDF.

**Si falla** — si te quedaste sin switches en la paleta, es que estás en el workspace
 equivocado: la paleta de la izquierda cambia entre workspace lógico y físico. Abajo a la
derecha tiene que decir *Logical*.

## Paso 3.2 — Cablear el backbone: 8 enlaces de fibra + 1 troncal interno

Cobre directo en todos. Los **8 enlaces que salen del core** (marcados como fibra en el
proyecto real):

| # | Desde (IDF) | Puerto | Hasta (core) | Puerto | Etiqueta | Distancia real |
|---|---|---|---|---|---|---|
| 1 | `SW-ACPIO` | `Gi0/1` | `SW-CORE-MDF` | `Fa0/1` | D-02 | 242 m |
| 2 | `SW-PROD-A` | `Gi0/1` | `SW-CORE-MDF` | `Fa0/2` | D-01 | 245 m |
| 3 | `SW-CALID` | `Gi0/1` | `SW-CORE-MDF` | `Fa0/3` | D-03 | 111 m |
| 4 | `SW-EMPAQ` | `Gi0/1` | `SW-CORE-MDF` | `Fa0/4` | D-04 | 117 m |
| 5 | `SW-GUARD` | `Gi0/1` | `SW-CORE-MDF` | `Fa0/5` | D-05 | 236 m |
| 6 | `SW-GUARD` | `Gi0/2` | `SW-CORE-MDF` | `Fa0/6` | **D-06-R** | 80 m |
| 7 | `SW-RECEP` | `Gi0/1` | `SW-CORE-MDF` | `Fa0/7` | D-07 | 176 m |
| 8 | `SW-BASCU` | `Gi0/1` | `SW-CORE-MDF` | `Fa0/8` | D-08 | 165 m |

Y el **troncal interno de Producción**:

| Desde | Puerto | Hasta | Puerto | Etiqueta |
|---|---|---|---|---|
| `SW-PROD-A` | `Gi0/2` | `SW-PROD-B` | `Gi0/1` | NF-00B |

**Verificación** — en `SW-CORE-MDF` los puertos `Fa0/1` a `Fa0/8` tienen **LED verde**, más
`Gi0/1` (a `SW-ADM-A`) y `Fa0/9` (al firewall). Son **10 conexiones en el core**. En total
contá **20 cables** en el workspace.

**Si falla** — si al hacer el cable número 6 (`SW-GUARD Gi0/2`) PT dice que el puerto no existe,
mirá la pestaña **Physical** de `SW-GUARD`: si tu modelo sólo tiene `Gi0/1`, dejá ese cable para
más tarde y usá `Fa0/23` como uplink redundante (anotalo, porque cambia la Fase 4 y la prueba de
corte del Paso 9.4). Con un solo uplink de fibra en Guardias la red funciona, pero perdés la
prueba de redundancia, que es justamente lo que pide el informe.

---

# FASE 4 — Configurar los switches de acceso

Ahora van las configuraciones. **Arrancá siempre por un switch piloto** para comprobar que tu
versión de PT acepta todo antes de repetir 10 veces.

## Paso 4.1 — Configurar el switch piloto `SW-ACPIO`

1. Click en `SW-ACPIO` → pestaña **CLI**.
2. Escribí `enable` y presioná Enter. Pedirá la clave: `PapelMisionero2026`.
3. Abrí el archivo `configs/SW-ACPIO.txt`, copiá **desde la línea `enable secret` hasta
   `copy running-config startup-config`** (todo, incluido ese último comando) y pegalo con
   **Ctrl+V**. Presioná Enter varias veces hasta que termine de correr.
4. Si PT rechaza el pegado de golpe, pegá por bloques: cada bloque termina en `!`.

**Verificación** — al final tiene que haber aparecido:

```
SW-ACPIO#copy running-config startup-config
Destination filename [startup-config]?
[OK]
SW-ACPIO#
```

Y **antes**, en el archivo pegado, estos comandos tienen que haber respondido sin error
(`% Invalid input` o `% Incomplete command` NO sirven):

```
spanning-tree portfast
spanning-tree bpduguard enable
power inline never
power inline auto
```

**Si falla**
- `power inline` da error → tu switch no tiene PoE (es un 3560-24TS o un 2960). Borrá esas
  líneas del archivo y en el Paso 9.3 no vas a poder verificar energía.
- `spanning-tree bpduguard enable` da error → tu versión de IOS es vieja: probá
  `spanning-tree portfast bpduguard` en una sola línea.
- Se quedó pegado → `Ctrl+C` en la consola y seguí.

## Paso 4.2 — Verificar el piloto en detalle (no avances sin esto)

En `SW-ACPIO`, uno por uno:

**(a) VLANs creadas**
```
show vlan brief
```
*Esperado:* las VLANs 11, 30, 40, 50, 99 y 999, y en la columna de puertos los `Fa0/1` a
`Fa0/15` asignados y `Gi0/1` como trunk.

**(b) Trunk del uplink**
```
show interfaces trunk
```
*Esperado:* una línea con `Gi0/1` trunk, VLANs permitidas `11,30,40,50,99` y **sin** la 999.

**(c) SVI de gestión**
```
show ip interface brief
```
*Esperado:* `Vlan99 ... 10.10.99.23 ... up   up`.

**(d) Puertos de acceso ya configurados**
```
show interfaces status
```
*Esperado:* los 15 puertos `Fa0/1` a `Fa0/15` aparecen en la lista con su VLAN; los que todavía
no tienen equipo cableado muestran `notconnect` (eso es normal, todavía no los cableamos).

**(e) El puerto de voz**
```
show interfaces switchport | include Fa0/1
```
*Esperado:* `Access Mode: ACCESS`, `Access VLAN: 11`, `Voice VLAN: 40`.

## Paso 4.3 — Configurar los otros 9 switches de acceso

Repetí el Paso 4.1 con cada archivo:

| Orden | Archivo | Qué tiene de particular |
|---|---|---|
| 1 | `configs/SW-ADM-A.txt` | trunkea 10,30,40,50,99 (**no** la 11) + troncal interno en `Gi0/2` |
| 2 | `configs/SW-ADM-B.txt` | su `Gi0/1` es el troncal que viene de A (**no** tiene uplink al core) |
| 3 | `configs/SW-PROD-A.txt` | trunkea 11,20,30,40,50,99 + troncal interno en `Gi0/2` |
| 4 | `configs/SW-PROD-B.txt` | su `Gi0/1` es el troncal que viene de A |
| 5 | `configs/SW-CALID.txt` | estándar |
| 6 | `configs/SW-EMPAQ.txt` | estándar |
| 7 | `configs/SW-GUARD.txt` | **dos uplinks**: `Gi0/1` (D-05) y `Gi0/2` (D-06-R, redundante) |
| 8 | `configs/SW-RECEP.txt` | estándar |
| 9 | `configs/SW-BASCU.txt` | estándar |

**Verificación** — en los 9 switches, `show vlan brief | include active` devuelve las VLANs
esperadas y `show ip interface brief` muestra `Vlan99` **up/up**. Comprobación rápida de que
cada uno tiene la SVI con la dirección correcta (son 10 IPs distintas):

| Switch | Gestión | | Switch | Gestión |
|---|---|---|---|---|
| `SW-ADM-A` | 10.10.99.21 | | `SW-CALID` | 10.10.99.26 |
| `SW-ADM-B` | 10.10.99.22 | | `SW-EMPAQ` | 10.10.99.27 |
| `SW-ACPIO` | 10.10.99.23 | | `SW-GUARD` | 10.10.99.28 |
| `SW-PROD-A` | 10.10.99.24 | | `SW-RECEP` | 10.10.99.29 |
| `SW-PROD-B` | 10.10.99.25 | | `SW-BASCU` | 10.10.99.30 |

**Si falla** — si dos switches tienen la misma IP de gestión, es que pegaste el archivo
equivocado. El kit nunca repite una IP: `python3 tools/verificar.py` lo comprueba.

## Paso 4.4 — Confirmar que los 10 switches se ven entre sí por trunk

Desde `SW-ACPIO`:
```
ping 10.10.99.26
```
*Esperado:* 5 timeouts con 0% de pérdida o un mensaje de destino alcanzable a través del core.
Este ping es importante: atraviesa el uplink de fibra, el trunk del core, el SVI del otro switch
y el trunk de bajada. Si funciona, **todos los uplinks están cableados bien**.

*Si falla* — el core todavía no está configurado (es la Fase 5), así que **este ping va a fallar
todavía y está bien**. Dejalo para después de la Fase 5: lo repetimos como verificación del
Paso 5.3. No sigas con la Fase 4.4 dando por hecho que el problema es el cableado.

---

# FASE 5 — Configurar el switch core

## Paso 5.1 — Pegar la configuración del core

1. `SW-CORE-MDF` → **CLI** → `enable` → `PapelMisionero2026`.
2. Pegá el archivo `configs/SW-CORE-MDF.txt` completo.

**Verificación** — sin errores de sintaxis, y termina con:
```
SW-CORE-MDF#copy running-config startup-config
```

## Paso 5.2 — Verificar ruteo, DHCP y spanning tree

**(a) Las 7 SVI están arriba**
```
show ip interface brief
```
*Esperado:* `Vlan10` 10.10.10.1 up/up · `Vlan11` 10.10.11.1 up/up · `Vlan20` 10.10.20.1 up/up ·
`Vlan30` 10.10.30.1 up/up · `Vlan40` 10.10.40.1 up/up · `Vlan50` 10.10.50.1 up/up ·
`Vlan99` 10.10.99.1 up/up · `Fa0/9` 172.16.0.2 up/up.

*Si alguna SVI está `down/down`* → el VLAN no existe en la vlan database o el trunk que la trae no
la tiene en su lista de permitidas. Revisá `show vlan brief` y `show interfaces trunk` en el
switch de acceso correspondiente.

**(b) La tabla de rutas es la correcta**
```
show ip route
```
*Esperado:* 7 rutas conectadas (`C`) —una por VLAN— y una `S* 0.0.0.0/0` vía `172.16.0.1`.
**No debe haber rutas estáticas por VLAN.**

**(c) Los 4 pools de DHCP**
```
show ip dhcp pool
```
*Esperado:* aparecen `V10`, `V11`, `V20` y `V40`, cada uno con su rango `.100 – .199`.
Y en el pool de voz, la línea `option 129 10.10.99.10`.

**(d) El core es la raíz del spanning tree**
```
show spanning-tree
```
*Esperado:* `This bridge is the root` y prioridad 4096.

**(e) Los 9 uplinks del core en trunk**
```
show interfaces trunk
```
*Esperado:* 9 líneas: `Gi0/1` (a `SW-ADM-A`), `Gi0/2` (troncal a `SW-ADM-B`), y
`Fa0/1` a `Fa0/8` (los 8 enlaces de fibra).

**Si falla** — si un uplink no aparece en `show interfaces trunk`, el cable de esa fila de la
tabla del Paso 3.2 no está conectado o el switch de acceso todavía no tiene la trunk configurada
(terminaste la Fase 4 incompleta).

## Paso 5.3 — Repetir el ping de la Fase 4.4 (ahora sí tiene que funcionar)

Desde `SW-ACPIO`:
```
ping 10.10.99.26
ping 10.10.99.30
```
*Esperado:* ambos responden.

**Si falla** — ahora sí investigá: el primer destino (`SW-CALID`) prueba el camino completo MDF →
IDF; el segundo (`SW-BASCU`) prueba además que el bundle de cables está bien. Si responde uno y
no el otro, el problema es el cable de ese IDF en particular (fila 8 de la tabla del Paso 3.2).

---

# FASE 6 — Router de borde, firewall y carriers

## Paso 6.1 — Configurar `R1-EDGE`

1. `R1-EDGE` → **CLI** → `enable` → `PapelMisionero2026` → pegá `configs/R1-EDGE.txt`.

**Verificación**
```
show ip interface brief
```
*Esperado:* `Gi0/0` 172.16.1.2 up/up · `Gi0/1` 203.0.113.2 up/up · `Gi0/2` 198.51.100.2 up/up.

```
show ip route 0.0.0.0
```
*Esperado:* **dos** rutas `S*` a `0.0.0.0/0`; la activa va por 203.0.113.1 y la de respaldo por
198.51.100.1 con distancia 20.

```
show ip nat statistics
```
*Esperado:* la tabla de traducción NAT existe (`DynamicMappings: 0` todavía, no hay tráfico).

**Si falla** — si `ip route 0.0.0.0 0.0.0.0 198.51.100.1 20` da error, tu IOS no acepta la
distancia administrativa en esa forma: sacá el `20` y dejá la ruta sin
distancia administrativa (funciona igual, pero pierde el respaldo automático).

## Paso 6.2 — Configurar el `ASA5505`

El firewall tiene su propia sintaxis. 1. `ASA5505` → **CLI** → cuando pida enable usá
`PapelMisionero2026` → 2. pegá `configs/ASA5505.txt` (empieza con `enable` y `configure
terminal` y termina con `write memory`).

**Verificación**
```
show running-config
```
*Esperado:* en la sección de interfaces, `Gig0/0` con `nameif outside` y `security-level 0` con
172.16.1.1/30, y `Gig0/1` con `nameif inside` y `security-level 100` con 172.16.0.1/30.
Abajo, dos `static` publicando el servidor de archivos.

```
show route
```
*Esperado:* una ruta `inside 10.10.0.0/16` vía 172.16.0.2.

**Si falla** — si tu ASA rotula los puertos `Port 1` y `Port 2` en vez de `Gig0/0` y `Gig0/1`,
reemplazá esos dos nombres en el archivo (y en la tabla del Paso 1.5) y volvé a pegar. Si da
error `fixup protocol`, comentá esa línea: es una peculiaridad de Packet Tracer y no afecta las
pruebas de este proyecto.

## Paso 6.3 — Configurar los dos carriers

`ISP-A` → **CLI** → `enable` → `PapelMisionero2026` → pegá `configs/ISP-A.txt`.
Repetí con `ISP-B` y `configs/ISP-B.txt`.

**Verificación** — en `ISP-A`:
```
show ip interface brief
```
*Esperado:* `Fa0/0` 203.0.113.1 up/up · `Fa0/1` 192.168.101.1 up/up.
Y en `ISP-B`: `Fa0/0` 198.51.100.1 · `Fa0/1` 192.168.102.1.

```
show ip route 0.0.0.0
```
*Esperado:* una sola ruta por 0.0.0.0/0, hacia 203.0.113.2 en `ISP-A`.

**Si falla** — si el Router-PT no acepta el pool de DHCP, no pasa nada: los dos PCs de Internet
les vamos a poner IP estática en el Paso 9.5.

## Paso 6.4 — Probar el camino de extremo a extremo del borde

Desde `PC-ISP-A` (Desktop → IP Configuration → **Static**):
IP `192.168.101.10` · máscara `255.255.255.0` · gateway `192.168.101.1`.

Luego, en su Command Prompt:
```
ping 203.0.113.2
```
*Esperado:* responde (es la interfaz WAN del router de borde).

**Si falla** — el carrier no tiene ruta de vuelta o el router de borde no arrancó. Revisá que las
3 interfaces del `R1-EDGE` estén `up/up` en el Paso 6.1.

---

# FASE 7 — Servidores y central telefónica

## Paso 7.1 — Configurar `SRV-ARCHIVOS`

1. Click en `SRV-ARCHIVOS` → **Config** → **IP Configuration** → **Static**:
   IP `10.10.99.11` · máscara `255.255.255.0` · gateway `10.10.99.1` · DNS `10.10.99.11`.
2. Pestaña **Services** → activá **FTP** y **HTTP**, y también **DNS** (lo necesitamos para
   resolver nombres; comentá en la defensa que en un despliegue real sería un servidor dedicado).

**Verificación**
```
ping 10.10.99.1
```
desde el Desktop → Command Prompt del propio servidor, o desde `PC-ISP-A`:
```
ping 10.10.99.11
```
*Esperado:* responde desde el lado de la planta (todavía no hay equipos finales, pero el camino
core → trunk ya existe).

**Si falla** — el puerto del core es `Fa0/10` y está en VLAN 99: verificá con
`show interfaces status` en `SW-CORE-MDF` que `Fa0/10` figura `connected` y en la 99.

## Paso 7.2 — Configurar `SRV-CORREO`

Mismo procedimiento: IP `10.10.99.12` · gateway `10.10.99.1` · activá **SMTP** y **POP3** en
Services. **No** le actives DNS.

**Verificación** — `ping 10.10.99.12` desde `PC-ISP-A` responde.

## Paso 7.3 — Configurar el `CALL-AGENT` (central IP emulada)

1. Click en `CALL-AGENT` → **Config** → **IP Configuration** → **Static**:
   IP `10.10.99.10` · máscara `255.255.255.0` · gateway `10.10.99.1` · DNS `10.10.99.11`.
2. En la pestaña de la central, definí los rangos de extensiones por edificio:

| Edificio | Rango | Teléfonos |
|---|---|---|
| Administración | 1001–1050 | 20 |
| Acopio | 2001–2030 | 3 |
| Producción | 3001–3050 | 5 |
| Control de Calidad | 4001–4030 | 3 |
| Empaque | 5001–5030 | 3 |
| Guardias de Seguridad | 6001–6030 | 2 |
| Recepción y Camiones | 7001–7030 | 2 |
| Básculas | 8001–8010 | 1 |

3. Guardá la configuración de la central.

**Verificación** — `ping 10.10.99.10` desde `PC-ISP-A` responde. Y en la pantalla de la central
el estado es *running* / *service started*.

**Si falla** — si no hay Call Agent en tu librería, anotá que la voz se va a verificar sólo con
la VLAN 40 y el PoE (Paso 9.7, versión reducida). Todo lo demás del proyecto no depende de la
central.

---

# FASE 8 — Los 135 equipos finales

## Paso 8.1 — Conventions antes de empezar

- **Convención de nombres:** `PC-<EDIFICIO>-<NN>`, `TEL-<EDIFICIO>-<NN>`,
  `CAM-<EDIFICIO>-<NN>`, `AP-<EDIFICIO>-<NN>`, `IMPR-<EDIFICIO>-<NN>`, con `NN` de 2 dígitos.
- **Orden de conexión dentro de cada switch:** primero todas las PC, después todos los teléfonos,
  después impresoras, después cámaras y por último los AP. Es el orden de los puertos en
  `03_MAPA_PUERTOS.csv` y es el que usa la tabla de cada switch.
- **Cables:** cobre directo, del switch al equipo final.
- **Renombrá cada equipo** en su pestaña **Config → Global Settings → Display Name**.

**Reparto de puertos por switch** (copiá esta tabla; es la que va a `03_MAPA_PUERTOS.csv`):

| Switch | Puertos | PC (VLAN datos) | Teléfonos (V40) | Impresoras | Cámaras (V30) | AP (V50) |
|---|---|---|---|---|---|---|
| `SW-ADM-A` | 24 | 1–18 (V10) | 19–24 | — | — | — |
| `SW-ADM-B` | 24 | — | 1–14 | 15–17 (V10) | 18–21 | 22–24 |
| `SW-ACPIO` | 15 | 1–3 (V11) | 4–6 | 7 (V11) | 8–13 | 14–15 |
| `SW-PROD-A` | 13 | 1–6 (V20) | 7–11 | 12 (V20) | 13 | — |
| `SW-PROD-B` | 13 | — | — | — | 1–9 | 10–13 |
| `SW-CALID` | 13 | 1–6 (V11) | 7–9 | 10 (V11) | 11–12 | 13 |
| `SW-EMPAQ` | 13 | 1–3 (V11) | 4–6 | 7 (V11) | 8–11 | 12–13 |
| `SW-GUARD` | 7 | 1–2 (V11) | 3–4 | — | 5–6 | 7 |
| `SW-RECEP` | 9 | 1–2 (V11) | 3–4 | 5 (V11) | 6–8 | 9 |
| `SW-BASCU` | 4 | 1 (V11) | 2 | — | 3–4 | — |

**Verificación** — la suma de la columna *Puertos* da **135**, y coincide con
`python3 tools/verificar.py`.

## Paso 8.2 — Cablear los 135 equipos finales

CABLEÁ UNO Y VERIFICÁ. Empezá por `SW-EMPAQ` completo (sus 13 equipos: 3 PC, 3 tel, 1 impr,
4 cámaras, 2 AP) antes de hacer los otros nueve switches.

Para cada switch, con la tabla de arriba:
1. Arrastrá los equipos, renombralos y conectalos al puerto que le corresponde.
2. Los equipos van en la **extensión inferior** de la caja del switch (la de los puertos
   FastEthernet), no en los dos puertos `Gi0/1` y `Gi0/2` de la derecha, que son los uplinks.

**Verificación** — en `SW-EMPAQ`:
```
show interfaces status
```
*Esperado:* los **13** puertos `Fa0/1` a `Fa0/13` aparecen con una descripción de equipo en la
columna *Description* y estado `connected`. `Fa0/1` debe decir
`Puesto 1 - datos - PC-EMPAQ-01`.

Repetí el chequeo en los otros 9 switches. Al final:
```
show interfaces status
```
en cada uno debe dar exactamente el número de `connected` de la tabla (24, 24, 15, 13, 13, 13,
7, 9, 4) y **0** puertos `notconnect` en la Fa0/x.

**Si falla**
- LED rojo = el equipo no se prendió o el cable está mal. Probá otro cable.
- `notconnect` con el equipo al lado = el equipo quedó en otro puerto o el puerto tiene un cable
  viejo. Compará con el CSV.
- Faltan equipos: usá **Ctrl+Z** para deshacer (en PT, `Ctrl+Z` es undo) y rehacé el tramo.

## Paso 8.3 — Configurar las 41 PC (piloto primero)

1. `PC-EMPAQ-01` → **Desktop** → **IP Configuration** → **DHCP**.
2. **Desktop → Command Prompt**:
   ```
   ipconfig
   ping 10.10.11.1
   ```
*Esperado:* `10.10.11.100` (o .101…) con máscara 255.255.255.0, gateway 10.10.11.1, y el ping al
gateway responde.

**Este es el momento clave de la red: si el DHCP funciona acá, el core rutea y los trunks están
bien.** Sólo después de esto repetí en las otras 40.

3. Las otras 40 PC: **DHCP** y listo. Se configuran solas, no hay que tocar nada más.

**Verificación** — en `SW-CORE-MDF`:
```
show ip dhcp binding
```
*Esperado:* 41 leases con direcciones de las VLANs 10, 11 y 20 según el edificio de cada PC.

Y una comprobación de consistency: en Administración las IPs tienen que empezar con `10.10.10.`,
en Producción con `10.10.20.` y en el resto con `10.10.11.`. **Una PC de Acopio con
10.10.10.x significa que está en el puerto equivocado.**

**Si falla**
- `ipconfig` dice "no DHCP" → el switch no tiene DHCP relay… no: el DHCP está en el core. Revisá
  que la VLAN de su VLAN esté en el pool correcto (`show ip dhcp pool`) y que el trunk del switch
  lleve esa VLAN.
- Toma dirección pero no pinguea el gateway → el problema es de capa 2: revisá la VLAN del
  puerto con `show interfaces switchport`.
- Toma `169.254.x.x` → no llegó la oferta del DHCP: casi siempre es que el switch de acceso no
  tiene el trunk, o que la VLAN de datos no está en la lista de permitidas.

## Paso 8.4 — Configurar las 33 cámaras IP (VLAN 30)

1. Cada `CAM-<EDIF>-<NN>` → **Config** → **IP Configuration** → **Static**.
2. Dirección: la de `03_MAPA_PUERTOS.csv`, columna `ip`. El reparto es correlativo:

| Rango | Edificio | Cámaras |
|---|---|---|
| 10.10.30.11 – .14 | Administración | 4 |
| 10.10.30.15 – .20 | Acopio | 6 |
| 10.10.30.21 – .30 | Producción | 10 |
| 10.10.30.31 – .32 | Control de Calidad | 2 |
| 10.10.30.33 – .36 | Empaque | 4 |
| 10.10.30.37 – .38 | Guardias | 2 |
| 10.10.30.39 – .41 | Recepción | 3 |
| 10.10.30.42 – .43 | Básculas | 2 |

Todas con máscara `255.255.255.0`, gateway **`10.10.30.1`** y DNS `10.10.99.11`.

**Verificación** — desde `PC-EMPAQ-01` (que está en VLAN 11, o sea **otra** VLAN):
```
ping 10.10.30.34
```
*Esperado:* responde (esta es la prueba de que la segmentación de CCTV funciona entre VLANs).

**Si falla** — verificá que el puerto de la cámara esté en VLAN 30 y **no** tenga VLAN de voz:
`show interfaces switchport | include Fa0/8` en `SW-EMPAQ` tiene que decir `Access VLAN: 30` y
`Voice VLAN: none`.

## Paso 8.5 — Configurar los 14 AP Wi-Fi (VLAN 50)

1. Cada `AP-<EDIF>-<NN>` → **Config** → **IP Configuration** → **Static**.
2. Reparto: Administración 10.10.50.11–.13 (3) · Acopio .14–.15 (2) · Producción .16–.19 (4) ·
   Control de Calidad .20 (1) · Empaque .21–.22 (2) · Guardias .23 (1) · Recepción .24 (1) ·
   Básculas: ninguno.
   Máscara `255.255.255.0`, gateway **`10.10.50.1`**, DNS `10.10.99.11`.
3. Pestaña **WLAN** → creá un SSID por edificio (por ejemplo `PM-EMPACUE`) en 2.4 GHz.

**Verificación** — desde `PC-EMPAQ-01`:
```
ping 10.10.50.22
```
*Esperado:* responde (el AP de Empaque es el .22).

Y en el switch:
```
show power inline
```
*Esperado:* el puerto del AP figura con `Power Good` y consumo asignado.

**Si falla** — si el AP no enciende: el puerto tiene `power inline auto`, así que debería
alimentarse solo. Si aparece `faulty`, revisá que el cable esté bien y que el equipo tenga la
pestaña **Physical → Power** encendida (algunos modelos de PT se apagan solos si no se enciende
el equipo desde la interfaz).

## Paso 8.6 — Configurar las 8 impresoras

Mismo procedimiento, en la **VLAN de datos de su edificio**:

| Impresora | Edificio | IP | Gateway |
|---|---|---|---|
| `IMPR-ADM-01/02/03` | Administración | 10.10.10.51 / .52 / .53 | 10.10.10.1 |
| `IMPR-ACPIO-01` | Acopio | 10.10.11.31 | 10.10.11.1 |
| `IMPR-PROD-01` | Producción | 10.10.20.51 | 10.10.20.1 |
| `IMPR-CALID-01` | Control de Calidad | 10.10.11.41 | 10.10.11.1 |
| `IMPR-EMPAQ-01` | Empaque | 10.10.11.51 | 10.10.11.1 |
| `IMPR-RECEP-01` | Recepción | 10.10.11.61 | 10.10.11.1 |

**Verificación** — desde `PC-EMPAQ-01`: `ping 10.10.11.51` responde.

**Si falla** — el `Printer-PT` de Packet Tracer es un equipo muy simple: según la versión **no
tiene pestaña de configuración** y no acepta IP. Si es tu caso, la impresora no va a
responder pings y eso no es un error de la topología. Solución: reemplazá cada `Printer-PT` por
un `PC-PT` renombrado como impresora y ponele la IP de la tabla. La VLAN y el cableado quedan
igual de correctos; sólo cambia el ícono. **Decí esto en la defensa si preguntan.**

## Paso 8.7 — Configurar y registrar los 39 teléfonos IP

1. Cada `TEL-<EDIF>-<NN>` → **Config** → **DHCP**.
2. El teléfono se alimenta por PoE: no le agregues fuente de energía.

**Verificación (a) — el teléfono tiene dirección de voz**
En `SW-CORE-MDF`:
```
show ip dhcp binding
```
*Esperado:* leases en la subred **10.10.40.0/24**, uno por teléfono registrado.

**Verificación (b) — se registran contra la central**
En la pantalla del `CALL-AGENT`, la lista de extensiones muestra las 39 registradas, y cada
teléfono muestra su número de extensión.

**Verificación (c) — llamada entre edificios**
Desde `TEL-ACPIO-01` llamá a `TEL-PROD-01` (marcá 3001, o la extensión que le haya tocado):
*Esperado:* timbre, y llamada con audio entre dos edificios distintos. Es la prueba de que la
VLAN 40 está trunkeada en los dos switches y que el trunk del backbone la transporta.

**Si falla**
- El teléfono queda en `169.254.x.x` → el switch de acceso no tiene el `switchport voice vlan 40`
  en ese puerto. Verificá con `show interfaces switchport | include Fa0/4`.
- El teléfono tiene IP pero no se registra → poné a mano la dirección de la central
  (10.10.99.10) en el campo de TFTP / Call Agent de la pestaña **Config** del teléfono, y
  reiniciá el teléfono con el botón de reset.
- No hay Call Agent en tu versión → hacé solamente la verificación (a): el alcance de la VLAN 40
  y la PoE quedan demostrados igual.

## Paso 8.8 — Chequeo final de los 135 puertos

En los 10 switches de acceso:
```
show interfaces status
```

**Verificación** — la suma de puertos `connected` es exactamente **135**, `0` puertos
`notconnect` en la Fa0/x, y cada puerto tiene el nombre del equipo correcto en *Description*.

`python3 tools/verificar.py` no puede correr esto (no lee el workspace), así que contá a mano en
la lista de control del Apéndice B.

---

# FASE 9 — Pruebas de extremo a extremo

Todas las verificaciones en detalle, con la salida esperada, están en `04_PLAN_PRUEBAS.md`. Acá va
el resumen en orden.

## Paso 9.1 — Ruteo entre VLANs

Desde `PC-ADM-01` (VLAN 10), ping a los 6 gateways: 10.10.11.1, 10.10.20.1, 10.10.30.1,
10.10.40.1, 10.10.50.1, 10.10.99.1.
*Esperado:* 6 de 6 responden. Después, desde `PC-PROD-01` (VLAN 20) hacé `ping 10.10.11.100`
(una PC de Acopio): responde, y cruza VLAN **y** edificio.

## Paso 9.2 — DHCP

`ipconfig` en una PC de cada edificio, y `show ip dhcp binding` en el core con 41 leases.

## Paso 9.3 — PoE

`show power inline` en `SW-PROD-A` y `SW-PROD-B`: los 5 teléfonos, las 10 cámaras y los 4 AP con
`Power Good`; los puertos de PC e impresora con `Admin off`. Suma: 19 dispositivos PoE en
Producción entre los dos bancos, muy por debajo del presupuesto de 370 W.

## Paso 9.4 — Redundancia (la prueba clave del informe)

1. En `SW-GUARD`: `interface Gi0/1` → `shutdown`.
2. Esperá 4 segundos. En `SW-CORE-MDF`: `show spanning-tree vlan 11`.
   *Esperado:* el puerto de `Fa0/6` pasó de `Altn` a `Root`.
3. Desde `PC-GUARD-01`: `ping 10.10.10.1` → **responde igual**. La red no se cortó.
4. `interface Gi0/1` → `no shutdown` → el `Fa0/5` vuelve a `Root`.
5. Guardá **tres capturas**: antes del corte, durante el corte y después de reponerlo.

## Paso 9.5 — Salida a Internet y conmutación de carriers

1. `PC-ISP-A` (192.168.101.10) y `PC-ISP-B` (192.168.102.10) con IP estática.
2. Desde `PC-ACPIO-01`: `ping 192.168.101.10` → responde (prueba el NAT del router de borde).
3. En `R1-EDGE`: `interface Gi0/1` → `shutdown`. A los pocos segundos, `ping 192.168.101.10`
   **falla** y `ping 192.168.102.10` **sigue respondiendo**: la ruta flotante tomó el carrier B.
4. Reponé con `no shutdown` y verificá que el primero vuelve.

## Paso 9.6 — Servicios publicados y administración

- `ping 10.10.99.10`, `10.10.99.11` y `10.10.99.12` desde cualquier PC: responden.
- Navegador del PC a `http://10.10.99.11`: responde (servidor de archivos).
- `ftp 203.0.113.3` desde un PC de la planta: entra al servidor de archivos publicado por el ASA.
- `ssh netadmin@10.10.99.21` (y .23, .28, .30): pide clave y entra. Con eso demostrás que los
  diez switches se administran en remoto desde la VLAN 99.

## Paso 9.7 — VoIP

Llamada entre dos edificios (Paso 8.7c). Si tenés central, agregá una llamada de la extensión
1001 (Administración) a la 8001 (Básculas): el extremo más lejano de la planta.

## Paso 9.8 — La prueba de por qué hace falta fibra

Desde `SW-ACPIO`:
```
ping 10.10.99.1 source 10.10.11.22
```
*Esperado:* responde, en un enlace de 242 m que en cobre real no funcionaría (límite de 100 m de
la TIA-568). **Mencioná esto en la defensa**: es el argumento del informe para elegir fibra
monomodo, y es la prueba de que el medio físico del backbone no es negociable.

---

# FASE 10 — Guardar y documentar

## Paso 10.1 — Guardar el proyecto

**File → Save As…** → `PapelMisionero.pkt`.

**Verificación** — cerrá PT y volvé a abrir el archivo: la topología aparece completa, con los
nombres, y un `show ip interface brief` en el core sigue mostrando las 7 SVI up/up.

**Si falla** — si al reabrir faltan equipos o cables, el problema suele ser que se guardó sin
terminar la última edición: esperá a que los LEDs se estabilicen antes de guardar.

## Paso 10.2 — Capturas para el informe

Sacá una captura por prueba: VLANs por edificio, tabla de puertos, `show spanning-tree` antes y
después del corte, `show power inline`, la llamada entre edificios, y el diagrama completo del
workspace (zoom para que se lean los nombres).

---

# APÉNDICE A — Resumen de uplinks (una sola tabla para todo el proyecto)

| Desde | Puerto | Hasta | Puerto | Etiqueta | VLANs permitidas |
|---|---|---|---|---|---|
| `SW-CORE-MDF` | `Gi0/1` | `SW-ADM-A` | `Gi0/1` | NF-00 | 10,30,40,50,99 |
| `SW-ADM-A` | `Gi0/2` | `SW-ADM-B` | `Gi0/1` | NF-00B | 10,30,40,50,99 |
| `SW-CORE-MDF` | `Fa0/1` | `SW-ACPIO` | `Gi0/1` | D-02 | 11,30,40,50,99 |
| `SW-CORE-MDF` | `Fa0/2` | `SW-PROD-A` | `Gi0/1` | D-01 | 11,20,30,40,50,99 |
| `SW-PROD-A` | `Gi0/2` | `SW-PROD-B` | `Gi0/1` | NF-00B | 11,20,30,40,50,99 |
| `SW-CORE-MDF` | `Fa0/3` | `SW-CALID` | `Gi0/1` | D-03 | 11,30,40,50,99 |
| `SW-CORE-MDF` | `Fa0/4` | `SW-EMPAQ` | `Gi0/1` | D-04 | 11,30,40,50,99 |
| `SW-CORE-MDF` | `Fa0/5` | `SW-GUARD` | `Gi0/1` | D-05 | 11,30,40,50,99 |
| `SW-CORE-MDF` | `Fa0/6` | `SW-GUARD` | `Gi0/2` | **D-06-R** | 11,30,40,50,99 |
| `SW-CORE-MDF` | `Fa0/7` | `SW-RECEP` | `Gi0/1` | D-07 | 11,30,40,50,99 |
| `SW-CORE-MDF` | `Fa0/8` | `SW-BASCU` | `Gi0/1` | D-08 | 11,30,40,50,99 |
| `SW-CORE-MDF` | `Fa0/9` | `ASA5505` | `Gig0/1` | NF-01 | 99 |
| `ASA5505` | `Gig0/0` | `R1-EDGE` | `Gi0/0` | NF-02 | — |
| `R1-EDGE` | `Gi0/1` | `ISP-A` | `Fa0/0` | ISP-1 | — |
| `R1-EDGE` | `Gi0/2` | `ISP-B` | `Fa0/0` | ISP-2 | — |
| `ISP-A` | `Fa0/1` | `PC-ISP-A` | `Fa0` | ISP-1T | — |
| `ISP-B` | `Fa0/1` | `PC-ISP-B` | `Fa0` | ISP-2T | — |
| `SW-CORE-MDF` | `Fa0/10` | `SRV-ARCHIVOS` | `Fa0` | NF-SRV-ARCHIVOS | 99 |
| `SW-CORE-MDF` | `Fa0/11` | `SRV-CORREO` | `Fa0` | NF-SRV-CORREO | 99 |
| `SW-CORE-MDF` | `Fa0/12` | `CALL-AGENT` | `Fa0` | NF-CALL-AGENT | 99 |

**Total: 155 cables.** Los de red son 20, desglosados así:

| Tipo | Cantidad |
|---|---|
| Enlaces de backbone del core a los 7 IDF (D-01 a D-08, uno de ellos redundante) | 8 |
| Troncal in-rack del core a Administración (NF-00) | 1 |
| Troncales internos entre bancos (NF-00B, de Administración y de Producción) | 2 |
| Núcleo ↔ firewall ↔ router (NF-01, NF-02) | 2 |
| Router ↔ carriers y carrier ↔ host (ISP-1, ISP-2, ISP-1T, ISP-2T) | 4 |
| Core ↔ servidores y central IP (NF-SRV-*, NF-CALL-AGENT) | 3 |
| **Subtotal de red** | **20** |
| Cables de acceso a los 135 equipos finales | 135 |
| **Total** | **155** |

**El `Gi0/2` del core queda libre** (reserva documentada en la configuración), no se cablea.

---

# APÉNDICE B — Lista de control final

Marcá cada línea cuando la verifiques. Es el mismo checklist que el informe necesita para dar por
buena la puesta en servicio.

**Topología**
- [ ] 18 equipos de red con nombre correcto (10 del núcleo y carriers + 8 IDF)
- [ ] 155 cables, todos con LED verde
- [ ] 20 cables de red + 135 de acceso
- [ ] 135 equipos finales, cada uno en su puerto según `03_MAPA_PUERTOS.csv`

**Segmentación (Tabla II)**
- [ ] Las 7 VLANs (10, 11, 20, 30, 40, 50, 99) creadas en los 11 switches que las usan
- [ ] `SW-ADM-A/B` trunkean 10,30,40,50,99 y **no** la 11
- [ ] `SW-PROD-A/B` trunkean 11,20,30,40,50,99
- [ ] La VLAN 30 está en los 10 switches (hay cámaras en todos)
- [ ] La VLAN 40 está en los 10 switches
- [ ] La VLAN 50 sólo en los 6 IDF que tienen AP
- [ ] Native 999 en todos los trunks, y nunca en la lista de permitidas

**Capa 3**
- [ ] El core rutea entre las 7 VLANs (7 rutas conectadas)
- [ ] Default route del core hacia el firewall
- [ ] 4 pools de DHCP con `option 129` en el de voz
- [ ] El core es raíz del spanning tree (prioridad 4096)

**Servicios**
- [ ] 41 PC con IP por DHCP en la VLAN correcta
- [ ] 33 cámaras con IP estática 10.10.30.11–.43
- [ ] 14 AP con IP estática 10.10.50.11–.24
- [ ] 8 impresoras con IP estática en la VLAN de datos de su edificio
- [ ] 39 teléfonos con IP en la VLAN 40 y registrados
- [ ] 3 servidores + central IP en la VLAN 99

**Pruebas del informe**
- [ ] Conectividad entre VLANs y entre edificios
- [ ] DHCP funcionando en datos y voz
- [ ] PoE alimentando teléfonos, cámaras y AP
- [ ] Corte del enlace principal a Guardias: la red sigue andando (RSTP)
- [ ] Salida a Internet por los dos carriers, con conmutación probada
- [ ] Servidor de archivos publicado por el firewall
- [ ] SSH a los diez switches desde la VLAN 99
- [ ] Llamada telefónica entre dos edificios

---

# APÉNDICE C — Diagnóstico rápido

| Síntoma | Causa probable | Qué revisar |
|---|---|---|
| Un puerto no prende | cable mal puesto o puerto ocupado | Probá otro cable; compará con `01_CABLEADO.csv` |
| Un puerto no aparece en `show interfaces trunk` | el switch de acceso no tiene la trunk, o el cable no está | Fase 3.2 y Fase 4.3 |
| Una SVI queda `down/down` | la VLAN no existe, o el trunk no la transporta | `show vlan brief` + `show interfaces trunk` |
| La PC toma 169.254.x.x | no llegó el DHCP | el trunk del switch lleva la VLAN? el pool existe? |
| La PC toma IP de otra VLAN | está en el puerto equivocado | compará con `03_MAPA_PUERTOS.csv` |
| Ping al gateway falla pero la IP es correcta | problema de capa 2 en ese puerto | `show interfaces switchport` |
| El teléfono queda en 169.254.x.x | falta `switchport voice vlan 40` | `show interfaces switchport` |
| Un equipo del banco B no responde | el troncal interno | `SW-PROD-A Gi0/2` y `SW-PROD-B Gi0/1` |
| La redundancia no conmuta | el enlace redundante quedó como `Root` | cost en el `Gi0/2` de Guardias; `show spanning-tree` |
| No hay salida a Internet | el carrier no tiene ruta de vuelta | `show ip route` en `ISP-A`/`ISP-B` |
| El ASA no enruta | falta la ruta `inside 10.10.0.0/16` | `show route` en el firewall |
| Un comando da `% Invalid input` | tu IOS no soporta ese comando | ver la nota del paso correspondiente |
