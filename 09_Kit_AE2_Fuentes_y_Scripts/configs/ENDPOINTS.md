# Equipos finales: cómo se configuran en Packet Tracer

Los 135 equipos finales no se configuran por CLI: se configuran por la interfaz. Acá está el
paso a paso de cada tipo. Los puertos a los que hay que conectarlos están en
`../03_MAPA_PUERTOS_AE2.csv`, y el nombre de cada equipo (`PC-PROD-01`, `CAM-EMPAQ-04`, …) es el que
tenés que poner en el *Display Name*.

**Orden recomendado:** primero probá un PC, un teléfono, una cámara, un AP y una impresora en
**un** switch (por ejemplo `SW-EMPAQ`, que tiene de todo). Cuando los cinco funcionen, repetí en
los otros nueve. Es mucho más rápido descubrir un error de VLAN con un equipo que con 135.

---

## 1. Las 41 PC (`PC-<EDIFICIO>-<NN>`)

1. Arrastrá un **PC-PT** (*End Devices*) y ponele el nombre del mapa.
2. Conectalo por cobre al puerto Fa0/x que indica el CSV.
3. Pestaña **Desktop → IP Configuration**:
   - **DHCP** para todas las PC. El router `R1-INTERVLAN` tiene el pool de la VLAN
     correspondiente (en AE1 los tenía el switch core)
     (10.10.10.100-199 en Administración, 10.10.11.x en los demás, 10.10.20.x en Producción).
4. **Desktop → Command Prompt**:
   ```
   ipconfig
   ping 10.10.X.1        (gateway de su VLAN)
   ping 10.10.99.1       (el router de inter-VLAN, para probar que cruza de VLAN)
   ```
5. Si el ping al gateway falla: el equipo está en el puerto equivocado, la VLAN del puerto no
   es la del CSV, o al router le falta la subinterfaz de esa VLAN. Si el ping al gateway
   funciona y el del router no, el problema es el trunk `Gi0/2` del core: le falta esa VLAN.

**Importante:** la VLAN 10 es sólo de Administración. Si una PC de Acopio toma dirección
10.10.10.x, está mal cableada.

---

## 2. Los 39 teléfonos IP (`TEL-<EDIFICIO>-<NN>`)

1. Arrastrá un **IP Phone 7960** (*End Devices*), renombralo y conectalo al puerto Fa0/x del CSV.
   El switch entrega energía **PoE** por ese puerto: no necesitás fuente.
2. Pestaña **Config**: dejá **DHCP**. La dirección va a salir de la VLAN 40 (10.10.40.x) porque el
   puerto tiene `switchport voice vlan 40` en el switch.
3. Registrate contra la central: seguí `CALL_AGENT.md` (el router `R1-INTERVLAN` ya manda la
   `option 129` con la dirección de la central, que es lo que hace el auto-registro).
4. Para llamar: en el **Phone** tab, marcá el número de la extensión destino y levantá el
   auricular. Llamá entre edificios (por ejemplo, un teléfono de Acopio a uno de Producción) para
   probar que la VLAN 40 y el trunk funcionan de punta a punta.

> Si tu Packet Tracer no trae el Call Agent, podés usar **Cisco IP Phone 8811** o 7960 con
> configuración manual, pero entonces las llamadas entre extensiones quedan limitadas. La
> planilla de extensiones por edificio está en `CALL_AGENT.md`.

---

## 3. Las 33 cámaras IP (`CAM-<EDIFICIO>-<NN>`)

1. Arrastrá una **PT-Camera** (*End Devices*), renombrala y conectala al puerto Fa0/x del CSV.
2. Pestaña **Config → IP Configuration**: **Static**, con:
   - IP: la de la columna `ip` de `03_MAPA_PUERTOS_AE2.csv` (10.10.30.11 … 10.10.30.43)
   - Máscara: 255.255.255.0
   - Gateway: **10.10.30.1** (el gateway de la VLAN 30)
   - DNS: 10.10.99.11
3. Las cámaras van **estáticas** a propósito: el cliente DHCP de la PT-Camera no es confiable, y
   en un sistema de videovigilancia las direcciones fijas son lo correcto (es lo que permite
   configurar el NVR sin descubrir IPs).

**Distribución de la numeración** (sigue el orden del CSV):

| Rango | Edificios | Cámaras |
|---|---|---|
| 10.10.30.11 – 10.10.30.14 | Administración | 4 |
| 10.10.30.15 – 10.10.30.20 | Acopio | 6 |
| 10.10.30.21 – 10.10.30.30 | Producción | 10 |
| 10.10.30.31 – 10.10.30.32 | Control de Calidad | 2 |
| 10.10.30.33 – 10.10.30.36 | Empaque | 4 |
| 10.10.30.37 – 10.10.30.38 | Guardias | 2 |
| 10.10.30.39 – 10.10.30.41 | Recepción | 3 |
| 10.10.30.42 – 10.10.30.43 | Básculas | 2 |

Para que las cámaras "vean" algo en Packet Tracer no hace falta configurar un stream de video:
alcanza con que el switch las tenga en la VLAN 30 y que respondan. Lo que se demuestra es el
segmento de red del CCTV.

---

## 4. Los 14 AP Wi-Fi (`AP-<EDIFICIO>-<NN>`)

1. Arrastrá un **AccessPoint-PT** (*Wireless Devices*), renombralo y conectalo por cobre al
   puerto Fa0/x del CSV.
2. Pestaña **Config → IP Configuration**:
   - **Static**, IP de la columna `ip` (10.10.50.11 … 10.10.50.24)
   - Máscara 255.255.255.0, gateway **10.10.50.1**, DNS 10.10.99.11
3. Pestaña **WLAN**: definí el SSID del edificio (por ejemplo `PM-EMPACUE`) en la banda de 2.4 GHz.
4. **Alimentación:** el puerto del switch tiene `power inline auto`, así que el AP se alimenta por
   PoE. No le pongas fuente de alimentación propia.

> Los AP van en la VLAN 50 y se configuran estáticos, también por confiabilidad del cliente DHCP
> del AP de Packet Tracer.

---

## 5. Las 8 impresoras

1. Arrastrá un **Printer-PT** (*End Devices*), renombralo y conectalo al puerto Fa0/x del CSV.
2. Las impresoras van en la **VLAN de datos de su edificio** (10 o 11, y 20 en Producción), con
   IP estática:

| Impresora | Edificio | IP |
|---|---|---|
| `IMPR-ADM-01/02/03` | Administración | 10.10.10.51 / .52 / .53 |
| `IMPR-ACPIO-01` | Acopio | 10.10.11.31 |
| `IMPR-CALID-01` | Control de Calidad | 10.10.11.41 |
| `IMPR-EMPAQ-01` | Empaque | 10.10.11.51 |
| `IMPR-PROD-01` | Producción | 10.10.20.51 |
| `IMPR-RECEP-01` | Recepción | 10.10.11.61 |

3. **Ojo con el modelo:** el `Printer-PT` de Packet Tracer es un equipo muy simple y según la
   versión puede no aceptar ninguna pestaña de configuración. Si es tu caso, la impresora no va
   a tener IP ni va a responder a pings. Para probar conectividad igual, reemplazá cada
   `Printer-PT` por un `PC-PT` renombrado como impresora y ponele la IP estática de la tabla: la
   topología, la VLAN y el cableado quedan idénticos, sólo cambia el dispositivo final.

---

## 6. Los 2 PCs de Internet

`PC-ISP-A` (192.168.101.10/24, gateway 192.168.101.1) en el `Fa0/1` del `ISP-A`, y `PC-ISP-B`
(192.168.102.10/24, gateway 192.168.102.1) en el `Fa0/1` del `ISP-B`. Simulan un servicio de
Internet para poder probar el NAT del router de borde y la conmutación entre carriers.

---

## 7. Comprobación final de los 135 equipos

En cada switch de acceso:

```
show interfaces status
```

Los 135 puertos tienen que aparecer `connected`. Si un puerto dice `notconnect`, falta cable o
falta el dispositivo: es el error más común al final del armado y el más rápido de encontrar
comparando con `03_MAPA_PUERTOS_AE2.csv`.

Un detalle de diseño que conviene verificar: los puertos de PC y de teléfono tienen
`switchport voice vlan 40`, y los puertos de cámara, AP e impresora **no** tienen VLAN de voz,
porque no son un puesto de trabajo. Es un detalle de la Tabla II que se nota cuando se mira
`show interfaces switchport`.

Y un detalle propio de este diseño: Administración y Producción tienen dos bancos de switch cada
uno, unidos por un troncal. Los equipos del segundo banco (`TEL-ADM-07` en adelante,
`CAM-PROD-02` en adelante) dependen de ese enlace, así que si algo no responde, revisá primero
`Gi0/2` del banco A y `Gi0/1` del banco B.
