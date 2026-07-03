from tf03.device import Conmutador, Dispositivo, Enrutador, Servidor
from tf03.interface import Interfaz


def test_device_repr() -> None:
    dispositivo = Dispositivo(
        nombre="Switch1",
        direccion_ip="10.0.0.1",
        tipo_dispositivo="conmutador",
        modelo="S100",
        version_firmware="2.0.0",
        ubicacion="Oficina",
    )

    assert "Switch1" in repr(dispositivo)
    assert "10.0.0.1" in repr(dispositivo)
    assert "conmutador" in repr(dispositivo)
    assert "S100" in repr(dispositivo)
    assert "Oficina" in repr(dispositivo)


def test_device_connect_status() -> None:
    dispositivo = Dispositivo("Switch1", "10.0.0.1", "conmutador")
    assert dispositivo.conectar() == "Conectando a Switch1 en 10.0.0.1"
    assert dispositivo.estado() == "Switch1 (conmutador) está activo"


def test_device_reboot_update_firmware() -> None:
    dispositivo = Dispositivo("Switch1", "10.0.0.1", "conmutador", version_firmware="2.0.0")
    assert dispositivo.reiniciar() == "Reiniciando Switch1"
    assert dispositivo.actualizar_firmware("2.1.0") == "Firmware de Switch1 actualizado de 2.0.0 a 2.1.0"
    assert dispositivo.version_firmware == "2.1.0"


def test_interface_lifecycle() -> None:
    interfaz = Interfaz(
        nombre="eth0",
        estado="abajo",
        direccion_mac="00:1A:2B:3C:4D:5E",
        velocidad_mbps=1000,
        descripcion="Enlace ascendente",
    )

    assert interfaz.levantar() == "Interfaz eth0 está arriba"
    assert interfaz.estado == "arriba"
    assert interfaz.bajar() == "Interfaz eth0 está abajo"
    assert interfaz.estado == "abajo"


def test_device_interfaces() -> None:
    dispositivo = Dispositivo("Switch1", "10.0.0.1", "conmutador")
    iface = Interfaz(nombre="eth0", estado="arriba")

    dispositivo.agregar_interfaz(iface)
    assert dispositivo.obtener_estados_interfaces() == ["eth0: arriba"]
    assert dispositivo.eliminar_interfaz("eth0") is True
    assert dispositivo.obtener_estados_interfaces() == []
    assert dispositivo.eliminar_interfaz("eth0") is False


def test_router_routes() -> None:
    enrutador = Enrutador("R1", "192.168.0.1", protocolos_de_ruteo=["OSPF"])

    assert enrutador.tipo_dispositivo == "enrutador"
    assert enrutador.agregar_ruta("10.0.0.0/24", "192.168.0.254") == "Ruta agregada 10.0.0.0/24 vía 192.168.0.254"
    assert enrutador.mostrar_rutas() == ["10.0.0.0/24 vía 192.168.0.254"]


def test_switch_vlans() -> None:
    conmutador = Conmutador("SW1", "192.168.1.1", cantidad_puertos=48)

    assert conmutador.agregar_vlan(10) == "VLAN 10 agregada"
    assert conmutador.agregar_vlan(10) == "VLAN 10 ya existe"
    assert conmutador.mostrar_vlans() == [10]
    assert conmutador.eliminar_vlan(10) == "VLAN 10 eliminada"
    assert conmutador.eliminar_vlan(20) == "VLAN 20 no encontrada"


def test_server_services() -> None:
    servidor = Servidor("WEB1", "10.0.0.10", tipo_sistema_operativo="Linux")

    assert servidor.tipo_dispositivo == "servidor"
    assert servidor.instalar_servicio("nginx") == "Servicio nginx instalado"
    assert servidor.instalar_servicio("nginx") == "Servicio nginx ya instalado"
    assert servidor.listar_servicios() == ["nginx"]
    assert servidor.detener_servicio("nginx") == "Servicio nginx detenido"
    assert servidor.detener_servicio("nginx") == "Servicio nginx no se está ejecutando"
