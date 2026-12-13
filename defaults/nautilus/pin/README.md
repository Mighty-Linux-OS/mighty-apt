# Nautilus con Fijar arriba — Mighty

Nautilus Debian 48.3-2, versión modificada 48.3-2+0mighty3. Conserva el nombre,
identidad D-Bus, ABI de extensiones, parches, dependencias y avisos Debian/GNOME.
La modificación añade Fijar arriba / Dejar de fijar para archivos y carpetas
en vistas locales. Persiste en metadatos GVfs del usuario, sin cambiar contenido.
No funciona en búsquedas, recientes, papelera, Destacados ni ubicaciones remotas.
No añade un servicio. No se garantiza transportar el fijado al copiar a otro PC.

Se mantienen colores/emblemas, Sushi, terminal y Comparar con Meld. El emblema
Favorito no es una estrella de Destacados ni equivale a Fijar arriba. El fijado
muestra los nombres de carpetas fijadas en negrita en iconos y lista. Al desfijar
vuelve al peso normal; no tiene un indicador de chincheta propio.

## Transferir a otra pestaña

Seleccioná los archivos y pulsá **Ctrl+Alt+C** para copiar o **Ctrl+Alt+M** para
mover. Elegí una carpeta local abierta en otra pestaña de la misma ventana.
El cuadro muestra la ruta de destino y pide confirmar. La operación usa la
copia o el movimiento normal de Nautilus.

## Fuentes, licencia y reproducción

Las fuentes completas Debian y la modificación quilt están en `source/` junto
a este documento en la imagen instalada. `dpkg-source -x nautilus_*.dsc`
reconstruye el árbol fuente. `dpkg-buildpackage -b -us -uc -j4` crea los paquetes
con dependencias de compilación Debian instaladas. El árbol conserva LICENSE y
debian/copyright: Nautilus es GPL-3.0-or-later y sus componentes conservan sus
licencias específicas, incluida la biblioteca de extensiones LGPL. Los cambios
originales Mighty se ofrecen bajo GPL-3.0-or-later. No se suprimen atribuciones.

`build-inside.sh` registra la receta desde la fuente Debian limpia; solo debe
ejecutarse en un contenedor Debian 13 descartable. `lock.json` fija los hashes de
los paquetes/fuentes exactos entregados. Los paquetes modificados no están
firmados ni publicados en un repositorio Mighty.

## Actualizaciones

No hay hold ni prioridad APT que bloquee actualizaciones oficiales. Una versión
Debian superior puede sustituir esta compilación y retirar la función Pin.
Antes de reintroducirla hay que revisar el parche sobre la nueva fuente, compilar
y probar de nuevo. Los metadatos no se borran al actualizar. Es mantenimiento
propio explícito de esta función, no un plugin independiente mantenido upstream.
