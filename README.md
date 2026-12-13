# server-claims (claims)

Scripts en Python para revisar rápido el estado de un servidor Linux: servicios de systemd, disco y memoria RAM.

Corre en cualquier servidor o contenedor LXD limpio sin instalar dependencias externas (solo librería estándar de Python 3.12+) y pasa `mypy --strict` con 0 errores.

**Estructura**

```text
server-claims/
  scripts/
    revision_ctl.py   -> chequeo de servicios con systemctl
    storage_rm.py     -> chequeo de disco (shutil) y RAM (/proc/meminfo)
    claims.sh         -> wrapper en Bash para correr todo junto (próximamente)
  README.md
```

**Constantes base**

- `VERSION` (`Final[str]`): versión actual, ej. `"0.1.0"`.
- `USER` (`Final[str]`): usuario que ejecuta el script (`getpass.getuser()`).
- `DEFAULT_SERVICES` (`Final[list[str]]`): servicios por defecto en modo `auto` (`["ssh", "ufw", "nginx"]`).
- `DEFAULT_DISK_PATH` (`Final[str]`): ruta por defecto para disco (`"/"`).
- `MEMINFO_PATH` (`Final[Path]`): `Path("/proc/meminfo")`.
- `SUBPROCESS_TIMEOUT` (`Final[int]`): límite de espera para `systemctl` (`100` segundos).

**Niveles de alerta (`AlertStatus`)**

Aplica igual para disco y RAM (`Literal["OK", "REVISION", "ALERTA", "CRITICO"]`):

- `OK`: 0.0% a 40.0% (todo normal).
- `REVISION`: 40.01% a 60.0% (uso medio, conviene vigilar).
- `ALERTA`: 60.01% a 80.0% (uso alto, revisar pronto).
- `CRITICO`: más de 80.0% (al límite).

**Variables de Disco (`ResultDisk`)**

Obtenidas con `shutil.disk_usage(path)` y convertidas de bytes a GiB (`valor / 1024**3`):

- `path` (`str`): ruta revisada (por defecto `/`).
- `total_gib` (`float`): espacio total en GiB.
- `used_gib` (`float`): espacio usado en GiB.
- `free_gib` (`float`): espacio libre en GiB.
- `used_pct` (`float`): porcentaje usado (`round((used / total) * 100, 2)`).
- `status` (`AlertStatus`): nivel de alerta calculado.

**Variables de RAM (`ResultRAM`)**

Leídas directo de `/proc/meminfo` (en kB, divididas entre `1024**2` para GiB):

- `total_gib` (`float`): viene de `MemTotal`.
- `available_gib` (`float`): viene de `MemAvailable` (memoria real libre incluyendo caché recuperable).
- `used_gib` (`float`): `MemTotal - MemAvailable`.
- `used_pct` (`float`): porcentaje usado (`round((used / total) * 100, 2)`).
- `status` (`AlertStatus`): nivel de alerta calculado.

**Variables de Servicios (`ServiceReport` y `ServiceState`)**

Obtenidas con `systemctl is-active <servicio>` usando `subprocess.run(..., shell=False)`:

- `timestamp` (`str`): fecha y hora (`YYYY-MM-DD HH:MM:SS`).
- `user` (`str`): usuario actual.
- `results` (`dict[str, ServiceState]`): diccionario `{servicio: estado}`.

Mapeo de salidas de `systemctl` a `ServiceState`:
- `ACTIVO`: active, enabled, enabled-runtime, running
- `DESACTIVADO`: inactive, disabled
- `CAIDO`: failed, bad, not-found
- `INICIANDO`: activating, initializing, starting
- `DETENIENDO`: deactivating, stopping
- `RECARGANDO`: reloading
- `MANTENIMIENTO`: maintenance
- `BLOQUEADO`: masked, masked-runtime
- `ESTATICO`: static, indirect, linked, linked-runtime, alias, generated, transient
- `DEGRADADO`: degraded
- `DESCONOCIDO`: cualquier otra salida.

**Códigos de salida**

Pensados para que el wrapper en Bash sepa qué pasó sin leer texto:

- `0`: todo bien (`OK`, `REVISION`, `ACTIVO`).
- `1`: corrió bien pero hay algo en `ALERTA`, `CRITICO` o `CAIDO`.
- `2`: error de ejecución (ruta inexistente, argumentos inválidos o timeout).

**Uso**

```bash
# Servicios predefinidos (ssh, ufw, nginx)
python3 scripts/revision_ctl.py auto

# Servicios específicos
python3 scripts/revision_ctl.py set ssh nginx docker

# Disco y RAM
python3 scripts/storage_rm.py disk
python3 scripts/storage_rm.py disk /var
python3 scripts/storage_rm.py ram
python3 scripts/storage_rm.py all
```

**Chequeo de tipos**

```bash
mypy --strict scripts/revision_ctl.py scripts/storage_rm.py
```