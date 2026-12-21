"""Mide disponibilidad, respuesta funcional y latencia del portal."""

import argparse
import json
import math
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


def medir(url, version, limite, solicitudes):
    errores = 0
    latencias = []
    for indice in range(solicitudes):
        ruta = "/salud" if indice % 2 == 0 else "/pedidos/limite"
        inicio = time.perf_counter()
        try:
            with urlopen(url.rstrip("/") + ruta, timeout=3) as respuesta:
                datos = json.load(respuesta)
                if respuesta.status != 200 or datos.get("version") != version:
                    raise ValueError(f"HTTP {respuesta.status} o versión inesperada: {datos}")
                if ruta == "/salud" and datos.get("estado") != "activo":
                    raise ValueError(f"Estado inesperado: {datos.get('estado')!r}")
                if ruta == "/pedidos/limite" and datos.get("limite") != limite:
                    raise ValueError(f"Límite recibido {datos.get('limite')!r}, esperado {limite}")
        except (URLError, TimeoutError, OSError, ValueError, AttributeError) as error:
            errores += 1
            print(f"Error en {ruta}: {error}", file=sys.stderr)
        finally:
            latencias.append((time.perf_counter() - inicio) * 1000)

    latencias.sort()
    p90 = latencias[math.ceil(solicitudes * 0.90) - 1]
    tasa = errores / solicitudes * 100
    return {
        "solicitudes": solicitudes,
        "errores": errores,
        "tasa_errores_pct": tasa,
        "latencia_p90_ms": round(p90, 2),
        "decision": "ACEPTADA" if tasa <= 1 and p90 <= 500 else "RECHAZADA",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--limite", type=int, default=5)
    parser.add_argument("--solicitudes", type=int, default=20)
    parser.add_argument("--salida", type=Path)
    args = parser.parse_args()
    if args.solicitudes < 20:
        parser.error("--solicitudes debe ser al menos 20")

    resultado = medir(args.url, args.version, args.limite, args.solicitudes)
    contenido = json.dumps(resultado, indent=2) + "\n"
    print(contenido, end="")
    if args.salida:
        args.salida.write_text(contenido, encoding="utf-8")
    return 0 if resultado["decision"] == "ACEPTADA" else 1


if __name__ == "__main__":
    sys.exit(main())
