import json
import os
import threading
import unittest
from http.client import HTTPConnection
from http.server import HTTPServer
from unittest.mock import patch

from app.main import Manejador, estado_por_tiempo


class PruebasEstado(unittest.TestCase):
    def test_respuesta_rapida(self):
        self.assertEqual(estado_por_tiempo(200), "saludable")

    def test_limite_aceptable(self):
        self.assertEqual(estado_por_tiempo(500), "saludable")

    def test_respuesta_lenta(self):
        self.assertEqual(estado_por_tiempo(750), "revisar")

    def test_rechaza_tiempo_negativo(self):
        with self.assertRaises(ValueError):
            estado_por_tiempo(-1)

    def test_supera_limite_aceptable(self):
        self.assertEqual(estado_por_tiempo(501), "revisar")


class PruebasSalud(unittest.TestCase):
    def setUp(self):
        self.servidor = HTTPServer(("127.0.0.1", 0), Manejador)
        self.addCleanup(self.servidor.server_close)

        hilo = threading.Thread(target=self.servidor.serve_forever)
        hilo.start()
        self.addCleanup(hilo.join)
        self.addCleanup(self.servidor.shutdown)

    def consultar_salud(self):
        conexion = HTTPConnection(
            "127.0.0.1", self.servidor.server_port, timeout=5
        )
        try:
            conexion.request("GET", "/salud")
            respuesta = conexion.getresponse()
            datos = json.loads(respuesta.read())
            return respuesta.status, datos["estado"]
        finally:
            conexion.close()

    def test_salud_sin_variable(self):
        with patch.dict(os.environ):
            os.environ.pop("MAINTENANCE_MODE", None)
            self.assertEqual(self.consultar_salud(), (200, "activo"))

    def test_salud_con_mantenimiento_desactivado(self):
        with patch.dict(os.environ, {"MAINTENANCE_MODE": "false"}):
            self.assertEqual(self.consultar_salud(), (200, "activo"))

    def test_salud_con_mantenimiento_activado(self):
        with patch.dict(os.environ, {"MAINTENANCE_MODE": "true"}):
            self.assertEqual(self.consultar_salud(), (503, "mantenimiento"))


if __name__ == "__main__":
    unittest.main()