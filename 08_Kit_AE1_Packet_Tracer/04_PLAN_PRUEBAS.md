# 04 — Plan de pruebas y puesta en servicio

Secuencia de verificación de la topología de Packet Tracer. Cada bloque indica **qué ejecutar**,
**dónde** y **qué resultado tiene que aparecer**. Hacé una captura de pantalla de cada bloque:
son la evidencia de que la red funciona.

Credenciales: `enable` = `PapelMisionero2026`, usuario `netadmin` / `N3t4dm1n`.

---

## Paso 0 — Estado de la topología antes de configurar

En Packet Tracer, con la red cableada y todavía sin configuraciones:

- No hay VLANs creadas, así que los enlaces del backbone aparecen como **trunks con la VLAN 1**.
- Los switches de acceso no tienen SVI, así que todavía no se puede hacer SSH a ninguno.
- Los equipos finales muestran la interfaz sin protocolo y sin IP.

Si eso es lo que ves, seguí con el paso 1.

---

## Paso 1 — VLANs y base de datos de VLANs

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

**Esperado:** en cada switch de acceso, una línea por uplink con la lista de VLANs permitidas
exactamente como en la matriz de trunks de `06_TABLA_PUERTOS.md`. Ningún trunk debe incluir la
999, que es sólo el nativo. El tronco interno entre bancos (`Gi0/2` ↔ `Gi0/1` de Administración y
de Producción) también tiene que aparecer, aunque no llegue al core.

---

## Paso 2 — Ruteo entre VLANs en el core

En `SW-CORE-MDF`:

```
show ip interface brief
```

**Esperado:** `Vlan10`, `Vlan11`, `Vlan20`, `Vlan30`, `Vlan40`, `Vlan50` y `Vlan99` **up/up**,
con las direcciones de la tabla de `02_PLAN_DATOS.md` (10.10.10.1, 10.10.11.1, 10.10.20.1,
10.10.30.1, 10.10.40.1, 10.10.50.1, 10.10.99.1), y `Fa0/9` con 172.16.0.2/30.

```
show ip route
```

**Esperado:** una ruta `C` por cada una de las 7 subredes y una `S*` `0.0.0.0/0` vía
`172.16.0.1`. **No debe haber rutas estáticas por VLAN**: el core es el gateway y las subredes
están directamente conectadas.

---

## Paso 3 — Conectividad entre VLANs (el test que más rinde en la defensa)

Desde un PC de **Administración** (VLAN 10), por ejemplo `PC-ADM-01`:

```
ping 10.10.11.1        -> gateway de Datos Generales
ping 10.10.20.1        -> gateway de Producción
ping 10.10.30.1        -> gateway de CCTV
ping 10.10.40.1        -> gateway de VoIP
ping 10.10.50.1        -> gateway de Wi-Fi
ping 10.10.99.1        -> el propio core
```

Después, desde un PC de **Producción** (VLAN 20) hacia un PC de **Acopio** (VLAN 11):

```
ping 10.10.11.100      -> otra VLAN, otro edificio
```

**Esperado:** todas las respuestas con secuencia. Si algo falla, el problema casi nunca es la
VLAN: revisá que el trunk del switch de acceso tenga la VLAN en su lista de permitidas y que el
equipo final esté en el puerto correcto según `03_MAPA_PUERTOS.csv`.

Ojo con los dos bancos: un PC de Administración que está en `SW-ADM-B` (por ejemplo
`TEL-ADM-07` o `IMPR-ADM-01`) depende del troncal interno. Si esos equipos no responden pero los
de `SW-ADM-A` sí, el problema es el uplink de `SW-ADM-B` o el troncal, no las VLANs.

---

## Paso 4 — DHCP en datos y voz

Desde un PC con DHCP (por ejemplo `PC-PROD-01`):

```
ipconfig
```

**Esperado:** `10.10.20.10x`, máscara 255.255.255.0, gateway 10.10.20.1, servidor DNS
10.10.99.11 y 10.10.99.12.

Repetir en un PC de Acopio (debe dar 10.10.11.x) y en uno de Administración (10.10.10.x).
Un PC mal asignado a otra VLAN se ve enseguida: si un PC de Producción toma 10.10.11.x, está
cableado en el puerto equivocado.

En `SW-CORE-MDF`:

```
show ip dhcp binding
show ip dhcp pool
```

**Esperado:** las leases activas y los 4 pools (`V10`, `V11`, `V20`, `V40`) con su rango
`.100 – .199` y sus exclusiones.

---

## Paso 5 — VLAN de voz en los puertos de los puestos de trabajo

En cualquier switch de acceso:

```
show interfaces status
```

**Esperado:** los puertos de PC y de teléfono en `connected` y con la VLAN correcta asignada;
los puertos de impresora, cámara y AP también `connected`.

```
show interfaces switchport
```

**Esperado:** el puerto de datos de un puesto con `Access Mode: ACCESS`, `Access VLAN: 10` (o 11,
o 20) y `Voice VLAN: 40`. Los puertos de cámara deben mostrar `Access VLAN: 30` y **sin** voz;
los de AP, `Access VLAN: 50`; los de impresora, la VLAN de datos del edificio.

Este bloque es el que demuestra que la segmentación de la Tabla II está realmente aplicada
puerto por puerto.

---

## Paso 6 — Alimentación PoE+

En cualquier switch de acceso:

```
show power inline
show power inline detail | include Fa0/
```

**Esperado:** los puertos de teléfono, cámara y AP con `Power Good` y el consumo asignado; los
puertos de PC e impresora con `Admin off` (así los configuramos, `power inline never`), porque
no son dispositivos PoE.

El presupuesto total del 3560-24PS es de 370 W. El caso peor es Producción, con 5 teléfonos +
10 cámaras + 4 AP = 19 dispositivos PoE repartidos en dos bancos: tiene que consumir mucho menos
que el presupuesto. Si un puerto aparece `faulty`, revisá que el cable del patch panel esté bien
y que el equipo acepte PoE.

---

## Paso 7 — Redundancia de Guardias de Seguridad

En `SW-CORE-MDF`:

```
show spanning-tree
```

**Esperado:** `This bridge is the root` y el `Root ID` con prioridad 4096.

```
show spanning-tree vlan 11
```

**Esperado:** en la sección de puertos, el `Fa0/5` (uplink de `SW-GUARD`) en rol `Root` y el
`Fa0/6` (enlace redundante) en rol `Altn` (alterno/bloqueado), por el `cost` más alto que le
pusimos del lado del switch.

### 7.1 Prueba de corte del enlace principal

Ésta es la prueba de redundancia que pide el informe.

1. En `SW-GUARD`, en el uplink principal:
   ```
   interface Gi0/1
    shutdown
   ```
2. Esperá 3 o 4 segundos y volvé a mirar `show spanning-tree vlan 11` desde el core.
3. **Esperado:** el enlace de `Fa0/6` pasó de `Altn` a `Root` y la red sigue operativa.
4. Verificá que un equipo de Guardias sigue con conectividad: desde `PC-GUARD-01` hacé
   `ping 10.10.99.1` y `ping 10.10.10.1` (un PC de Administración, otra VLAN y otro edificio).
5. Reponé el enlace:
   ```
   interface Gi0/1
    no shutdown
   ```
6. **Esperado:** la red vuelve al estado original, con `Fa0/5` como `Root` otra vez.

Este ciclo es la demostración de la "ruta redundante con traza físicamente separada" de la
Tabla I del informe. Guardá capturas de los tres momentos.

---

## Paso 8 — Telefonía IP

Seguí `configs/CALL_AGENT.md` para configurar la central y registrar los teléfonos. Después:

- Desde un teléfono de **Acopio**, llamá a un teléfono de **Producción**. **Esperado:** timbre y
  llamada con audio entre edificios, lo que prueba que la VLAN 40 y el trunk funcionan de punta a
  punta.
- En `SW-CORE-MDF`: `show ip dhcp binding` debe mostrar leases en la subred 10.10.40.0/24, una
  por teléfono registrado.

---

## Paso 9 — Salida a Internet por los dos carriers

9.1 Verificá la ruta activa en el router de borde:

```
show ip route 0.0.0.0
```

**Esperado:** dos rutas `S*` a `0.0.0.0/0`; la activa es la de `203.0.113.1` (carrier A). La de
`198.51.100.1` aparece con distancia administrativa 20: está instalada como respaldo.

9.2 Desde un PC de la planta, por ejemplo `PC-ACPIO-01`:

```
ping 192.168.101.10
```

**Esperado:** respuesta. Eso prueba el camino completo: PC → switch de acceso → fibra al core →
firewall → router de borde → NAT → carrier A → host externo.

9.3 Conmutación entre carriers:

```
! en R1-EDGE
interface Gi0/1
 shutdown
```

Esperá unos segundos y repetí el `ping 192.168.101.10`: **esperado** falla (el carrier A está
caído) mientras que `ping 192.168.102.10` **sigue respondiendo**, porque la ruta flotante tomó
el carrier B. Reponé con `no shutdown` y volvé a probar el primero.

9.4 El servicio publicado por el firewall:

```
! en un PC de la planta
ftp 203.0.113.3
```

**Esperado:** el servidor de archivos publicado con la IP del carrier A. Es la demostración de la
sección de servicios publicados del informe.

---

## Paso 10 — Servicios del MDF

Desde un equipo de la VLAN 99 (o cualquier PC de la planta):

```
ping 10.10.99.10      -> central IP
ping 10.10.99.11      -> servidor de archivos
ping 10.10.99.12      -> servidor de correo
```

Con el servidor de archivos abierto desde el navegador del PC: `http://10.10.99.11` tiene que
responder. Es la prueba de que los equipos del MDF están en la VLAN de gestión y son
alcanzables desde la red de datos.

---

## Paso 11 — Administración remota por SSH

Desde un PC de la VLAN 99:

```
ssh netadmin@10.10.99.21
```

**Esperado:** pide la clave (`N3t4dm1n`) y entra a `SW-ADM-A`. Repetí con
`10.10.99.23` (Acopio), `10.10.99.28` (Guardias) y `10.10.99.30` (Básculas) para demostrar que
los diez switches son administrables en remoto. `show users` en el switch muestra las sesiones.

---

## Paso 12 — Prueba de por qué hace falta fibra entre edificios

Ésta es la prueba de la TIA-568 que más se pregunta:

```
! en SW-ACPIO
ping 10.10.99.1 source 10.10.11.22
```

**Esperado:** responde. Un enlace de backbone de 242 m de cobre **no debería funcionar** según
la norma (100 m máximo), así que este ping es exactamente la demostración de por qué el informe
eligió fibra: en Packet Tracer el medio físico no impone ese límite y por eso modelamos con
cobre, pero en el proyecto real ese tramo es fibra OS2 de 12 hilos dentro de ducto. Mencioná
esto explícitamente en la defensa.

---

## Checklist de puesta en servicio

- [ ] Los 10 switches de acceso tienen las VLANs correctas y sus uplinks en trunk
- [ ] El tronco interno entre bancos funciona (Administración y Producción)
- [ ] Los 8 enlaces de backbone conmutan, y el 9.º (redundante) está bloqueado por RSTP
- [ ] El core rutea entre las 7 VLANs (`show ip route` con 7 redes conectadas)
- [ ] Los 41 PC, 39 teléfonos, 33 cámaras, 14 AP y 8 impresoras tienen VLAN e IP correctas
- [ ] El DHCP entrega dirección en las VLANs 10, 11, 20 y 40
- [ ] La VLAN 40 sirve para llamar entre edificios
- [ ] La salida a Internet funciona por los dos carriers, con conmutación probada
- [ ] La prueba de corte del enlace a Guardias no corta el servicio
- [ ] Los equipos del MDF responden y el servidor de archivos está publicado
- [ ] Se puede hacer SSH a los diez switches desde la VLAN 99
