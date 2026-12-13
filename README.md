# Mighty APT

Preparación de un canal experimental para Debian 13 (trixie), arquitectura amd64. Los cambios de Nautilus se preparan a partir de las [recetas de Mighty](https://github.com/Mighty-Linux-OS/mighty-nautilus). El canal APT todavía no está publicado. No agregues una fuente APT para este proyecto.

## Seguimiento de Debian

Cada martes a las 09:27 UTC, GitHub Actions compara la versión de Nautilus con la registrada en [lock.json](defaults/nautilus/pin/lock.json). Cuando hay una versión nueva, descarga las fuentes con APT dentro de un contenedor de Debian, aplica los parches sin tolerancia de contexto, recompila y verifica las versiones. El trabajo no recibe la clave de firma.

Una compilación candidata se conserva diez días. Si aparece una candidata o falla la comprobación, se abre o actualiza una incidencia. Antes de distribuir una nueva versión hay que comprobar en GNOME el arranque, las pestañas, los elementos fijados y la integración con Meld. Debian mantiene su prioridad habitual para las actualizaciones oficiales.

## Licencia

Los scripts propios se ofrecen bajo [GPL v3 o posterior](LICENSE). Se conserva el [texto completo](COPYING). Los paquetes y sus fuentes mantienen sus respectivos avisos de licencia. El uso queda bajo la responsabilidad del usuario, sin garantías, dentro de los límites de la legislación aplicable.

## Verificación y firma local

Las pruebas de construcción del índice y firma se ejecutan localmente con `bash scripts/test-channel.sh` cuando están disponibles los archivos revisados en `inputs/`. El ensayo usa una clave descartable y una configuración APT temporal. Requiere Python 3.11 o posterior, GnuPG, dpkg, APT y apt-utils. El archivo `apps.sha256` identifica los insumos adicionales a los de Nautilus. La carpeta de insumos y los archivos de firma quedan fuera de Git.

El asistente `python3 scripts/sign-local.py --help` separa la creación de la clave protegida y la firma de los índices. Ninguna opción sube archivos a Internet. La clave privada y el certificado de revocación se guardan fuera del repositorio. La comprobación usa la huella local como referencia. El alta de clientes y la publicación de versiones requieren una decisión posterior.
