import logging
import shutil
import sys
from pathlib import Path
from textwrap import dedent
from typing import Final, Literal, TypedDict

AlertStatus = Literal["OK", "ALERTA", "REVISION", "FAIL-DSK"]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(filename)s %(message)s",
)
logger: logging.Logger = logging.getLogger("DiskAudit")


class DiskResult(TypedDict):
    path: str
    total_gib: str
    used_gib: str
    free_gib: str
    used_pct: str
    alert: str


class RamResult(TypedDict):
    total_mem: int | float | str
    free_mem: int | float | str
    used_mem: int | float | str
    used_pct: float | int | str


def bytes_to_gib(size_bytes: int | float) -> float:
    try:
        gib_value: Final[float] = round(size_bytes / (1024 ** 3), 2)
    except TypeError as exc:
        raise TypeError(f"Se esperaba un numero valido, se recibio: {size_bytes}") from exc
    return gib_value


def audit_disk_usage(target_path: Path | str) -> DiskResult:
    disk_path: Path = Path(target_path)
    disk_usage = shutil.disk_usage(disk_path)

    total_bytes: int = disk_usage.total
    used_bytes: int = disk_usage.used
    free_bytes: int = disk_usage.free
    used_pct: float = round((used_bytes / total_bytes) * 100, 2) if total_bytes > 0 else 0.0

    disk_report: DiskResult = {
        "path": str(disk_path),
        "total_gib": f"{bytes_to_gib(total_bytes)}",
        "used_gib": f"{bytes_to_gib(used_bytes)}",
        "free_gib": f"{bytes_to_gib(free_bytes)}",
        "used_pct": f"{used_pct}",
        "alert": "OK",
    }

    alert_status: AlertStatus
    if used_pct <= 40.0:
        alert_status = "OK"
        disk_report["alert"] = alert_status
    elif used_pct <= 60.0:
        alert_status = "REVISION"
        disk_report["alert"] = alert_status
    elif used_pct <= 80.0:
        alert_status = "ALERTA"
        disk_report["alert"] = alert_status
    else:
        alert_status = "FAIL-DSK"
        disk_report["alert"] = alert_status

    return disk_report


def format_disk_report(report: DiskResult) -> str:
    return dedent(f"""\
        ==========================================
        Auditor de disco activo y en recoleccion
        ------------------------------------------
        --------------DATOS OBTENIDOS-------------
        Ruta analizada: '{report["path"]}'
        Espacio total: {report["total_gib"]} GiB
        Espacio agotado: {report["used_gib"]} GiB
        Espacio libre: {report["free_gib"]} GiB
        Porcentaje usado: {report["used_pct"]}%
        Estado de alerta: {report["alert"]}
        ------------------------------------------
        =========LECTURA DE DISCO COMPLETA========
    """)


if __name__ == "__main__":
    target_path: str = sys.argv[1] if len(sys.argv) >= 2 else "/"
    disk_report: DiskResult = audit_disk_usage(Path(target_path))
    output: str = format_disk_report(disk_report)
    print(output)