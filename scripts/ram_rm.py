from pathlib import Path
from textwrap import dedent
from typing import Literal, TypedDict

AlertStatus = Literal["NORMAL", "MEDIO", "ALTO", "TP-HG"]
MEMINFO_PATH: Path = Path("/proc/meminfo")


class RamResult(TypedDict):
    total_mib: float
    used_mib: float
    free_mib: float
    used_pct: float


def audit_ram_usage() -> RamResult:
    if not MEMINFO_PATH.exists():
        raise FileNotFoundError(f"Archivo no encontrado: {MEMINFO_PATH}")

    total_kb: float = 0.0
    free_kb: float = 0.0
    available_kb: float = 0.0

    with MEMINFO_PATH.open("r", encoding="utf-8") as meminfo_file:
        for line in meminfo_file:
            key, raw_value = line.split(":", 1)
            metric_name: str = key.strip()
            value_kb: int = int(raw_value.strip().split()[0])
            match metric_name:
                case "MemTotal":
                    total_kb = float(value_kb)
                case "MemFree":
                    free_kb = float(value_kb)
                case "MemAvailable":
                    available_kb = float(value_kb)

    used_kb: float = total_kb - available_kb
    used_pct: float = round((used_kb / total_kb) * 100, 2) if total_kb > 0 else 0.0

    ram_report: RamResult = {
        "total_mib": round(total_kb / 1024, 2),
        "used_mib": round(used_kb / 1024, 2),
        "free_mib": round(free_kb / 1024, 2),
        "used_pct": used_pct,
    }

    return ram_report


def format_ram_report(report: RamResult) -> str:
    return dedent(f"""\
        ==========================================
        Auditor de RAM activo y en recoleccion
        ------------------------------------------
        --------------DATOS OBTENIDOS-------------
        Memoria total: {report["total_mib"]} MiB
        Memoria usada: {report["used_mib"]} MiB
        Memoria libre: {report["free_mib"]} MiB
        Porcentaje usado: {report["used_pct"]}%
        ------------------------------------------
        ==========LECTURA DE RAM COMPLETA=========
    """)


if __name__ == "__main__":
    ram_report: RamResult = audit_ram_usage()
    output: str = format_ram_report(ram_report)
    print(output)