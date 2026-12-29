# 14 — Adaptador a tu versión de Packet Tracer

Este documento es para **tu** Packet Tracer, no para el de tu compañero. Verificado contra la
tuya: **Cisco Packet Tracer 9.0.0**, instalado como AppImage en `/opt/pt/`, y el `.deb 9.0` de
Descargas es el que lo instaló.

Sirve para dos cosas:

1. **Elegir bien los equipos de la paleta**, para que las 16 configuraciones del kit se peguen sin
   un solo `invalid input`.
2. **Corregir dos instrucciones que estaban mal** en el kit, y que se explican en la sección 6.

> **El kit no se adapta a tu versión: se adapta tu versión al kit.** Los archivos de
> configuración usan los nombres de puerto del `3560-24PS` y del `2911`, que son los que muestra
> Packet Tracer 9.0.0. Sólo hace falta tocar algo si elegís otro modelo, y la sección 5 explica
> cómo.

---

## 1. Comprobar tu versión

En la interfaz: **Help → About**. Tiene que decir `9.0.0`.

Si dice otra cosa (por ejemplo `8.2` o `7.5`), este documento igual te sirve, pero la sección 2
manda: **elegí los modelos con los nombres que aparecen ahí**, y después hacé el chequeo de la
sección 3, que es la única fuente de verdad. Los nombres de puerto pueden haber cambiado entre
versiones y no hay forma de adivinarlo.

---

## 2. Los modelos que tenés que elegir de la paleta

Esta es la parte que hay que hacer bien, porque de acá depende que todo lo demás funcione.

### 2.1 Los 6 modelos del kit

| Equipo del kit | Nombre exacto en la paleta de PT | Menú | Cant. |
|---|---|---|---|
| `SW-CORE-MDF` | **`3560-24PS`** | Network Devices → Switches | 1 |
| los 10 switches de acceso | **`3560-24PS`** | Network Devices → Switches | 10 |
| `R1-INTERVLAN` | **`2911`** | Network Devices → Routers | 1 |
| `R1-EDGE` | **`2911`** | Network Devices → Routers | 1 |
| `ASA5505` | **`ASA 5505`** | Security → Firewalls | 1 |
| `ISP-A`, `ISP-B` | **`Router-PT`** | Network Devices → Routers | 2 |
| `SRV-ARCHIVOS`, `SRV-CORREO` | **`Server-PT`** | End Devices | 2 |
| los 41 PC y los 2 hosts de Internet | **`PC-PT`** | End Devices | 43 |
| los 39 teléfonos | **`7960`** | End Devices | 39 |
| las 8 impresoras | **`Printer-PT`** | End Devices | 8 |
| las 33 cámaras | **`PT-Camera`** | IoT Devices (o End Devices) | 33 |
| los 14 AP | **`AccessPoint-PT`** | Wireless Devices | 14 |
| `CALL-AGENT` | **`Call Agent`** | End Devices (ver §8) | 1 |

Los cuatro que **no admiten sustituciones** son `R1-INTERVLAN`, `R1-EDGE`, `ASA5505` y
`CALL-AGENT`: no los reemplaces por nada. El `2911` y el `ASA 5505` tienen un modelo fijo por
requisito del kit (el router de la consigna 6 necesita 3 puertos gigabit, y el firewall necesita
`Gig0/0` y `Gig0/1`).

### 2.2 El catálogo oficial de switches, para que sepas qué hay

Esta es la lista completa de Packet Tracer 9.0.0, de la documentación oficial:

| Modelo | Puertos | PoE | Módulos agregables | ¿Sirve para el kit? |
|---|---|---|---|---|
| `3560-24PS` | 24 Fa + 2 Gi | **sí** | **no** | **sí — el que usa el kit** |
| `3650-24PS` | 24 Fa + 2 Gi | sí | sí (SFP) | sí, con adaptación de puertos (§5) |
| `Switch-PT` | 6 slots | no | sí | sí, con adaptación |
| `2960-24TT` | 24 Fa + 2 Gi | no | no | sirve, pero **sin PoE**: los teléfonos, cámaras y AP no reciben alimentación |
| `2950-24`, `2950T-24` | 24 Fa | no | no | no sirve: sin Gi y sin PoE |
| `IE2000`, `IE-3400`, `IE-9320` | industriales | según modelo | sí | no: la numeración de puertos es otra |
| `Bridge-PT` | — | — | — | no |

**El 3560-24PS es el único switch del catálogo que cumple las dos condiciones del kit a la vez:
24 puertos FastEthernet **con PoE** y 2 puertos GigabitEthernet para los uplinks.** Por eso está
elegido, y no por costumbre.

---

## 3. Cómo leer los nombres de puerto de tu versión (2 minutos)

Este paso es el que evita todos los errores. Antes de cablear nada, hacé un switch y un router
de prueba y mirá qué nombres exponen.

### 3.1 El switch

Arrastrá un `3560-24PS` a un lugar vacío, abrilo en **CLI**, y hacé:

```
   show ip interface brief
```

**Esperado:**

```
   Interface              IP-Address      OK? Method Status                Protocol
   Vlan1                  unassigned      YES NVRAM  administratively down down
   FastEthernet0/1        unassigned      YES unset  up                    up
   FastEthernet0/2        unassigned      YES unset  up                    up
   ...
   FastEthernet0/24       unassigned      YES unset  up                    up
   GigabitEthernet0/1     unassigned      YES unset  up                    up
   GigabitEthernet0/2     unassigned      YES unset  up                    up
```

Y también, para ver los puertos de acceso tal como los muestra la pantalla:

```
   show interfaces status
   show interfaces description
```

**Si tu versión muestra `Fa0/1` en vez de `FastEthernet0/1` y `Gi0/1` en vez de
`GigabitEthernet0/1`, no hay nada que adaptar**: el IOS acepta las dos formas y el kit usa la
corta. La abreviatura es sólo cuestión de la columna de ancho de la consola.

### 3.2 El router

Arrastrá un `2911`, abrilo en CLI, y hacé:

```
   show ip interface brief
```

**Esperado:** exactamente tres líneas de GigabitEthernet, `GigabitEthernet0/0`, `0/1` y `0/2`
(abreviable `Gi0/0`, `Gi0/1`, `Gi0/2`), más `Embedded-Service-Engine0/0` que no se usa.

El kit usa los tres: `Gi0/0` al core, `Gi0/1` al firewall, `Gi0/2` libre. **Si tu 2911 no expone
tres, no sigas: te falta un puerto y el diseño no cierra.** Es el único equipo del kit donde
importa elRecuento exacto.

### 3.3 El firewall

```
   ASA# show version
   ciscoasa# show ip interface brief
```

**Esperado:** el `ASA 5505` de Packet Tracer expone `GigabitEthernet0/0` y `GigabitEthernet0/1`
(abreviables `Gig0/0` y `Gig0/1`), que es lo que usa `configs/ASA5505.txt`. En la pantalla del
equipo los dos puertos pueden aparecer como **Port 1** y **Port 2**: es la misma cosa, sólo el
nombre del panel.

> **Aviso importante, y es una divergencia de Packet Tracer, no un error del kit.** El ASA 5505
> real es un appliance adaptativo: tiene 8 puertos Ethernet de **capa 2** y su configuración
> verdadera se hace sobre interfaces VLAN lógicas (`interface vlan 1`, `interface vlan 2`),
> asignando después los puertos físicos a cada VLAN. **Packet Tracer no modela eso**: modela un
> firewall en modo ruteado, donde cada puerto lleva su IP. Por eso `configs/ASA5505.txt` pone la
> IP directo en `Gig0/0` y `Gig0/1`, y eso funciona en la herramienta pero no es un ASA 5505 real.
> Si te lo preguntan en la defensa, esa diferencia es justamente la respuesta: **decí que la
> herramienta modela el firewall en modo ruteado y que el appliance real se configuraría con
> SVI**. Está anotado también en `02_PLAN_DATOS_AE2.md`.

### 3.4 La anotación que hay que dejar

Cuando termines el chequeo, anotá en un papel los tres datos:

| Dato | Anotá |
|---|---|
| Puertos FastEthernet del 3560-24PS | hasta el `Fa0/24` (o hasta el `Fa0/23` si tu versión tiene uno menos) |
| Uplinks del 3560-24PS | `Gi0/1` y `Gi0/2`, o el nombre que muestre |
| Gigabit del 2911 | `Gi0/0`, `Gi0/1`, `Gi0/2` |

Con esos tres números estás en condiciones de cablear sin sorpresas.

---

## 4. Tabla de equivalencias de nombres

Sólo las renumeraciones que existen de verdad en Packet Tracer. La de la izquierda es la que usa
el kit; la de la derecha es la que podrías encontrar.

| En el kit | Equivalente en otro modelo | Dónde aparece | Hay que adaptar |
|---|---|---|---|
| `Fa0/1` … `Fa0/24` | `FastEthernet0/1` … `0/24` | todos los switches | **no** (es la misma) |
| `Gi0/1`, `Gi0/2` | `GigabitEthernet0/1`, `0/2` | 3560-24PS, 2960-24TT | **no** (es la misma) |
| `Gi0/1`, `Gi0/2` | `GigabitEthernet1/0/1`, `1/0/2` | **3650-24PS** | **sí** |
| `Gi0/0`, `Gi0/1` | `g0/0`, `g0/1` | 2960-24TT | **no** (es la misma) |
| `Gi0/0`, `Gi0/1` (routers) | `GigabitEthernet0/0` | 2911 | **no** (es la misma) |
| `Gi0/0`, `Gi0/1` (routers) | `g0/0`, `g0/1` | 1941, 2801, 2911 | **no** (es la misma) |
| `Fa0/0`, `Fa0/1` (carriers) | `FastEthernet0/0`, `0/1` | `Router-PT` | **no** (es la misma) |
| `Fa0/x` (accesos) | `f0/x` | 2950, 2950T | **no** (es la misma) |
| `Gig0/0`, `Gig0/1` (ASA) | `Ethernet0/0`, `0/1` | ASA 5505 real, no PT | **no aplica** (ver §3.3) |

**La regla que hay que tener clara antes de hacer cualquier reemplazo:** los nombres de interfaz
del kit aparecen en cuatro lugares distintos de cada archivo, y **sólo uno de ellos es el
nombre de la interfaz física**:

```
   interface Gi0/1                     ← ÉSTE se renombra
    description ... Gi0/1 ...          ← la description es texto: se puede dejar
   interface Gi0/0.10                  ← subinterfaz del router: NO se toca
    encapsulation dot1Q 10
    ip address 10.10.10.1 255.255.255.0
```

Las subinterfaz del `R1-INTERVLAN` (`Gi0/0.10` … `Gi0/0.99`) dependen de que la física se llame
`Gi0/0`, y son la consigna 6: **no se renombran, no se renumeran y no se tocan**. Si sólo
adaptás el core y los switches, el router queda como está y todo funciona.

---

## 5. Procedimiento de adaptación, si hace falta

Sólo hace falta si elegiste un modelo distinto al `3560-24PS`, y en la práctica casi nunca hace
falta. El caso real es el `3650-24PS`, que se elige para poder mostrar fibra de verdad.

### Paso 5.1 — Adaptar antes de cablear, no después

Hacé la adaptación **antes** de cablear y antes de pegar ninguna configuración. Si ya cableaste,
deshacé los cables de los puertos renumerados: renumerar un puerto con un cable puesto deja la
conexión colgando del puerto viejo.

### Paso 5.2 — El reemplazo

Para el `3650-24PS`, el reemplazo es de prefijo y sólo de los uplinks. Con un editor de texto
sobre los 11 archivos de switch:

```
   Gi0/1        →  GigabitEthernet1/0/1
   Gi0/2        →  GigabitEthernet1/0/2
   Fa0/         →  FastEthernet0/
```

En la línea de comando, sobre los archivos `configs/SW-*.txt`:

```bash
cd AE2_Resolucion/configs
sed -i 's|interface Gi0/1|interface GigabitEthernet1/0/1|g; \
        s|interface Gi0/2|interface GigabitEthernet1/0/2|g; \
        s|interface Fa0/|interface FastEthernet0/|g' SW-*.txt
```

**El `interface ` del patrón es lo que protege las subinterfaz del router.** Si dejás
`s|interface Gi0/0/|...` sin el `interface ` inicial, rompés los archivos del router. Y en los
archivos de switch nunca hay subinterfaz, pero en `R1-INTERVLAN` sí: **nunca corras esto sobre
`R1-INTERVLAN.txt`**.

### Paso 5.3 — Reetiquetar el mapa de puertos

`03_MAPA_PUERTOS_AE2.csv` y `05_ETIQUETAS_AE2.csv` tienen la columna `puerto_switch` con `Fa0/x`.
Si renumeraste, esa tabla tiene que seguir al switch real, o las descripciones que vas a pegar
no van a coincidir con el puerto. Editá sólo la columna del switch, no las de las etiquetas (el
número de etiqueta es el número de puerto, y si el puerto pasó a `FastEthernet0/14` el número
sigue siendo 14).

### Paso 5.4 — Verificar

```
   python3 tools/verificar_ae2.py
```

El script cruza el mapa de puertos, los archivos de configuración, el cableado, las etiquetas y la
matriz de trunks, y **falla si alguna interfaz del mapa no existe en la configuración**. Ese es
el mecanismo de detección: si adaptaste mal, el verificador te lo dice con el nombre exacto del
puerto que falta.

Después, un chequeo manual en el switch:

```
   show running-config | include ^interface
   show interfaces description
```

Las descripciones tienen que mostrar el mismo nombre de puerto que el `show interfaces`.

---

## 6. Las dos correcciones al kit

Esta sección está para que sepas qué cambió y por qué. Las dos instrucciones estaban en el
material anterior y **no eran correctas** para Packet Tracer 9.0.0.

### Corrección 1 — El módulo `PT-SWITCH-NM-1F` no existe

Lo que decía el kit antes:

> *«Para ver de verdad la fibra, agregá el módulo `PT-SWITCH-NM-1F` desde Physical → Modules.»*

Por qué no sirve: en la documentación oficial, los módulos del `Switch-PT` son
`PT-SWITCH-NM-1CE`, `PT-SWITCH-NM-1CFE`, `PT-SWITCH-NM-1CGE`, `PT-SWITCH-NM-1FFE` y
`PT-SWITCH-NM-1FGE`. **No hay ningún `PT-SWITCH-NM-1F`.** Y además el `3560-24PS` —el switch que
usa el kit— aparece en la misma documentación con la frase *"It does not support add-in
modules"*: no acepta ningún módulo. O sea, la instrucción fallaba por partida doble.

**Lo correcto, con los nombres exactos de la paleta:**

| Camino | Modelo | Módulo | Puerto resultante | Adaptar configs |
|---|---|---|---|---|
| **recomendado** | `3650-24PS` | `GLC-LH-SMD` (SFP 1000BASE-LX/LH óptico) | `GigabitEthernet1/0/1` | sí (§5) |
| alterno | `Switch-PT` | `PT-SWITCH-NM-1FGE` (o `-1FFE` a FastEthernet) | `Gi0/1` | no |

En los dos casos: *Physical → Modules* para agregar el módulo, y un cable **Fiber** entre los dos
extremos. El `3650-24PS` es la opción preferible porque es un switch Cisco real con PoE, así que
el resto del diseño no se toca; lo único que hay que adaptar son los dos nombres de uplink.

**En qué enlaces conviene mostrar la fibra.** Con 9 enlaces de campo saliendo del core no se
pueden poner todos en fibra (sólo 2 uplinks por switch), y no hace falta: eligen los dos pares con
traza separada, que son los que defended la consigna 2. `D-05` + `D-06` (Guardias) y
`D-08` + `D-09` (Básculas). Ahí se ve que son dos cables distintos por trazas distintas, que es
justo lo que se quiere demostrar.

### Corrección 2 — En Packet Tracer no hay switch de 48 puertos

Lo que decía el kit antes:

> *«Si tu Packet Tracer tiene un modelo de 48p con PoE+ (por ejemplo `Cisco 3560-48PS`),
> reemplazá los dos bancos por un solo switch.»*

Por qué no aplica: el catálogo oficial de PT 9.0.0 tiene diez modelos de switch
(`2960-24TT`, `Switch-PT`, `3560-24PS`, `3650-24PS`, `IE2000`, `Bridge-PT`, `2950-24`,
`2950T-24`, `IE-3400`, `IE-9320`) y **ninguno tiene 48 puertos**. La condición que ponía el kit
nunca se cumple.

**Consecuencia, y para el lado bueno:** los dos bancos de Administración y de Producción no son
un rodeo por limitación de la herramienta, son la única representación posible. Y eso no debilita
el uplink del banco B: el enlace `NF-03` que cierra el anillo 1 se justifica por la **consigna
2**, como redundancia de equipo dentro del rack del MDF. En la instalación real, ese cable va al
mismo switch de 48 puertos. Si te preguntan por qué Administración y Producción están divididas
en dos, la respuesta es «porque Packet Tracer no tiene un switch de 48 puertos», y esa es una
razón técnica, no unarary hunter.

---

## 7. Verificación de que la adaptación quedó bien

Cuatro comandos, después de pegar las configuraciones. Con esto se sabe que tu versión y el kit
hablan el mismo idioma.

```
   SW-CORE-MDF# show cdp neighbors
```

**Esperado:** 16 vecinos — 12 uplinks de switch (`SW-GUARD` y `SW-BASCU` duplicados, que son los
pares redundantes), `R1-INTERVLAN` y los 3 servidores. Si un nombre de puerto quedó mal
adaptado, el vecino no aparece.

```
   SW-CORE-MDF# show ip interface brief
```

**Esperado: una sola línea de IP**, `Vlan99  10.10.99.2  up  up`. Ni una SVI de datos, ni
`ip route`. Es la prueba de que el core quedó como L2 puro.

```
   R1-INTERVLAN# show ip interface brief
```

**Esperado:** `Gi0/0` como `unassigned` y `up/up`, más las 7 subinterfaz
(`Gi0/0.10` … `Gi0/0.99`) con sus direcciones y `up/up`.

```
   SW-ACPIO# show interfaces trunk
```

**Esperado:** el `Gi0/1` (o el nombre que muestre tu versión) con `11,30,40,50,99`, y **sin** la
999 en la lista de permitidas.

Y el control de cables, que es el que más rápido delata un nombre mal adaptado:

```
   SW-CORE-MDF# show interfaces status | include connected
```

---

## 8. Los tres equipos que hay que confirmar en tu paleta

El catálogo oficial de end devices que se puede consultar por web **no lista** el Call Agent, la
PT-Camera ni el AccessPoint-PT, ni el ASA 5505. Eso **no significa que tu Packet Tracer no los
tenga**: esa página es un catálogo parcial y omite los equipos de la paleta de Categorías.

Antes de cablear los 135 equipos finales, confirmá estos tres en tu interfaz:

| Equipo | Dónde mirarlo | Si no está |
|---|---|---|
| **Call Agent** | End Devices, o *User Devices* en versiones nuevas | Ver `configs/CALL_AGENT.md` §3, punto 5: el procedimiento alternativo ya está escrito. Consiste en configurar la extensión a mano en el `7960` y aceptar que sólo se pruebe el alcance de la VLAN 40 y la alimentación PoE (ping del teléfono al gateway, y consumo en `show power inline`). La planilla de extensiones queda igual de válida para el informe. |
| **PT-Camera** | IoT Devices | Sustituible por `WirelessEndDevice-PT` o por un `Server-PT` con la IP fija: la consigna no pide streaming de video, sólo que la VLAN 30 esté segmentada. |
| **AccessPoint-PT** | Wireless Devices | El AP es lo único que **necesita** IEEE 802.11 para funcionar, así que si tu versión no lo tiene, se puede modelar con un `WirelessEndDevice-PT` que tenga el módulo `PC-HOST-NM-1W`. |

Ojo con esto último: es la única sustitución del kit que **cambia el comportamiento**, porque
un AP de Packet Tracer necesita un SSID y un canal configurados y un cliente inalámbrico
asociado. Si lo reemplazás por un dispositivo con cable, la VLAN 50 sigue funcionando yendo por cobre,
pero no hay asociación Wi-Fi que demostrar. Si podés usar el `AccessPoint-PT`, usalo: es la
única forma de probar de verdad la VLAN 50, que es la que transporta las SSIDs.

---

## 9. Lista de control rápida

Antes de cablear, las 6 cosas de este documento:

- [ ] La versión dice `9.0.0`
- [ ] El switch elegido es `3560-24PS` (el único con 24 Fa + 2 Gi + PoE)
- [ ] El router elegido es `2911` y expone **tres** GigabitEthernet
- [ ] El firewall elegido es `ASA 5505` y expone `Gig0/0` y `Gig0/1`
- [ ] `show ip interface brief` en un switch de prueba y en un router de prueba, anotado
- [ ] El Call Agent, la PT-Camera y el AccessPoint-PT están en la paleta

Si las seis están OK, **las 16 configuraciones del kit se pegan sin modificar nada**, y seguí con
`09_GUIA_ARMADO_AE2.md`.
