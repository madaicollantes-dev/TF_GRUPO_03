from __future__ import annotations


class Interfaz:
    def __init__(
        self,
        nombre: str,
        estado: str = "abajo",
        direccion_mac: str = "",
        velocidad_mbps: int = 0,
        descripcion: str = "",
    ) -> None:
        self.nombre = nombre
        self.estado = estado
        self.direccion_mac = direccion_mac
        self.velocidad_mbps = velocidad_mbps
        self.descripcion = descripcion

    def levantar(self) -> str:
        self.estado = "arriba"
        return f"Interfaz {self.nombre} está arriba"

    def bajar(self) -> str:
        self.estado = "abajo"
        return f"Interfaz {self.nombre} está abajo"
