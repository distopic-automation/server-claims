import getpass
import logging
import subprocess
import sys
from datetime import datetime
from textwrap import dedent
from typing import Final, Literal, TypedDict

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(filename)s %(message)s"
)

logger: logging.Logger = logging.getLogger("AuditSystem")

EstadoServicio = Literal[
    "ACTIVO", "DESACTIVADO", "CAIDO", "INICIANDO", "DETENIENDO",
    "RECARGANDO", "MANTENIMIENTO", "BLOQUEADO", "ESTATICO",
    "DEGRADADO", "DESCONOCIDO"
]

VERSION: Final[str] = "audit.0.0.1VTX"
USER: Final[str] = getpass.getuser()

class Format(TypedDict):
    time: str
    results: dict[str, EstadoServicio]
    user: str

def _men_show() -> str:
    return dedent(
        """\
        --------------MOSTRANDO MENU---------------
        -------------------------------------------
        Sistema de verificacion de servicios basicos
        lee el estado actual de tus servicios
        ejemplo: script.py 2 [servicio1 servicio2]
        --------------------------------------------
        Opciones:
        -> auto: Leer servicios predefinidos
        -> set: Leer servicios enviados (ej: python3 audit.py 2 ssh nginx)
        """
    )

def obtener_estado(salida_systemctl: str) -> EstadoServicio:
    match salida_systemctl.strip():
        case "active" | "enabled" | "enabled-runtime" | "running":
            return "ACTIVO"
        case "inactive" | "disabled":
            return "DESACTIVADO"
        case "failed" | "bad" | "not-found":
            return "CAIDO"
        case "activating" | "initializing" | "starting":
            return "INICIANDO"
        case "deactivating" | "stopping":
            return "DETENIENDO"
        case "reloading":
            return "RECARGANDO"
        case "maintenance":
            return "MANTENIMIENTO"
        case "masked" | "masked-runtime":
            return "BLOQUEADO"
        case "static" | "indirect" | "linked" | "linked-runtime" | "alias" | "generated" | "transient":
            return "ESTATICO"
        case "degraded":
            return "DEGRADADO"
        case _:
            return "DESCONOCIDO"

def _audit_system(subserv: list[str]) -> Format:
    expd: Format = {
        "time": "",
        "results": {},
        "user": USER
    }

    for arg in subserv:
        _ex_clam: list[str] = ["systemctl", "is-active", arg]
        try:
            _ex_ejs = subprocess.run(
                _ex_clam,
                shell=False,
                capture_output=True,
                text=True,
                timeout=100
            )
            if _ex_ejs.returncode != 0 and _ex_ejs.stderr.strip():
                logger.warning("Error en ejecucion: %s", _ex_ejs.stderr.strip())

        except subprocess.TimeoutExpired as exc:
            raise subprocess.TimeoutExpired(cmd=_ex_clam, timeout=100) from exc
        
        _agg_expd: EstadoServicio = obtener_estado(_ex_ejs.stdout)
        expd["results"][arg] = _agg_expd

    expd["time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return expd

def _formatear_salida(ftx: Format) -> str:

    print(dedent(f"""\
        Analisis completado ---------------------|
        Datos obtenidos desde la sesion: {ftx['time']}|
        Usuario en ejecucion: {ftx['user']} -------------|
        Resultados obtenidos: 
    """))
    counter: int = 0
    for k, v in ftx["results"].items():
        print(f"{counter}. {k} : {v}")
        counter += 1
    return "\nFin de la ejecucion"

def main() -> str:
    services: list[str] = ["ssh", "ufw", "nginx"]
    args: list[str] = sys.argv[1:]

    match args:
        case ["-h" | "--help"] | []:
            return _men_show()
        case ["-v" | "-V" | "--version"]:
            return VERSION
        case ["auto"]:
            return _formatear_salida(_audit_system(services))
        case ["set"]:
            return "Error: Debes indicar al menos un servicio. Ej: python3 audit.py 2 ssh nginx"
        case ["set", *servicios_enviados]:
            return _formatear_salida(_audit_system(servicios_enviados))
        case _:
            return _men_show()

if __name__ == "__main__":
    print(main())
