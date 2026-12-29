# Central telefónica IP: el Call Agent de Packet Tracer en lugar de la UCM6304

## Qué es y qué no es esto

El informe (Sección IV) recomienda una **Grandstream UCM6304**: 500 extensiones, 50 llamadas
simultáneas, 4 FXO, 2 FXS, trunk SIP y softphone. Es el equipo que se compraría y se instalaría
en el rack del MDF.

**Packet Tracer no emula centralanas IP de mercado.** No existe una UCM6304 en su librería. Para
poder probar la señalización SIP de los 39 teléfonos y hacer llamadas entre edificios, el kit usa
el **Call Agent**, que es el equivalente de Packet Tracer: el mismo rol (registro de
extensiones, numeración, llamadas internas) y la misma interfaz de configuración por GUI.

> Cuando presentes el trabajo, aclará esto explícitamente: la central real es la UCM6304 del
> informe, y el Call Agent es el modelo que la simula en el laboratorio. La VLAN 40, la
> alimentación PoE de los teléfonos, el trunk de voz y la numeración por edificio son los mismos
> en los dos casos.

---

## 1. Configuración de la central (GUI)

| Campo | Valor |
|---|---|
| Dispositivo | Call Agent (*End Devices → Phone*) |
| Nombre en PT | `CALL-AGENT` |
| Switch y puerto | `SW-CORE-MDF` `Fa0/12`, en VLAN 99 |
| IP | 10.10.99.10 |
| Máscara | 255.255.255.0 |
| Gateway | 10.10.99.1 |
| Servidor DNS | 10.10.99.11 |
| Interfaz | la que muestre el equipo (normalmente la primera o la `0/0`) |

En la pestaña de configuración de la central, definí los rangos de extensiones **por edificio**,
que es lo que hace que la numeración de la planta sea legible y puedas atribuir un problema a un
edificio:

| Edificio | Rango de extensiones | Cantidad de teléfonos |
|---|---|---|
| Administración | 1001 – 1050 | 20 |
| Acopio | 2001 – 2030 | 3 |
| Producción | 3001 – 3050 | 5 |
| Control de Calidad | 4001 – 4030 | 3 |
| Empaque | 5001 – 5030 | 3 |
| Guardias de Seguridad | 6001 – 6030 | 2 |
| Recepción y Camiones | 7001 – 7030 | 2 |
| Básculas | 8001 – 8010 | 1 |
| **Total** | | **39** |

Guardá la configuración de la central antes de conectar los teléfonos.

---

## 2. Por qué los teléfonos se registran solos

En AE2 el pool `V40` lo tiene el router `R1-INTERVLAN` (en AE1 lo tenía el switch core):

```
ip dhcp pool V40
 network 10.10.40.0 255.255.255.0
 default-router 10.10.40.1
 dns-server 10.10.99.11 10.10.99.12
 domain-name papelmisionero.local
 range 10.10.40.100 10.10.40.199
 option 129 ip 10.10.99.10
```

`option 129` es el **auto-registro de teléfonos IP de Cisco**: en el mensaje DHCP, el router le
dice al teléfono cuál es la central. Con eso, el 7960 obtiene su dirección en la VLAN 40, encuentra
la central y se registra sin tocar nada de su configuración. Es el mismo mecanismo que usarían los
teléfonos en la planta real contra la UCM6304.

En cada switch de acceso, el puerto de voz de cada puesto tiene:

```
 switchport access vlan 40
 switchport voice vlan 40
```

Así que el teléfono pide la dirección en la VLAN 40 aunque el equipo de al lado (la PC) esté en
la VLAN 10, 11 o 20. Es el motivo por el que hace falta la VLAN de voz separada.

---

## 3. Si el teléfono no se registra

Es el único punto del kit donde Packet Tracer puede portarse distinto a lo esperado.
Probá en este orden:

1. **¿Llega la central?** Desde una PC de la VLAN 99: `ping 10.10.99.10`. Si no responde, el
   problema es el cable o la VLAN 99 del puerto `Fa0/12` del core, no la telefonía.
2. **¿Llega DHCP?** En el core: `show ip dhcp binding`. Tiene que haber una lease en
   10.10.40.0/24 para el teléfono. Si no hay lease, el teléfono no está pidiendo dirección:
   revisá que el puerto tenga `switchport voice vlan 40` y que el cable esté en el Fa0/x correcto.
3. **¿Tiene lease y no se registra?** En la pestaña **Config** del teléfono poné a mano la
   dirección de la central en el campo de servidor TFTP / Call Agent: `10.10.99.10`, y guardá.
   Algunos 7960 de Packet Tracer necesitan ese paso manual la primera vez.
4. **¿Se registra y no llama?** Verificá que las dos extensiones estén en el mismo rango de la
   planilla de la central, y que el trunk del switch lleve la VLAN 40:
   `show interfaces trunk | include 40`.
5. **Si tu Packet Tracer no trae Call Agent:** usá el **Phone 7960** con configuración manual de
   la extensión, y aceptá que sólo se pruebe el alcance de la VLAN 40 y la alimentación PoE
   (ping entre un teléfono y el gateway, y el consumo en `show power inline`). La planilla de
   extensiones queda igual de válida para el informe.

---

## 4. Qué se demuestra con la telefonía IP

Para la defensa, la telefonía no es un detalle decorativo: es lo que justifica la VLAN 40
separada de la VLAN de datos, el presupuesto PoE de los switches y la elección de la central
telefónica de la Sección IV. Con esto probás:

- [ ] Los 39 teléfonos obtienen dirección en la VLAN 40 y se registran en la central.
- [ ] Llaman entre edificios (por ejemplo Acopio → Producción) con audio.
- [ ] Los teléfonos se alimentan por PoE desde el switch de acceso (`show power inline`).
- [ ] La numeración por edificio es coherente con los 39 puestos de la Tabla IV.
- [ ] La VLAN 40 está trunkeada en los 10 switches, y eso es lo que permite la llamada entre
      edificios.

## 5. Salida a la red externa (opcional)

Si querés probar el trunk SIP como está planteada la UCM6304 en el informe:

- En la central, definí un trunk SIP hacia la VLAN 99 (por ejemplo apuntando a `10.10.99.12`,
  el servidor de correo, que hace de peer simulado).
- En el firewall, agregá el tráfico de voz a la política de salida. Ojo: el diseño del informe
  publica **sólo** el servidor de archivos hacia afuera, así que publicar también la voz es una
  decisión explícita, no un default. Si la agregás, mencionala en la justificación.
