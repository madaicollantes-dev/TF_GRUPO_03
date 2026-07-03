import os
import subprocess
from datetime import datetime, timedelta
from typing import Any, Callable, List

from .device import Switch, Dispositivo, Router, Servidor, Host
from .interface import Interfaz

RESET = "\u001b[0m"
NEGRITA = "\u001b[1m"
CELESTE = "\u001b[36m"
VERDE = "\u001b[32m"
AMARILLO = "\u001b[33m"
ROJO = "\u001b[31m"


def color(text: str, code: str, width: int | None = None) -> str:
    padded = text.ljust(width) if width is not None else text
    return f"{code}{padded}{RESET}"


def encabezado(text: str) -> str:
    return color(text, CELESTE + NEGRITA)


def limpiar_pantalla() -> None:
    comando = "cls" if os.name == "nt" else "clear"
    subprocess.run(comando, shell=True, check=False)


def esperar_continuar() -> None:
    input(color("Presione Enter para regresar a Menu Principal...", CELESTE) + " ")


def ajustar_columnas(ws: Any) -> None:
    from openpyxl.utils import get_column_letter

    for indice, column_cells in enumerate(ws.iter_cols(), start=1):
        ancho_maximo = max(
            len(str(cell.value)) if cell.value is not None else 0 for cell in column_cells
        )
        columna = get_column_letter(indice)
        ws.column_dimensions[columna].width = min(max(ancho_maximo + 2, 12), 40)


def agrupar_dispositivos_por_sede_area(dispositivos: List[Dispositivo]) -> dict[tuple[str, str], List[Dispositivo]]:
    grupos: dict[tuple[str, str], List[Dispositivo]] = {}
    for dispositivo in dispositivos:
        clave = (dispositivo.sede, dispositivo.area_operativa)
        grupos.setdefault(clave, []).append(dispositivo)
    return grupos


def crear_hoja_inventario_activos(wb: Any, dispositivos: List[Dispositivo]) -> None:
    ws = wb.create_sheet("Inventario Activos")
    encabezados = [
        "Sede",
        "Área Operativa",
        "Nombre",
        "Tipo",
        "Marca",
        "ID",
        "Costo",
        "Estado de Conectividad",
        "Disponibilidad de Red",
        "Fecha Agregado",
    ]
    ws.append(encabezados)

    activos = [d for d in dispositivos if d.estado_conectividad.lower() == "activo"]
    for dispositivo in sorted(activos, key=lambda x: (x.sede, x.area_operativa, x.nombre)):
        ws.append([
            dispositivo.sede,
            dispositivo.area_operativa,
            dispositivo.nombre,
            dispositivo.tipo_dispositivo,
            dispositivo.marca,
            dispositivo.id_activo,
            dispositivo.costo,
            dispositivo.estado_conectividad,
            dispositivo.disponibilidad_red,
            dispositivo.fecha_agregado.strftime("%Y-%m-%d"),
        ])

    ajustar_columnas(ws)


def crear_hoja_conectividad(wb: Any, dispositivos: List[Dispositivo]) -> None:
    ws = wb.create_sheet("Conectividad")
    encabezados = [
        "Sede",
        "Área Operativa",
        "Nombre",
        "Tipo",
        "Estado de Conectividad",
        "Disponibilidad de Red",
        "Marca",
        "ID",
        "Costo",
    ]
    ws.append(encabezados)

    for dispositivo in sorted(dispositivos, key=lambda x: (x.sede, x.area_operativa, x.nombre)):
        ws.append([
            dispositivo.sede,
            dispositivo.area_operativa,
            dispositivo.nombre,
            dispositivo.tipo_dispositivo,
            dispositivo.estado_conectividad,
            dispositivo.disponibilidad_red,
            dispositivo.marca,
            dispositivo.id_activo,
            dispositivo.costo,
        ])

    ajustar_columnas(ws)


def crear_hoja_recientes(wb: Any, dispositivos: List[Dispositivo]) -> None:
    ws = wb.create_sheet("Equipos Recientes")
    encabezados = [
        "Sede",
        "Área Operativa",
        "Nombre",
        "Tipo",
        "Marca",
        "ID",
        "Costo",
        "Fecha Agregado",
        "Estado de Conectividad",
    ]
    ws.append(encabezados)

    recientes = [d for d in dispositivos if d.es_reciente(30)]
    for dispositivo in sorted(recientes, key=lambda x: (x.fecha_agregado, x.sede, x.area_operativa)):
        ws.append([
            dispositivo.sede,
            dispositivo.area_operativa,
            dispositivo.nombre,
            dispositivo.tipo_dispositivo,
            dispositivo.marca,
            dispositivo.id_activo,
            dispositivo.costo,
            dispositivo.fecha_agregado.strftime("%Y-%m-%d"),
            dispositivo.estado_conectividad,
        ])

    ajustar_columnas(ws)


def crear_hoja_grafico_activos_inactivos(wb: Any, dispositivos: List[Dispositivo]) -> None:
    from openpyxl.chart import BarChart, Reference

    ws = wb.create_sheet("Gráfico Activos/Inactivos")
    encabezados = ["Grupo", "Activos", "Inactivos"]
    ws.append(encabezados)

    grupos = agrupar_dispositivos_por_sede_area(dispositivos)
    for (sede, area), items in sorted(grupos.items(), key=lambda x: (x[0][0], x[0][1])):
        activos = sum(1 for d in items if d.estado_conectividad.lower() == "activo")
        inactivos = len(items) - activos
        ws.append([f"{sede} / {area}", activos, inactivos])

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Activos vs Inactivos por Sede y Área"
    chart.y_axis.title = "Cantidad"
    chart.x_axis.title = "Grupo"

    data = Reference(ws, min_col=2, max_col=3, min_row=1, max_row=ws.max_row)
    categories = Reference(ws, min_col=1, min_row=2, max_row=ws.max_row)
    chart.add_data(data, titles_from_data=True)  # type: ignore[reportUnknownMemberType]
    chart.set_categories(categories)  # type: ignore[reportUnknownMemberType]
    ws.add_chart(chart, "E3")

    ajustar_columnas(ws)


def crear_hoja_totales_area_sede(wb: Any, dispositivos: List[Dispositivo]) -> None:
    ws = wb.create_sheet("Totales por Área y Sede")
    encabezados = [
        "Sede",
        "Área Operativa",
        "Nombre",
        "Tipo",
        "Marca",
        "ID",
        "Costo",
        "Estado de Conectividad",
    ]
    ws.append(encabezados)

    grupos = agrupar_dispositivos_por_sede_area(dispositivos)
    for (sede, area), items in sorted(grupos.items(), key=lambda x: (x[0][0], x[0][1])):
        for dispositivo in sorted(items, key=lambda x: x.nombre):
            ws.append([
                sede,
                area,
                dispositivo.nombre,
                dispositivo.tipo_dispositivo,
                dispositivo.marca,
                dispositivo.id_activo,
                dispositivo.costo,
                dispositivo.estado_conectividad,
            ])

    ajustar_columnas(ws)


def generar_reporte_excel(opcion: str, dispositivos: List[Dispositivo]) -> None:
    try:
        from openpyxl import Workbook
    except ImportError:
        print("Instale openpyxl antes de usar el generador de reportes: python -m pip install openpyxl")
        return

    carpeta_reportes = r"C:\Users\madgonzales\Desktop\madgonzales\Python clases\TF_03_Reportes"
    
    if not os.path.exists(carpeta_reportes):
        os.makedirs(carpeta_reportes)

    nombre_archivo = f"reporte_tf03_opcion_{opcion}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    ruta_final = os.path.join(carpeta_reportes, nombre_archivo)
    
    wb = Workbook()

    if opcion == "1":
        crear_hoja_inventario_activos(wb, dispositivos)
    elif opcion == "2":
        crear_hoja_conectividad(wb, dispositivos)
    elif opcion == "3":
        crear_hoja_recientes(wb, dispositivos)
    elif opcion == "4":
        crear_hoja_grafico_activos_inactivos(wb, dispositivos)
    elif opcion == "5":
        crear_hoja_totales_area_sede(wb, dispositivos)
    elif opcion == "6":
        crear_hoja_inventario_activos(wb, dispositivos)
        crear_hoja_conectividad(wb, dispositivos)
        crear_hoja_recientes(wb, dispositivos)
        crear_hoja_grafico_activos_inactivos(wb, dispositivos)
        crear_hoja_totales_area_sede(wb, dispositivos)
    else:
        print("Opción inválida. No se generó ningún reporte.")
        return

    if "Sheet" in wb.sheetnames:
        wb.remove(wb["Sheet"])

    wb.save(ruta_final)
    print(f"\nReporte Excel generado en: {ruta_final}")


def leer_texto(prompt: str, valor_defecto: str = "") -> str:
    valor = input(f"{prompt} [{valor_defecto}]: ").strip()
    return valor if valor else valor_defecto


def leer_flotante(prompt: str, valor_defecto: float = 0.0) -> float:
    texto = input(f"{prompt} [{valor_defecto}]: ").strip()
    if not texto:
        return valor_defecto
    try:
        return float(texto)
    except ValueError:
        print("Valor numérico inválido. Se usará el valor por defecto.")
        return valor_defecto


def leer_fecha(prompt: str) -> datetime:
    texto = input(f"{prompt} [YYYY-MM-DD, vacío para hoy]: ").strip()
    if not texto:
        return datetime.now()
    try:
        return datetime.strptime(texto, "%Y-%m-%d")
    except ValueError:
        print("Formato de fecha inválido. Se usará la fecha actual.")
        return datetime.now()


def imprimir_tabla(
    encabezados: List[str],
    filas: List[List[str]],
    estilos_celda: dict[int, Callable[[str, int], str]] | None = None,
) -> None:
    if not filas:
        print("No hay datos para mostrar.")
        return

    anchos = [max(len(str(valor)) for valor in columna) for columna in zip(encabezados, *filas)]
    encabezado_formateado = " | ".join(
        color(encabezado.upper(), CELESTE + NEGRITA, anchos[i])
        for i, encabezado in enumerate(encabezados)
    )
    separador = "-+-".join("-" * ancho for ancho in anchos)

    print(encabezado_formateado)
    print(separador)
    for fila in filas:
        fila_formateada = []
        for i, valor in enumerate(fila):
            texto = str(valor).upper() if i == 5 else str(valor)
            if estilos_celda and i in estilos_celda:
                fila_formateada.append(estilos_celda[i](texto, anchos[i]))
            else:
                fila_formateada.append(texto.ljust(anchos[i]))
        print(" | ".join(fila_formateada))


def mostrar_dispositivos(dispositivos: List[Dispositivo], filtro_estado: str | None = None) -> None:
    if filtro_estado:
        dispositivos = [d for d in dispositivos if d.estado_conectividad.lower() == filtro_estado.lower()]
        titulo_estado = filtro_estado.capitalize()
    else:
        titulo_estado = "Todos"

    print(encabezado(f"Dispositivos {titulo_estado}"))
    if not dispositivos:
        print("No hay dispositivos para mostrar.")
        return

    encabezados = [
        "Nombre",
        "Tipo",
        "IP",
        "Sede",
        "Área",
        "Estado",
        "Disponibilidad",
        "Marca",
        "Modelo",
        "ID",
        "Fecha Agregado",
        "Interfaces MAC",
    ]

    filas = []
    for dispositivo in dispositivos:
        interfaces = getattr(dispositivo, "interfaces", []) or []
        macs = ", ".join(
            str(getattr(iface, "direccion_mac", ""))
            for iface in interfaces
            if getattr(iface, "direccion_mac", "")
        ) or "-"

        fecha_agregado = getattr(dispositivo, "fecha_agregado", None)
        if hasattr(fecha_agregado, "strftime"):
            fecha_texto = fecha_agregado.strftime("%Y-%m-%d")
        else:
            fecha_texto = str(fecha_agregado) if fecha_agregado is not None else "-"

        fila = [
            getattr(dispositivo, "nombre", "-"),
            getattr(dispositivo, "tipo_dispositivo", "-"),
            getattr(dispositivo, "direccion_ip", "-"),
            getattr(dispositivo, "sede", "-"),
            getattr(dispositivo, "area_operativa", "-"),
            getattr(dispositivo, "estado_conectividad", "-"),
            getattr(dispositivo, "disponibilidad_red", "-"),
            getattr(dispositivo, "marca", "-"),
            getattr(dispositivo, "modelo", "-"),
            getattr(dispositivo, "id_activo", "-"),
            fecha_texto,
            macs,
        ]
        filas.append(fila)

    estilos_estado: dict[int, Callable[[str, int], str]] = {
        5: lambda valor, ancho: color(
            valor.upper(),
            VERDE if valor.lower() == "activo" else ROJO if valor.lower() == "inactivo" else RESET,
            ancho,
        )
    }

    imprimir_tabla(encabezados, filas, estilos_celda=estilos_estado)


def seleccionar_tipo_dispositivo() -> str:
    print("Seleccione el tipo de dispositivo:")
    print("1. Router")
    print("2. Switch")
    print("3. Servidor")
    print("4. Host")

    opcion = input("Opción (1-4): ").strip()
    tipos = {
        "1": "router",
        "2": "switch",
        "3": "servidor",
        "4": "host",
    }
    return tipos.get(opcion, "host")


def crear_dispositivo_interactivo() -> Dispositivo:
    tipo = seleccionar_tipo_dispositivo()
    nombre = leer_texto("Nombre")
    direccion_ip = leer_texto("Dirección IP")
    sede = leer_texto("Sede")
    area_operativa = leer_texto("Área Operativa")
    marca = leer_texto("Marca")
    id_activo = leer_texto("ID de Activo")
    costo = leer_flotante("Costo")
    estado_conectividad = leer_texto("Estado de Conectividad", "activo")
    disponibilidad_red = leer_texto("Disponibilidad de Red", "Alta")
    fecha_agregado = leer_fecha("Fecha de Agregado")
    modelo = leer_texto("Modelo", "")

    if tipo == "router":
        protocolos = leer_texto("Protocolos de ruteo (separados por comas)", "").split(",")
        protocolos = [p.strip() for p in protocolos if p.strip()]
        return Router(
            nombre=nombre,
            direccion_ip=direccion_ip,
            protocolos_de_ruteo=protocolos,
            modelo=modelo,
            ubicacion=leer_texto("Ubicación"),
            sede=sede,
            area_operativa=area_operativa,
            marca=marca,
            id_activo=id_activo,
            costo=costo,
            estado_conectividad=estado_conectividad,
            disponibilidad_red=disponibilidad_red,
            fecha_agregado=fecha_agregado,
        )

    if tipo == "switch":
        cantidad_puertos = int(leer_flotante("Cantidad de puertos", 0))
        return Switch(
            nombre=nombre,
            direccion_ip=direccion_ip,
            cantidad_puertos=cantidad_puertos,
            modelo=modelo,
            ubicacion=leer_texto("Ubicación"),
            sede=sede,
            area_operativa=area_operativa,
            marca=marca,
            id_activo=id_activo,
            costo=costo,
            estado_conectividad=estado_conectividad,
            disponibilidad_red=disponibilidad_red,
            fecha_agregado=fecha_agregado,
        )

    if tipo == "servidor":
        sistema_operativo = leer_texto("Sistema Operativo", "Linux")
        return Servidor(
            nombre=nombre,
            direccion_ip=direccion_ip,
            tipo_sistema_operativo=sistema_operativo,
            modelo=modelo,
            ubicacion=leer_texto("Ubicación"),
            sede=sede,
            area_operativa=area_operativa,
            marca=marca,
            id_activo=id_activo,
            costo=costo,
            estado_conectividad=estado_conectividad,
            disponibilidad_red=disponibilidad_red,
            fecha_agregado=fecha_agregado,
        )

    return Host(
        nombre=nombre,
        direccion_ip=direccion_ip,
        sistema_operativo=leer_texto("Sistema Operativo", "Windows"),
        modelo=modelo,
        ubicacion=leer_texto("Ubicación"),
        sede=sede,
        area_operativa=area_operativa,
        marca=marca,
        id_activo=id_activo,
        costo=costo,
        estado_conectividad=estado_conectividad,
        disponibilidad_red=disponibilidad_red,
        fecha_agregado=fecha_agregado,
    )


def mostrar_menu_principal() -> str:
    print(color("Sistema TF03 - Gestión de Dispositivos", NEGRITA + CELESTE))
    print("1. Listar todos los dispositivos")
    print("2. Generar reporte Excel")
    print("3. Ingresar un dispositivo nuevo")
    print("4. Actualizar un dispositivo")
    print("5. Eliminar un dispositivo")
    print("6. Salir")

    return input("Opción (1-6): ").strip()


def eliminar_dispositivo(dispositivos: List[Dispositivo]) -> None:
    if not dispositivos:
        print(color("No hay dispositivos para eliminar.", ROJO))
        return

    print(encabezado("Seleccione el dispositivo a eliminar:"))
    for i, dispositivo in enumerate(dispositivos, 1):
        print(f"{i}. {dispositivo.nombre} ({dispositivo.tipo_dispositivo}) - IP: {dispositivo.direccion_ip}")

    try:
        indice = int(input("Número del dispositivo (0 para cancelar): ").strip()) - 1
        if indice == -1:
            print(color("Operación cancelada.", AMARILLO))
            return
        if 0 <= indice < len(dispositivos):
            dispositivo_eliminado = dispositivos.pop(indice)
            print(color(f"Dispositivo '{dispositivo_eliminado.nombre}' eliminado correctamente.", VERDE))
        else:
            print(color("Índice inválido.", ROJO))
    except ValueError:
        print(color("Entrada inválida.", ROJO))


def actualizar_dispositivo(dispositivos: List[Dispositivo]) -> None:
    if not dispositivos:
        print(color("No hay dispositivos para actualizar.", ROJO))
        return

    print(encabezado("Seleccione el dispositivo a actualizar:"))
    for i, dispositivo in enumerate(dispositivos, 1):
        print(f"{i}. {dispositivo.nombre} ({dispositivo.tipo_dispositivo}) - IP: {dispositivo.direccion_ip}")

    try:
        indice = int(input("Número del dispositivo (0 para cancelar): ").strip()) - 1
        if indice == -1:
            print(color("Operación cancelada.", AMARILLO))
            return
        if 0 <= indice < len(dispositivos):
            dispositivo = dispositivos[indice]
            print(encabezado(f"Actualizando: {dispositivo.nombre}"))
            print("Deje en blanco para mantener el valor actual.")

            nuevo_nombre = leer_texto(f"Nombre [{dispositivo.nombre}]", dispositivo.nombre)
            nueva_ip = leer_texto(f"Dirección IP [{dispositivo.direccion_ip}]", dispositivo.direccion_ip)
            nueva_sede = leer_texto(f"Sede [{dispositivo.sede}]", dispositivo.sede)
            nueva_area = leer_texto(f"Área Operativa [{dispositivo.area_operativa}]", dispositivo.area_operativa)
            nueva_marca = leer_texto(f"Marca [{dispositivo.marca}]", dispositivo.marca)
            nuevo_id_activo = leer_texto(f"ID de Activo [{dispositivo.id_activo}]", dispositivo.id_activo)
            nuevo_costo_str = input(f"Costo [{dispositivo.costo}]: ").strip()
            nuevo_estado = leer_texto(
                f"Estado de Conectividad [{dispositivo.estado_conectividad}]", dispositivo.estado_conectividad
            )
            nueva_disponibilidad = leer_texto(
                f"Disponibilidad de Red [{dispositivo.disponibilidad_red}]", dispositivo.disponibilidad_red
            )

            dispositivo.nombre = nuevo_nombre
            dispositivo.direccion_ip = nueva_ip
            dispositivo.sede = nueva_sede
            dispositivo.area_operativa = nueva_area
            dispositivo.marca = nueva_marca
            dispositivo.id_activo = nuevo_id_activo
            if nuevo_costo_str:
                try:
                    dispositivo.costo = float(nuevo_costo_str)
                except ValueError:
                    print(color("Costo no válido, se mantiene el anterior.", AMARILLO))
            dispositivo.estado_conectividad = nuevo_estado
            dispositivo.disponibilidad_red = nueva_disponibilidad

            print(color("Dispositivo actualizado correctamente.", VERDE))
        else:
            print(color("Índice inválido.", ROJO))
    except ValueError:
        print(color("Entrada inválida.", ROJO))


def mostrar_menu_reporte() -> str:
    print(color("Generador de reportes Excel TF03", NEGRITA + CELESTE))
    print("Seleccione una opción de reporte:")
    print("1. Inventario de Activos por Sede y Área Operativa")
    print("2. Estado de Conectividad y Disponibilidad de Red")
    print("3. Inventario de los equipos recién agregados al sistema")
    print("4. Gráfico por sede y área de equipos activos o inactivos")
    print("5. Reporte ordenado de cantidad de dispositivos por área y sede")
    print("6. Generar todos los reportes en un solo archivo")
    print("7. Volver al menú principal")

    return input("Opción (1-7): ").strip()


def principal() -> None:
    dispositivos = crear_dispositivos_ejemplo()

    while True:
        limpiar_pantalla()
        opcion = mostrar_menu_principal()

        if opcion == "1":
            limpiar_pantalla()
            mostrar_dispositivos(dispositivos)
            esperar_continuar()
        elif opcion == "2":
            limpiar_pantalla()
            opcion_reporte = mostrar_menu_reporte()
            if opcion_reporte == "7":
                continue
            generar_reporte_excel(opcion_reporte, dispositivos)
            esperar_continuar()
        elif opcion == "3":
            limpiar_pantalla()
            dispositivo_nuevo = crear_dispositivo_interactivo()
            dispositivos.append(dispositivo_nuevo)
            print(color("Dispositivo agregado correctamente.", VERDE))
            esperar_continuar()
        elif opcion == "4":
            limpiar_pantalla()
            actualizar_dispositivo(dispositivos)
            esperar_continuar()
        elif opcion == "5":
            limpiar_pantalla()
            eliminar_dispositivo(dispositivos)
            esperar_continuar()
        elif opcion == "6":
            print(color("Cerrando el sistema de Gestion TF03.", CELESTE))
            break
        else:
            print(color("Opción inválida, intente nuevamente.", ROJO))
            esperar_continuar()


def crear_dispositivos_ejemplo() -> List[Dispositivo]:
    router = Router(
        nombre="Router1",
        direccion_ip="192.168.0.1",
        protocolos_de_ruteo=["OSPF", "BGP"],
        modelo="XR500",
        ubicacion="Sede Central",
        sede="Sede Central",
        area_operativa="Red",
        marca="Cisco",
        id_activo="EQ-001",
        costo=12500.0,
        estado_conectividad="activo",
        disponibilidad_red="Alta",
        fecha_agregado=datetime.now() - timedelta(days=7),
    )
    router.conectar()
    router.agregar_interfaz(
        Interfaz(
            nombre="eth0",
            estado="arriba",
            direccion_mac="00:1A:2B:3C:4D:5E",
            velocidad_mbps=1000,
            descripcion="Enlace ascendente al switch central",
        )
    )
    router.agregar_interfaz(
        Interfaz(
            nombre="eth1",
            estado="abajo",
            direccion_mac="00:1A:2B:3C:4D:5F",
            velocidad_mbps=1000,
            descripcion="Respaldo WAN",
        )
    )

    switch = Switch(
        nombre="Switch1",
        direccion_ip="192.168.1.1",
        cantidad_puertos=48,
        ubicacion="Sede Central",
        sede="Sede Central",
        area_operativa="Red",
        marca="Huawei",
        id_activo="EQ-002",
        costo=4800.0,
        estado_conectividad="activo",
        disponibilidad_red="Alta",
        fecha_agregado=datetime.now() - timedelta(days=40),
    )
    switch.agregar_interfaz(
        Interfaz(
            nombre="Fa0/0",
            estado="arriba",
            direccion_mac="00:1A:2B:3C:4D:60",
            velocidad_mbps=1000,
            descripcion="Uplink al router",
        )
    )

    servidor = Servidor(
        nombre="WEB1",
        direccion_ip="10.0.0.10",
        tipo_sistema_operativo="Linux",
        ubicacion="Sede Central",
        sede="Sede Central",
        area_operativa="Data Center",
        marca="Dell",
        id_activo="EQ-003",
        costo=15000.0,
        estado_conectividad="inactivo",
        disponibilidad_red="Baja",
        fecha_agregado=datetime.now() - timedelta(days=3),
    )

    host1 = Host(
        nombre="PC-Soporte1",
        direccion_ip="10.10.1.20",
        sistema_operativo="Windows 11",
        ubicacion="Sede Norte",
        sede="Sede Norte",
        area_operativa="Soporte",
        marca="HP",
        id_activo="EQ-004",
        costo=900.0,
        estado_conectividad="activo",
        disponibilidad_red="Media",
        fecha_agregado=datetime.now() - timedelta(days=10),
    )

    host2 = Host(
        nombre="PC-Operativo1",
        direccion_ip="10.20.1.25",
        sistema_operativo="Windows 10",
        ubicacion="Sede Sur",
        sede="Sede Sur",
        area_operativa="Operaciones",
        marca="Lenovo",
        id_activo="EQ-005",
        costo=850.0,
        estado_conectividad="inactivo",
        disponibilidad_red="Baja",
        fecha_agregado=datetime.now() - timedelta(days=60),
    )

    return [router, switch, servidor, host1, host2]


def main() -> None:
    principal()


if __name__ == "__main__":
    main()


