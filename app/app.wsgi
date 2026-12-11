import html
import platform
from datetime import datetime

DEPARTAMENTOS = [
    ("Informática", "Aula 12"),
    ("Matemáticas", "Aula 3"),
    ("Lengua", "Aula 7"),
    ("Inglés", "Aula 9"),
]


def application(environ, start_response):
    if environ.get("PATH_INFO", "/") not in ("", "/"):
        start_response("404 Not Found", [("Content-Type", "text/plain; charset=utf-8")])
        return ["Página no encontrada".encode("utf-8")]

    usuario = environ.get("REMOTE_USER", "anónimo")
    filas = "".join(
        f"<tr><td>{html.escape(nombre)}</td><td>{html.escape(aula)}</td></tr>"
        for nombre, aula in DEPARTAMENTOS
    )
    pagina = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Departamentos</title>
<style>
body {{ font-family: sans-serif; margin: 2em; }}
table {{ border-collapse: collapse; }}
td, th {{ border: 1px solid #999; padding: 6px 14px; }}
</style>
</head>
<body>
<h1>Departamentos del centro</h1>
<table><tr><th>Departamento</th><th>Ubicación</th></tr>{filas}</table>
<p>Usuario identificado: <strong>{html.escape(usuario)}</strong></p>
<p>Python {platform.python_version()} con mod_wsgi - {datetime.now():%d/%m/%Y %H:%M:%S}</p>
</body>
</html>"""
    cuerpo = pagina.encode("utf-8")
    start_response("200 OK", [
        ("Content-Type", "text/html; charset=utf-8"),
        ("Content-Length", str(len(cuerpo))),
    ])
    return [cuerpo]
