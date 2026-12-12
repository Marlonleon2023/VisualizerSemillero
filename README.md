# Visualizador de paquetes de semillas (PvZ2)

Editor en tiempo real para colocar el arte de cada planta dentro de los paquetes de
`UI_SeedPackets.package`, y comprobar cómo quedan en un semillero.

## Abrir

Doble clic en `index.html` (funciona con `file://`, sin servidor).

La primera vez, si falta `packets.js`, ejecuta en esta carpeta:

```powershell
python build_packets.py
```

`build_packets.py` lee:

- `UI_SeedPackets.package/data.json` → recursos, tamaños y offsets `additional`.
- `main.502.com.ea.game.pvz2_hex.obb.project/packages/LAWNSTRINGS-ES-ES.json` →
  nombres en español (con respaldo en inglés).
- `.../PLANTTYPES.json` → mundo de origen de cada planta.

Vuelve a ejecutarlo si actualizas el paquete o quieres regenerar la lista.

## Vistas

### Editor

- Elige una planta en la lista izquierda (hay buscador y filtro «solo ajustadas»).
- Elige qué arrastrar en **Arrastrar en el escenario**: «Arte» mueve el arte y el
  número del coste; «Pestaña» mueve la pestaña del precio (`price_tab*`); «Selección»
  mueve las esquinas de `select.png`. También hay campos X/Y exactos y botones
  «original» para cada adorno.
- Ajusta **X / Y / Escala %** con los campos o con las flechas del teclado
  (`Shift` = 10 px; `Alt` al arrastrar = pasos de 5 px).
- Botones rápidos: **Centrar**, **Abajo**, **Ajustar** (mete el arte dentro del
  marco) y **Original** (restaura el offset del `data.json`).
- Cambia el **marco** (césped, premium, vacío, plantilla o cualquiera de los temas
  de mundo), la **pestaña del coste**, el **candado**, el velo de recarga y las
  esquinas de selección.
- El texto del coste se puede mover, cambiar de tamaño y de color. Por defecto usa
  números blancos, gruesos y compactos con contorno negro (estilo caricaturesco).
  El valor es por planta (por defecto 100).
- Las guías muestran el centro y un área segura de 8 px.

Los cambios se guardan automáticamente en `localStorage` de ese navegador.

### Semillero

- Reproduce una columna de semillero con ancho/alto, offsets, escala de paquete,
  separación y zoom configurables (por defecto 200 × 540 y escala 0,5, siguiendo
  `UI_LAYOUT.json`).
- Arrastra los paquetes para reordenarlos; doble clic para editarlos.
- El texto inferior avisa si los paquetes **no caben** en el alto indicado.
- Puedes añadir la planta seleccionada, cargar los 8 clásicos o vaciar la lista.

### Galería

Mosaico con todas las plantas al marco y escala actuales. Sirve para revisar de un
vistazo si todos los artes quedan bien. Clic en una tarjeta para editarla.

## Exportar / Importar

**Exportar** abre un diálogo con dos formatos:

1. **Proyecto reimportable** (`seedpackets-proyecto.json`): conserva posiciones,
   escalas, costes, marcos y orden del semillero. Úsalo para seguir trabajando o
   pasarlo a otro equipo.
2. **additional para data.json**: genera entradas `resource` con `id`, `path` y
   `additional: {x, y}` de los paquetes ajustados **y de los adornos movidos**
   (pestañas y esquinas de selección), listas para fusionar en `data.json`. Este
   formato **solo guarda x/y**; la escala y el coste no existen en `additional`.

**Importar** acepta ambos formatos, además de un mapa simple
`{ "peashooter": { "x": 32, "y": 0 } }`.

## Notas

- Coordenadas en píxeles del paquete: el marco mide **238 × 150**.
- En el `data.json` original casi todos los artes usan `additional.x = 32`; la
  `y` varía por planta. El editor parte de esos valores.
- El marco trae `additional = (20, 2)` y ese punto actúa como **origen del
  widget** en el atlas. Al dibujar, el visor resta ese origen al arte, la
  pestaña, el candado y el coste: por ejemplo, el arte `x = 32` se ve en `x =
  12` y la pestaña `159` en `139`. Los valores que muestran los campos y que se
  exportan siguen siendo los del paquete (`32`, `159`), no los de pantalla.
- La pestaña del coste está en `(159, 65)`. El número se dibuja encima con el
  estilo ajustable; su posición por defecto es `(212, 114)` en coordenadas del
  paquete (`192, 112` una vez restado el origen).
- Las pestañas `price_tab*` y las esquinas de `select.png` se pueden mover y se
  guardan con sus coordenadas del atlas; por defecto la selección se centra en el
  paquete (`234×147`). El velo de recarga sigue centrado.
- Los `dots_*` (puntos decorativos de 1×1 px) se excluyen: no se editan.
- La vista del semillero no incluye una imagen de fondo del juego porque el
  paquete no la trae; se usa un fondo de madera para contextualizar.
- Los artes y marcos se cargan directamente de
  `UI_SeedPackets.package/resource/...`; no se copian ni modifican imágenes.
- «Reiniciar» borra los ajustes de `localStorage` de este navegador (pide
  confirmación).
