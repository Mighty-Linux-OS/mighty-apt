# Mighty APT

Canal experimental para Debian 13 (trixie), arquitectura amd64. Los cambios de Nautilus se preparan a partir de las [recetas de Mighty](https://github.com/Mighty-Linux-OS/mighty-nautilus). El canal es optativo.

## Seguimiento de Debian

Cada martes a las 09:27 UTC, GitHub Actions compara la versión de Nautilus con la registrada en [lock.json](defaults/nautilus/pin/lock.json). Cuando hay una versión nueva, descarga las fuentes con APT dentro de un contenedor de Debian, aplica los parches sin tolerancia de contexto, recompila y verifica las versiones. El trabajo no recibe la clave de firma.

Una compilación candidata se conserva diez días. Si aparece una candidata o falla la comprobación, se abre o actualiza una incidencia. Antes de distribuir una nueva versión hay que comprobar en GNOME el arranque, las pestañas, los elementos fijados y la integración con Meld. Debian mantiene su prioridad habitual para las actualizaciones oficiales.

## Licencia

Los scripts propios se ofrecen bajo [GPL v3 o posterior](LICENSE). Se conserva el [texto completo](COPYING). Los paquetes y sus fuentes mantienen sus respectivos avisos de licencia. El uso queda bajo la responsabilidad del usuario, sin garantías, dentro de los límites de la legislación aplicable.
