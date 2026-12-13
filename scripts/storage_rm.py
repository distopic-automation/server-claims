import logging
import shutil
import sys

from textwrap import dedent
from pathlib import Path
from typing import Final, Literal, TypedDict, get_args
from collections.abc import Callable

Avisos = Literal["OK", "ALERTA", "REVISION", "FAIL-DSK"]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(filename)s %(message)s"
)
logger: logging.Logger = logging.getLogger("DiskAudit")

class ResultDisk(TypedDict):
    path: str
    total: str
    use: str
    free: str
    perx: str
    alert: str

class ResultRAM(TypedDict):
    mem_t: int | float | str
    mem_f: int | float | str
    mem_u: int | float | str
    perx: float | int | str

def _llimt(value: int | float) -> float:
    try:
        conv: Final[float] = round(value / (1024**3), 2)
    except TypeError as exc:
        raise TypeError(f"Se esperaba un numero valido, se recibio: {value}") from exc
    return conv


def _storage_healt(state: Path | str) -> ResultDisk:
    ruta: Path = Path(state)
    uso_disco = shutil.disk_usage(ruta)

    _ttal: int = uso_disco.total
    _ussg: int = uso_disco.used
    _frr: int = uso_disco.free
    _percent_uss: float = round((_ussg / _ttal) * 100, 2) if _ttal > 0 else 0.0

    _res_stor: ResultDisk = {
        "path": str(ruta),
        "total": f"{_llimt(_ttal)}",
        "use": f"{_llimt(_ussg)}",
        "free": f"{_llimt(_frr)}",
        "perx": f"{_percent_uss}",
        "alert": "OK"
    }

    estados: Avisos
    if _percent_uss <= 40.0:
        estados = "OK"
        _res_stor["alert"] = estados
    elif _percent_uss <= 60.0:
        estados = "REVISION"
        _res_stor["alert"] = estados
    elif _percent_uss <= 80.0:
        estados = "ALERTA"
        _res_stor["alert"] = estados
    else:
        estados = "FAIL-DSK"
        _res_stor["alert"] = estados
    
    return _res_stor

def _mappd(package: ResultDisk) -> str:
    return dedent(f"""\
==========================================
Auditor de disco activo y en recoleccion
------------------------------------------
--------------DATOS OBTENIDOS-------------
Ruta analizada: '{package["path"]}'
Espacio total: {package["total"]} GiB
Espacio agotado: {package["use"]} GiB
Espacio libre: {package["free"]} GiB
Porcentaje usado: {package["perx"]}%
Estado de alerta: {package["alert"]} 
------------------------------------------
=========LECTURA DE DISCO COMPLETA========
""")


if __name__ == "__main__":
    _rtas: str = sys.argv[1] if len(sys.argv) >= 2 else "/"
    states: ResultDisk = _storage_healt(Path(_rtas))
    mens: str = _mappd(states)
    print(mens)