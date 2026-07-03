from __future__ import annotations

import random
from datetime import datetime
from typing import Any, List, Optional

from .interface import Interfaz


def generar_mac_aleatoria() -> str:
    return ":".join(f"{random.randint(0, 255):02X}" for _ in range(6))


class Dispositivo:
    def __init__(
        self,
        nombre: str,
        direccion_ip: str,
        tipo_dispositivo: str,
        modelo: str = "",
        version_firmware: str = "",
        ubicacion: str = "",
        sede: str = "",
        area_operativa: str = "",
        marca: str = "",
        id_activo: str = "",
        costo: float = 0.0,
        estado_conectividad: str = "activo",
        disponibilidad_red: str = "Alta",
        fecha_agregado: datetime | None = None,
    ) -> None:
        self.nombre = nombre
        self.direccion_ip = direccion_ip
        self.tipo_dispositivo = tipo_dispositivo
        self.modelo = modelo
        self.version_firmware = version_firmware
        self.ubicacion = ubicacion
        self.sede = sede
        self.area_operativa = area_operativa
        self.marca = marca
        self.id_activo = id_activo
        self.costo = costo
        self.estado_conectividad = estado_conectividad
        self.disponibilidad_red = disponibilidad_red
        self.fecha_agregado = fecha_agregado or datetime.now()
        self.interfaces: List[Interfaz] = []

    def conectar(self) -> str:
        return f"Conectando a {self.nombre} en {self.direccion_ip}"

    def estado(self) -> str:
        return f"{self.nombre} ({self.tipo_dispositivo}) está {self.estado_conectividad}"

    def es_reciente(self, dias: int = 30) -> bool:
        return (datetime.now() - self.fecha_agregado).days <= dias

    def reiniciar(self) -> str:
        return f"Reiniciando {self.nombre}"

    def actualizar_firmware(self, nueva_version: str) -> str:
        anterior = self.version_firmware
        self.version_firmware = nueva_version
        return f"Firmware de {self.nombre} actualizado de {anterior} a {nueva_version}"

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(nombre={self.nombre!r}, direccion_ip={self.direccion_ip!r}, "
            f"tipo_dispositivo={self.tipo_dispositivo!r}, modelo={self.modelo!r}, "
            f"version_firmware={self.version_firmware!r}, ubicacion={self.ubicacion!r}, "
            f"sede={self.sede!r}, area_operativa={self.area_operativa!r}, "
            f"marca={self.marca!r}, id_activo={self.id_activo!r}, "
            f"estado_conectividad={self.estado_conectividad!r}, "
            f"disponibilidad_red={self.disponibilidad_red!r})"
        )

    def agregar_interfaz(self, interfaz: Interfaz) -> None:
        self.interfaces.append(interfaz)

    def obtener_estados_interfaces(self) -> List[str]:
        return [f"{iface.nombre}: {iface.estado}" for iface in self.interfaces]

    def eliminar_interfaz(self, nombre_interfaz: str) -> bool:
        for interfaz in self.interfaces:
            if interfaz.nombre == nombre_interfaz:
                self.interfaces.remove(interfaz)
                return True
        return False


class Router(Dispositivo):
    def __init__(
        self,
        nombre: str,
        direccion_ip: str,
        protocolos_de_ruteo: Optional[List[str]] = None,
        modelo: str = "",
        version_firmware: str = "",
        ubicacion: str = "",
        sede: str = "",
        area_operativa: str = "",
        marca: str = "",
        id_activo: str = "",
        costo: float = 0.0,
        estado_conectividad: str = "activo",
        disponibilidad_red: str = "Alta",
        fecha_agregado: datetime | None = None,
    ) -> None:
        super().__init__(
            nombre=nombre,
            direccion_ip=direccion_ip,
            tipo_dispositivo="router",
            modelo=modelo,
            version_firmware=version_firmware,
            ubicacion=ubicacion,
            sede=sede,
            area_operativa=area_operativa,
            marca=marca,
            id_activo=id_activo,
            costo=costo,
            estado_conectividad=estado_conectividad,
            disponibilidad_red=disponibilidad_red,
            fecha_agregado=fecha_agregado,
        )
        self.protocolos_de_ruteo = protocolos_de_ruteo or []
        self.rutas: List[str] = []

    def agregar_ruta(self, red: str, siguiente_salto: str) -> str:
        ruta = f"{red} vía {siguiente_salto}"
        self.rutas.append(ruta)
        return f"Ruta agregada {ruta}"

    def mostrar_rutas(self) -> List[str]:
        return self.rutas


class Switch(Dispositivo):
    def __init__(
        self,
        nombre: str,
        direccion_ip: str,
        cantidad_puertos: int = 0,
        modelo: str = "",
        version_firmware: str = "",
        ubicacion: str = "",
        sede: str = "",
        area_operativa: str = "",
        marca: str = "",
        id_activo: str = "",
        costo: float = 0.0,
        estado_conectividad: str = "activo",
        disponibilidad_red: str = "Alta",
        fecha_agregado: datetime | None = None,
    ) -> None:
        super().__init__(
            nombre=nombre,
            direccion_ip=direccion_ip,
            tipo_dispositivo="switch",
            modelo=modelo,
            version_firmware=version_firmware,
            ubicacion=ubicacion,
            sede=sede,
            area_operativa=area_operativa,
            marca=marca,
            id_activo=id_activo,
            costo=costo,
            estado_conectividad=estado_conectividad,
            disponibilidad_red=disponibilidad_red,
            fecha_agregado=fecha_agregado,
        )
        self.cantidad_puertos = cantidad_puertos
        self.vlans: List[int] = []

    def agregar_vlan(self, vlan_id: int) -> str:
        if vlan_id in self.vlans:
            return f"VLAN {vlan_id} ya existe"
        self.vlans.append(vlan_id)
        return f"VLAN {vlan_id} agregada"

    def mostrar_vlans(self) -> List[int]:
        return self.vlans

    def eliminar_vlan(self, vlan_id: int) -> str:
        if vlan_id in self.vlans:
            self.vlans.remove(vlan_id)
            return f"VLAN {vlan_id} eliminada"
        return f"VLAN {vlan_id} no encontrada"


class Servidor(Dispositivo):
    def __init__(
        self,
        nombre: str,
        direccion_ip: str,
        tipo_sistema_operativo: str = "Linux",
        modelo: str = "",
        version_firmware: str = "",
        ubicacion: str = "",
        sede: str = "",
        area_operativa: str = "",
        marca: str = "",
        id_activo: str = "",
        costo: float = 0.0,
        estado_conectividad: str = "activo",
        disponibilidad_red: str = "Alta",
        fecha_agregado: datetime | None = None,
    ) -> None:
        super().__init__(
            nombre=nombre,
            direccion_ip=direccion_ip,
            tipo_dispositivo="servidor",
            modelo=modelo,
            version_firmware=version_firmware,
            ubicacion=ubicacion,
            sede=sede,
            area_operativa=area_operativa,
            marca=marca,
            id_activo=id_activo,
            costo=costo,
            estado_conectividad=estado_conectividad,
            disponibilidad_red=disponibilidad_red,
            fecha_agregado=fecha_agregado,
        )
        self.tipo_sistema_operativo = tipo_sistema_operativo
        self.servicios_instalados: List[str] = []
        self.servicios_ejecutando: List[str] = []
        self.agregar_interfaz(
            Interfaz(
                nombre="eth0",
                estado="arriba",
                direccion_mac=generar_mac_aleatoria(),
                velocidad_mbps=1000,
                descripcion="Interfaz por defecto",
            )
        )

    def instalar_servicio(self, servicio: str) -> str:
        if servicio in self.servicios_instalados:
            return f"Servicio {servicio} ya instalado"
        self.servicios_instalados.append(servicio)
        self.servicios_ejecutando.append(servicio)
        return f"Servicio {servicio} instalado"

    def listar_servicios(self) -> List[str]:
        return self.servicios_instalados

    def detener_servicio(self, servicio: str) -> str:
        if servicio not in self.servicios_ejecutando:
            return f"Servicio {servicio} no se está ejecutando"
        self.servicios_ejecutando.remove(servicio)
        return f"Servicio {servicio} detenido"


class Enrutador(Router):
    def __init__(
        self,
        nombre: str,
        direccion_ip: str,
        protocolos_de_ruteo: Optional[List[str]] = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(
            nombre=nombre,
            direccion_ip=direccion_ip,
            protocolos_de_ruteo=protocolos_de_ruteo,
            **kwargs,
        )
        self.tipo_dispositivo = "enrutador"


class Conmutador(Switch):
    def __init__(
        self,
        nombre: str,
        direccion_ip: str,
        cantidad_puertos: int = 0,
        **kwargs: Any,
    ) -> None:
        super().__init__(
            nombre=nombre,
            direccion_ip=direccion_ip,
            cantidad_puertos=cantidad_puertos,
            **kwargs,
        )
        self.tipo_dispositivo = "conmutador"


class Host(Dispositivo):
    def __init__(
        self,
        nombre: str,
        direccion_ip: str,
        sistema_operativo: str = "",
        modelo: str = "",
        version_firmware: str = "",
        ubicacion: str = "",
        sede: str = "",
        area_operativa: str = "",
        marca: str = "",
        id_activo: str = "",
        costo: float = 0.0,
        estado_conectividad: str = "activo",
        disponibilidad_red: str = "Alta",
        fecha_agregado: datetime | None = None,
    ) -> None:
        super().__init__(
            nombre=nombre,
            direccion_ip=direccion_ip,
            tipo_dispositivo="host",
            modelo=modelo,
            version_firmware=version_firmware,
            ubicacion=ubicacion,
            sede=sede,
            area_operativa=area_operativa,
            marca=marca,
            id_activo=id_activo,
            costo=costo,
            estado_conectividad=estado_conectividad,
            disponibilidad_red=disponibilidad_red,
            fecha_agregado=fecha_agregado,
        )
        self.sistema_operativo = sistema_operativo
        self.agregar_interfaz(
            Interfaz(
                nombre="eth0",
                estado="arriba",
                direccion_mac=generar_mac_aleatoria(),
                velocidad_mbps=1000,
                descripcion="Interfaz por defecto",
            )
        )
