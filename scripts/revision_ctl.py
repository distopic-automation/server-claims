import getpass
import logging
import subprocess
import sys
from datetime import datetime
from textwrap import dedent
from typing import Final, Literal, TypedDict

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(filename)s %(message)s",
)

logger: logging.Logger = logging.getLogger("AuditSystem")

ServiceState = Literal[
    "ACTIVO", "DESACTIVADO", "CAIDO", "INICIANDO", "DETENIENDO",
    "RECARGANDO", "MANTENIMIENTO", "BLOQUEADO", "ESTATICO",
    "DEGRADADO", "DESCONOCIDO",
]

VERSION: Final[str] = "audit.0.0.1VTX"
CURRENT_USER: Final[str] = getpass.getuser()


class ServiceReport(TypedDict):
    timestamp: str
    results: dict[str, ServiceState]
    user: str


def show_menu() -> str:
    return dedent(
        """\
        --------------MOSTRANDO MENU---------------
        -------------------------------------------
        Sistema de verificacion de servicios basicos
        lee el estado actual de tus servicios
        ejemplo: script.py 2 [servicio1 servicio2]
        --------------------------------------------
        Opciones:
        -> 1: Leer servicios predefinidos
        -> 2: Leer servicios enviados (ej: python3 audit.py 2 ssh nginx)
        """
    )


def parse_service_state(systemctl_output: str) -> ServiceState:
    match systemctl_output.strip():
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


def audit_services(services: list[str]) -> ServiceReport:
    report: ServiceReport = {
        "timestamp": "",
        "results": {},
        "user": CURRENT_USER,
    }

    for service in services:
        command: list[str] = ["systemctl", "is-active", service]
        try:
            process = subprocess.run(
                command,
                shell=False,
                capture_output=True,
                text=True,
                timeout=100,
            )
            if process.returncode != 0 and process.stderr.strip():
                logger.warning("Error en ejecucion: %s", process.stderr.strip())

        except subprocess.TimeoutExpired as exc:
            raise subprocess.TimeoutExpired(cmd=command, timeout=100) from exc

        service_state: ServiceState = parse_service_state(process.stdout)
        report["results"][service] = service_state

    report["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return report


def format_service_report(report: ServiceReport) -> str:
    print(dedent(f"""\
        Analisis completado ---------------------|
        Datos obtenidos desde la sesion: {report['timestamp']}|
        Usuario en ejecucion: {report['user']} -------------|
        Resultados obtenidos: 
    """))
    counter: int = 0
    for service_name, service_state in report["results"].items():
        print(f"{counter}. {service_name} : {service_state}")
        counter += 1
    return "\nFin de la ejecucion"


def main() -> str:
    default_services: list[str] = ["ssh", "ufw", "nginx"]
    args: list[str] = sys.argv[1:]

    match args:
        case ["-h" | "--help"] | []:
            return show_menu()
        case ["-v" | "-V" | "--version"]:
            return VERSION
        case ["auto"]:
            return format_service_report(audit_services(default_services))
        case ["set"]:
            return "Error: Debes indicar al menos un servicio. Ej: python3 audit.py 2 ssh nginx"
        case ["set", *requested_services]:
            return format_service_report(audit_services(requested_services))
        case _:
            return show_menu()


if __name__ == "__main__":
    print(main())