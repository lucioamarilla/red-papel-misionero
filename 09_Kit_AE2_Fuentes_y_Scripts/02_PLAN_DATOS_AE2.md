# 02 — Plan de datos de AE2: direccionamiento, VLANs, DHCP, subinterfaces y rutas

Todo lo que está acá está configurado en `configs/` y es verificable con `08_PLAN_PRUEBAS_AE2.md`.
Los prefijos son `/24` salvo los enlaces punto a punto, que son `/30` y `/29`.

> **Lo único que cambia respecto de AE1 en materia de direcciones es quién es el gateway.**
> En AE1 el gateway de las 7 VLANs era una SVI del switch core. En AE2 es una subinterfaz
> 802.1Q del router `R1-INTERVLAN`. **Ningún equipo final cambia de IP ni de gateway.**

---

## 1. VLANs y subredes (consignas 4 y 6)

| VLAN | Nombre | Subnet | Gateway (en AE2) | Subinterfaz del router | Trunk en | DHCP | Quién la usa |
|---|---|---|---|---|---|---|---|
| 10 | Datos/Administración | 10.10.10.0/24 | 10.10.10.1 | `R1-INTERVLAN Gi0/0.10` | sólo `SW-ADM-A` y `SW-ADM-B` | .100–.199 | 18 PC, 20 teléfonos, 3 impresoras, 4 cámaras, 3 AP |
| 11 | Datos Generales | 10.10.11.0/24 | 10.10.11.1 | `R1-INTERVLAN Gi0/0.11` | los 6 IDF con PC | .100–.199 | 17 PC, 19 teléfonos, 5 impresoras, 11 cámaras, 6 AP |
| 20 | Producción | 10.10.20.0/24 | 10.10.20.1 | `R1-INTERVLAN Gi0/0.20` | `SW-PROD-A`, `SW-PROD-B` | .100–.199 | 6 PC, 5 teléfonos, 1 impresora, 10 cámaras, 4 AP |
| 30 | CCTV | 10.10.30.0/24 | 10.10.30.1 | `R1-INTERVLAN Gi0/0.30` | los 10 switches | no (estáticas) | las 33 cámaras IP |
| 40 | VoIP | 10.10.40.0/24 | 10.10.40.1 | `R1-INTERVLAN Gi0/0.40` | los 10 switches | .100–.199 | 39 teléfonos IP + central |
| 50 | Wi-Fi | 10.10.50.0/24 | 10.10.50.1 | `R1-INTERVLAN Gi0/0.50` | 6 IDF | no (estáticas) | 14 AP Wi-Fi |
| 99 | Gestión | 10.10.99.0/24 | 10.10.99.1 | `R1-INTERVLAN Gi0/0.99` | los 10 switches | no | servidores, central IP, SVI de los switches, SSH |
| 999 | `native` de trunk | — | — | — | todos los enlaces | no | no se usa, es el nativo de los trunks |

**Puntos de consistencia que hay que sostener en la defensa:**

- La VLAN 10 identifica **exclusivamente** a Administración. Los edificios remotos con PC usan
  la VLAN 11. Por eso `SW-ADM-A` y `SW-ADM-B` trunkean 10, 30, 40, 50 y 99, **sin** la 11.
- La VLAN 30 (CCTV) está trunkeada en **todos** los switches de acceso, porque hay cámaras en
  los 7 IDF y también en Administración.
- La VLAN 40 (voz) está trunkeada en todos los switches: los puertos de voz se declaran con
  `switchport voice vlan 40` sobre los puertos de datos de cada puesto de trabajo.
- La VLAN 99 está en los 10 switches: es la red de administración remota y la que permite
  hacer SSH a todos los equipos. **Su gateway también es ahora una subinterfaz del router**
  (`Gi0/0.99`), y por eso todos los switches llevan `ip default-gateway 10.10.99.1`.
- La VLAN 20 (Producción) existe **sólo** en los dos bancos de Producción.
- El trunk `SW-CORE-MDF Gi0/2` → `R1-INTERVLAN Gi0/0` es el único que lleva **las 7 VLANs**:
  es el que permite que el router sea el gateway de todas. Ningún otro trunk lleva la 20
  fuera de Producción, ni la 10 fuera de Administración.

---

## 2. El router de interconexión (consigna 6)

`R1-INTERVLAN` es un Cisco 2911 dentro del rack 42U del MDF. Entra al core por **un solo
cable** y sobre él se crean subinterfaces lógicas: es la técnica de *router-on-a-stick*.

```
                    SW-CORE-MDF Gi0/2  (trunk 802.1Q, 1 cable UTP Cat6A)
                              │
        ┌─────────────────────┴─────────────────────┐
        │            R1-INTERVLAN Gi0/0            │   ← interfaz física, SIN IP
        │  ┌────────┬────────┬────────┬────────┐   │
        │  │ Gi0/0.10 Gi0/0.11 Gi0/0.20 Gi0/0.30 │   │   ← encapsulation dot1Q
        │  │.1/24   │.1/24   │.1/24   │.1/24   │   │
        │  ├────────┼────────┼────────┼────────┤   │
        │  │ Gi0/0.40 Gi0/0.50 Gi0/0.99        │   │
        │  │.1/24   │.1/24   │.1/24            │   │
        │  └────────┴────────┴────────────────┘   │
        └──────────────────────────────────────────┘
```

| Interfaz | Qué es | Dirección | VLAN |
|---|---|---|---|
| `Gi0/0` | física hacia el core, trunk, **sin IP** | — | 10,11,20,30,40,50,99 |
| `Gi0/0.10` | subinterfaz lógica | 10.10.10.1/24 | 10 |
| `Gi0/0.11` | subinterfaz lógica | 10.10.11.1/24 | 11 |
| `Gi0/0.20` | subinterfaz lógica | 10.10.20.1/24 | 20 |
| `Gi0/0.30` | subinterfaz lógica | 10.10.30.1/24 | 30 |
| `Gi0/0.40` | subinterfaz lógica | 10.10.40.1/24 | 40 |
| `Gi0/0.50` | subinterfaz lógica | 10.10.50.1/24 | 50 |
| `Gi0/0.99` | subinterfaz lógica | 10.10.99.1/24 | 99 |
| `Gi0/1` | punto a punto con el firewall | 172.16.0.1/30 | — |
| `Gi0/2` | libre, reserva de expansión | — | — |

La regla de rotulación es directa: **el número de la subinterfaz es el número de la VLAN**
(`encapsulation dot1Q 10` en `Gi0/0.10`). Eso hace que la configuración se pueda leer de un
vistazo y que un error se encuentre mirando la tabla.

**Por qué el gateway tiene que estar en un router y no en un switch (defensa oral):**

- Un switch de 24 puertos del modelo de AE1 (`Cisco 3560-24PS`) tiene SVI, pero el diseño de
  AE2 los usa como dispositivos de acceso puros: si un switch de acceso pierde su configuración,
  no se lleva puesto el ruteo de toda la planta.
- Con el gateway en el router, el switch core sólo hace conmutación. Si el core se cae, el
  tráfico **de un edificio a otro** sigue saliendo (los IDF se ven entre sí por los trunks
  que suben al core... no: si el core se cae, no). El argumento correcto es otro: separar
  funciones hace que un error de configuración en un switch de acceso no afecte el ruteo, y
  que el router se pueda respaldar con un equipo igual sin tocar los 135 puertos.
- Es lo que pide la consigna 6 de forma explícita.

---

## 3. VLAN de gestión (99) — equipos de infraestructura

| Equipo | Interfaz | Dirección | Rol |
|---|---|---|---|
| `R1-INTERVLAN` | `Gi0/0.99` | 10.10.99.1 | **gateway de las 7 VLANs + servidor DHCP** |
| `SW-CORE-MDF` | `Vlan99` | 10.10.99.2 | switch core L2; default-gateway 10.10.99.1 |
| `SW-ADM-A` | `Vlan99` | 10.10.99.21 | banco 1 de Administración |
| `SW-ADM-B` | `Vlan99` | 10.10.99.22 | banco 2 de Administración |
| `SW-ACPIO` | `Vlan99` | 10.10.99.23 | IDF Acopio |
| `SW-PROD-A` | `Vlan99` | 10.10.99.24 | banco 1 de Producción |
| `SW-PROD-B` | `Vlan99` | 10.10.99.25 | banco 2 de Producción |
| `SW-CALID` | `Vlan99` | 10.10.99.26 | IDF Control de Calidad |
| `SW-EMPAQ` | `Vlan99` | 10.10.99.27 | IDF Empaque |
| `SW-GUARD` | `Vlan99` | 10.10.99.28 | IDF Guardias de Seguridad |
| `SW-RECEP` | `Vlan99` | 10.10.99.29 | IDF Recepción y Camiones |
| `SW-BASCU` | `Vlan99` | 10.10.99.30 | IDF Básculas |
| `SRV-ARCHIVOS` | `Fa0` (core `Fa0/10`) | 10.10.99.11 | FTP, HTTP y DNS |
| `SRV-CORREO` | `Fa0` (core `Fa0/11`) | 10.10.99.12 | SMTP, POP3 |
| `CALL-AGENT` | `Fa0` (core `Fa0/12`) | 10.10.99.10 | central IP emulada (VLAN 40) |

**El `.1` de la VLAN 99 cambió de dueño.** En AE1 lo tenía la SVI del core; en AE2 lo tiene la
subinterfaz `Gi0/0.99` del router, y el core pasó a `.2`. Los 10 switches de acceso y el core
reciben `ip default-gateway 10.10.99.1`, que antes no hacía falta.

---

## 4. Enlaces punto a punto

| Enlace | Extremo A | Extremo B | Subnet | Cambió en AE2 |
|---|---|---|---|---|
| core ↔ router inter-VLAN | `SW-CORE-MDF` `Gi0/2` (trunk) | `R1-INTERVLAN` `Gi0/0` | 7 VLANs | **nuevo** |
| router inter-VLAN ↔ firewall | `R1-INTERVLAN` `Gi0/1` = 172.16.0.1/30 | `ASA5505` `Gig0/1` (inside) = 172.16.0.2/30 | 172.16.0.0/30 | **nuevo** (el .1/.2 se invierten) |
| firewall ↔ router de borde | `ASA5505` `Gig0/0` (outside) = 172.16.1.1/30 | `R1-EDGE` `Gi0/0` = 172.16.1.2/30 | 172.16.1.0/30 | no |
| router de borde ↔ carrier A | `R1-EDGE` `Gi0/1` = 203.0.113.2/29 | `ISP-A` `Fa0/0` = 203.0.113.1/29 | 203.0.113.0/29 | no |
| router de borde ↔ carrier B | `R1-EDGE` `Gi0/2` = 198.51.100.2/29 | `ISP-B` `Fa0/0` = 198.51.100.1/29 | 198.51.100.0/29 | no |
| carrier A ↔ host | `ISP-A` `Fa0/1` = 192.168.101.1/24 | `PC-ISP-A` = 192.168.101.10/24 | 192.168.101.0/24 | no |
| carrier B ↔ host | `ISP-B` `Fa0/1` = 192.168.102.1/24 | `PC-ISP-B` = 192.168.102.10/24 | 192.168.102.0/24 | no |

El enlace `SW-CORE-MDF Fa0/9` ↔ `ASA5505 Gig0/1` de AE1 **se elimina**: el firewall ahora
cuelga del router de interconexión. `Fa0/9` del core queda libre y reservado.

Los rangos `203.0.113.0/24` y `198.51.100.0/24` son los bloques de documentación de la RFC 5737:
no se rutean en Internet, así que el laboratorio es seguro.

---

## 5. Estáticos de acceso

Sin cambios respecto de AE1: la dotación no cambia, y por lo tanto tampoco los estáticos.

| Rango | Equipos | Modo |
|---|---|---|
| 10.10.30.11 – 10.10.30.43 | 33 cámaras IP | estática, una por puerto según `03_MAPA_PUERTOS_AE2.csv` |
| 10.10.50.11 – 10.10.50.24 | 14 AP Wi-Fi | estática |
| 10.10.10.51 – 10.10.10.53 | 3 impresoras de Administración | estática |
| 10.10.11.31 / .41 / .51 / .61 | 1 impresora por edificio | estática |
| 10.10.20.51 | 1 impresora de Producción | estática |

Dentro de cada VLAN, los estáticos se dejan después de la .50 para no pisar el rango de DHCP
(`.100–.199`) ni el gateway (`.1`) ni las SVI de los switches (`.21–.30`).

---

## 6. DHCP

El servidor DHCP es ahora el **router `R1-INTERVLAN`**, que es a la vez el gateway de las 7 VLANs
y tiene una subinterfaz en cada una. Los mismos 4 pools de AE1, con los mismos rangos:

| Pool | Subred | Rango | Excluidos | Opciones |
|---|---|---|---|---|
| `V10` | 10.10.10.0/24 | .100 – .199 | .1 – .59 | gw 10.10.10.1, DNS 10.10.99.11 / .12, dominio `papelmisionero.local` |
| `V11` | 10.10.11.0/24 | .100 – .199 | .1 – .59 | gw 10.10.11.1, mismo DNS y dominio |
| `V20` | 10.10.20.0/24 | .100 – .199 | .1 – .59 | gw 10.10.20.1, mismo DNS y dominio |
| `V40` | 10.10.40.0/24 | .100 – .199 | .1 – .59 | gw 10.10.40.1, mismo DNS y dominio, **más `option 129 ip 10.10.99.10`** |

`option 129` es lo que hace que los teléfonos IP se registren solos contra la central: es el
mecanismo real de Cisco (auto-registro por DHCP) y el que permite probar la telefonía sin tocar
la configuración de cada teléfono.

**Por qué no hace falta `ip helper-address`.** El relay DHCP existe cuando el servidor está en
**una sola** VLAN y tiene que contestar por las demás. Acá el servidor tiene su propia
interfaz dentro de cada VLAN, así que el pedido del cliente llega a una subinterfaz que ya está
en esa VLAN. Si algún día el DHCP se moviera a `SRV-ARCHIVOS` (10.10.99.11), ahí sí habría que
agregar `ip helper-address 10.10.99.11` en las 7 subinterfaz. Queda anotado en el archivo de
configuración para que quede claro que la decisión es consciente.

---

## 7. Tabla de rutas

| Equipo | Destino | Siguiente salto | Interfaz de salida | Motivo |
|---|---|---|---|---|
| `R1-INTERVLAN` | 10.10.10.0/24 … 10.10.99.0/24 | — (directamente conectadas) | `Gi0/0.X` | las 7 VLANs, una subinterfaz cada una |
| `R1-INTERVLAN` | 172.16.0.0/30 | — | `Gi0/1` | enlace al firewall |
| `R1-INTERVLAN` | 0.0.0.0/0 | 172.16.1.1 | `Gi0/1` | default hacia el firewall perimetral |
| `SW-CORE-MDF` | — | — | — | **L2 puro: no tiene ninguna ruta** |
| `SW-ADM-A` … `SW-BASCU` | — | — | — | **L2 puros: sólo `ip default-gateway 10.10.99.1`** |
| `ASA5505` | 10.10.0.0/16 | 172.16.0.1 | `Gig0/1` | la red interna vive detrás del router inter-VLAN (antes: detrás del core) |
| `R1-EDGE` | 10.10.0.0/16 | 172.16.1.1 | `Gi0/0` | toda la planta detrás del firewall |
| `R1-EDGE` | 0.0.0.0/0 | 203.0.113.1 | `Gi0/1` | carrier A, ruta principal |
| `R1-EDGE` | 0.0.0.0/0 | 198.51.100.1 | `Gi0/2` | carrier B, **distancia administrativa 20** (respaldo) |
| `ISP-A` / `ISP-B` | 0.0.0.0/0 | 203.0.113.2 / 198.51.100.2 | `Fa0/0` | volver a la planta |

**El router no necesita ninguna ruta estática para las VLANs**: son redes directamente
conectadas a sus subinterfaz. Ése es el beneficio concreto de haber movido el gateway.

Y como el core es L2, **tampoco tiene rutas**: no puede haber un bucle de reenvío porque el core
no reenvía nada entre subredes. Todo el reenvío pasa por un único equipo.

---

## 8. NAT y servicios publicados

Sin cambios respecto de AE1: la salida a Internet y los servicios publicados siguen siendo del
`R1-EDGE` y del `ASA5505`, que quedaron igual.

| Equipo | Regla | Efecto |
|---|---|---|
| `R1-INTERVLAN` | — | **no hace NAT**: es el gateway interno, no el borde |
| `R1-EDGE` | `ip nat inside source list RED-LOCAL overload` sobre `Gi0/1` y `Gi0/2` | toda la planta sale a Internet por el carrier que esté activo, con PAT |
| `ASA5505` | `nat (inside,outside) source dynamic NAT-OUT interface outside` | salida de la red interna al carrier |
| `ASA5505` | `static (inside,outside) tcp 10.10.99.11 80 203.0.113.3 80` | publica el servidor de archivos por web |
| `ASA5505` | `static (inside,outside) tcp 10.10.99.11 21 203.0.113.3 21` | publica el servidor de archivos por FTP |
| `ASA5505` | `fixup protocol dns maximum 512` | inspección de DNS |
| `ISP-A` / `ISP-B` | PAT en el carrier | permite que el host externo responda y sea alcanzable desde la planta |

El camino completo de una PC de Guardias a Internet queda así, y conviene saberlo de memoria
para la defensa:

```
PC-GUA-01 (V11) → SW-GUARD Gi0/1 → core Fa0/5 → core Gi0/2 → R1-INTERVLAN Gi0/0.11
  → default por Gi0/1 → ASA5505 (NAT) → R1-EDGE (PAT) → ISP-A → Internet
```

---

## 9. Seguridad de la administración

- Los 11 switches y los 2 routers tienen `enable secret` (hash tipo 5) y `username netadmin
  privilege 15`.
- La consola y las vty exigen clave; las vty **sólo aceptan SSH** (`transport input ssh`).
- El firewall deja la administración por SSH únicamente desde la red 10.10.99.0/24
  (`ssh 10.10.99.0 255.255.255.0 management`) y desactiva el servidor HTTP de administración.
- El acceso remoto es por VLAN 99: es la única forma de administrar los switches sin exponer
  nada a la red de datos de los usuarios.
- **Todos los switches declaran `ip default-gateway 10.10.99.1`.** Sin esa línea el equipo no
  responde al ping de control ni acepta el SSH, aunque tenga su SVI con la IP correcta: es el
  error más común al montar AE2, y por eso `verificar_ae2.py` lo chequea en los 10.
