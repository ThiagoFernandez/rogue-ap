# Evil Twin / Rogue AP (ESP32 · MicroPython) — banco de pruebas de un WIDS

> ⚠️ **SOLO PARA LABORATORIO PROPIO.** Este script levanta un access point que **clona el SSID** de otra red. Hacerlo contra una red que no es tuya, o en un espacio compartido, sirve para engañar a clientes ajenos y es **ilegal** en casi todo el mundo. Lo escribí como la parte **ofensiva** de mi lab wireless, para disparar **mi propio detector** ([../wid](../wid)) contra **mi propio SSID** en un entorno controlado. No lo uses para otra cosa.

Levanta un **soft-AP** en el ESP32 con el **mismo SSID** que un AP legítimo pero con **otra BSSID** (la MAC de fábrica de la placa, que ya es distinta). Es el *evil twin* clásico: un gemelo que se hace pasar por la red buena. Sirve como **estímulo** para ver si mi WIDS lo caza.

La parte que de verdad me interesa dominar es la **defensiva** (el detector). Acá el ataque es solo el banco de pruebas.

## Qué es un evil twin

Un **evil twin** es un AP falso que copia el nombre (SSID) de una red real para que los dispositivos se conecten a él creyendo que es la legítima. Como el SSID es el mismo pero la **BSSID (MAC)** es distinta, un detector que lleva un *baseline* de "para este SSID, estas son las MAC en las que confío" lo puede descubrir: aparece el nombre conocido con una BSSID que no está en la lista.

## Cómo funciona

1. **`get_victim_channel()`** — levanta la interfaz **estación** (`WLAN.IF_STA`), escanea el aire, busca el SSID víctima y devuelve **su canal**. Así el gemelo emite en el mismo canal que el real y es más creíble. Si no lo encuentra, devuelve `-1` y se usa `CHANNEL` como *fallback*.
   - Escanear usa la interfaz **STA**; emitir usa la **AP**. Son dos roles distintos de la radio: primero se escanea (STA), después se levanta el AP.
2. **`config_rogue(ap, channel)`** — configura el soft-AP: `ssid=SSID` (el mismo que la víctima), el canal detectado, `authmode=AUTH_OPEN` y `hidden=False`. La **BSSID no se fuerza**: es la MAC propia de la placa, distinta por hardware → eso es lo que el detector tiene que notar. Opcionalmente reescribe el DNS vía `ifconfig`.
3. **`show_ap_configs(ap)`** — imprime la config real del AP ya levantado, incluida la **BSSID** (con `ap.config('mac')` normalizada a `aa:bb:cc...`). Esa MAC es la "BSSID intrusa" que el WIDS debería nombrar.
4. **`show_users(ap)`** — en loop, lista las estaciones asociadas (`ap.status('stations')`) con su MAC (y RSSI si el firmware lo trae).
5. **Ctrl-C** apaga el AP limpio.

## Requisitos

- **ESP32** con **MicroPython** (v1.20+ para `WLAN.IF_STA` / `WLAN.IF_AP`).
- Librería `ssd1306` si se usa OLED (importada; el core del ataque no la necesita).

## Cómo lo pruebo (el escenario del lab)

1. Un **AP legítimo** levanta `ZANTO-LAB` (mi router N150, o una tercera ESP32 como soft-AP).
2. **Esta placa** corre el evil twin → mismo SSID, otra MAC.
3. La **ideaSpark con OLED** corre el [detector WIDS](../wid) → tiene que alertar nombrando el SSID y la BSSID intrusa.

**Criterio de terminado:** con solo el AP real, el detector en silencio; al encender el twin, alerta con el SSID + BSSID correctos; al apagarlo, se limpia.

## Config

- `SSID` — el SSID a clonar (vacío por defecto; completar con el del AP legítimo).
- `CHANNEL` — canal de respaldo si no se encuentra la víctima.
- `DNS` — DNS opcional a anunciar; vacío = el que trae por defecto.

---

Parte del roadmap de ciberseguridad (Python + redes). El mapa ataque ↔ detección está en mi lab wireless; el valor pedagógico está en el detector, no en el ataque.
