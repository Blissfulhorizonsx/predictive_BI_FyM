from modelos.usuario import registrar_usuario, autenticar
from modelos.empresas import listar_empresas, crear_empresa, actualizar_presupuesto
from modelos.movimiento_financieros import (
    obtener_categorias,
    crear_categoria,
    insertar_movimiento,
    listar_movimientos,
    eliminar_movimiento,
    total_gastos_por_categoria,
    construir_matriz_gastos,
)
from modelos.proyeccion import (
    calcular_recta,
    calcular_punto_equilibrio,
    proyectar,
    evaluar_riesgo,
    guardar_proyeccion,
)
from vista.validaciones import (
    pedir_texto,
    pedir_entero,
    pedir_decimal,
    pedir_fecha,
    pedir_opcion,
)
from vista.graficos import mostrar_dashboard_financiero


def menu_inicio():
    while True:
        print("\n" + "=" * 45)
        print("   PREDICTIVE BI — GESTIÓN FINANCIERA PYME")
        print("=" * 45)
        print("1. Iniciar sesión")
        print("2. Registrar nuevo usuario")
        print("0. Salir")

        opcion = pedir_opcion("Seleccione una opción: ", ["1", "2", "0"])

        if opcion == "1":
            nombre = pedir_texto("Usuario: ")
            contrasena = pedir_texto("Contraseña: ")
            usuario = autenticar(nombre, contrasena)
            if usuario:
                print(f"\nBienvenido, {usuario['nombre']}.")
                menu_empresas(usuario)
            else:
                print("\nCredenciales incorrectas.")

        elif opcion == "2":
            nombre = pedir_texto("Nuevo nombre de usuario: ", min_largo=3)
            contrasena = pedir_texto("Nueva contraseña (mín. 4 caracteres): ", min_largo=4)
            id_nuevo = registrar_usuario(nombre, contrasena)
            if id_nuevo:
                print("\nUsuario registrado con éxito. Ya puede iniciar sesión.")
            else:
                print("\nNo se pudo registrar (el usuario ya existe o hubo un error).")

        elif opcion == "0":
            print("\nCerrando Predictive BI...")
            break


def menu_empresas(usuario):
    while True:
        empresas = listar_empresas(usuario["id_usuario"])
        print("\n" + "-" * 45)
        print(f"EMPRESAS DE {usuario['nombre'].upper()} ({len(empresas)}/2)")
        print("-" * 45)

        if empresas:
            for idx, emp in enumerate(empresas, start=1):
                print(
                    f"{idx}. {emp['nombre_empresa']} | "
                    f"Presupuesto mensual: ${emp['presupuesto_mensual']:,}"
                )
        else:
            print("Aún no tiene empresas registradas.")

        print("\nA. Seleccionar empresa")
        print("B. Crear nueva empresa")
        print("0. Cerrar sesión")

        opcion = pedir_opcion("Seleccione una opción: ", ["A", "B", "0"])

        if opcion == "A":
            if not empresas:
                print("Primero debe crear una empresa.")
                continue
            num = pedir_entero(
                f"Ingrese el número de empresa (1-{len(empresas)}): ",
                minimo=1,
                maximo=len(empresas),
            )
            menu_principal_empresa(empresas[num - 1])

        elif opcion == "B":
            if len(empresas) >= 2:
                print("Límite alcanzado: solo puede registrar hasta 2 empresas.")
                continue
            nombre_emp = pedir_texto("Nombre de la empresa: ", min_largo=2)
            presupuesto = pedir_entero("Presupuesto mensual inicial ($): ", minimo=0)
            id_emp = crear_empresa(usuario["id_usuario"], nombre_emp, presupuesto)
            if id_emp:
                print("Empresa creada correctamente.")
            else:
                print("No se pudo crear la empresa.")

        elif opcion == "0":
            break


def menu_principal_empresa(empresa):
    id_empresa = empresa["id_empresa"]
    while True:
        # Refresca los datos de la empresa por si cambió el presupuesto
        actuales = [
            e for e in listar_empresas(empresa["id_usuario"])
            if e["id_empresa"] == id_empresa
        ]
        if actuales:
            empresa = actuales[0]

        print("\n" + "=" * 50)
        print(f"PANEL EMPRESA: {empresa['nombre_empresa'].upper()}")
        print(f"Presupuesto mensual: ${empresa['presupuesto_mensual']:,}")
        print("=" * 50)
        print("1. Registrar ingreso o gasto")
        print("2. Ver o eliminar movimientos")
        print("3. Crear categoría (Fija / Variable)")
        print("4. Actualizar presupuesto mensual")
        print("5. Calcular proyección matemática y ver gráficos")
        print("0. Volver a mis empresas")

        opcion = pedir_opcion("Seleccione una opción: ", ["1", "2", "3", "4", "5", "0"])

        if opcion == "1":
            _flujo_registrar_movimiento(id_empresa)
        elif opcion == "2":
            _flujo_ver_movimientos(id_empresa)
        elif opcion == "3":
            _flujo_crear_categoria()
        elif opcion == "4":
            nuevo_pres = pedir_entero("Nuevo presupuesto mensual ($): ", minimo=0)
            if actualizar_presupuesto(id_empresa, nuevo_pres):
                print("Presupuesto actualizado.")
        elif opcion == "5":
            _flujo_analisis_y_graficos(empresa)
        elif opcion == "0":
            break


def _flujo_crear_categoria():
    print("\n--- Nueva Categoría ---")
    nombre = pedir_texto("Nombre de categoría (ej. Arriendo, Insumos, Ventas): ")
    tipo_costo = pedir_opcion("Tipo de costo (FIJO / VARIABLE): ", ["FIJO", "VARIABLE"])
    desc = input("Descripción opcional (Enter para omitir): ").strip() or None
    if crear_categoria(nombre, tipo_costo, desc):
        print("Categoría guardada correctamente.")


def _flujo_registrar_movimiento(id_empresa):
    categorias = obtener_categorias()
    if not categorias:
        print("\nNo hay categorías creadas. Cree una primero:")
        _flujo_crear_categoria()
        categorias = obtener_categorias()
        if not categorias:
            return

    print("\n--- Registrar Movimiento Financiero ---")
    tipo = pedir_opcion("Tipo (INGRESO / EGRESO): ", ["INGRESO", "EGRESO"])

    print("\nCategorías disponibles:")
    for idx, cat in enumerate(categorias, start=1):
        print(f"{idx}. {cat['nombre']} ({cat['tipo_costo']})")

    sel = pedir_entero(
        f"Seleccione categoría (1-{len(categorias)}): ",
        minimo=1,
        maximo=len(categorias),
    )
    id_categoria = categorias[sel - 1]["id_categoria"]

    monto = pedir_decimal("Monto ($): ", minimo=0.01)
    fecha = pedir_fecha("Fecha del movimiento (AAAA-MM-DD): ")
    rec = pedir_opcion("¿Es un movimiento recurrente cada mes? (S/N): ", ["S", "N"])
    es_recurrente = rec == "S"
    desc = input("Descripción breve (Enter para omitir): ").strip() or None

    id_mov = insertar_movimiento(
        id_empresa, id_categoria, tipo, monto, fecha, es_recurrente, desc
    )
    if id_mov:
        print(f"Movimiento #{id_mov} registrado correctamente.")


def _flujo_ver_movimientos(id_empresa):
    movimientos = listar_movimientos(id_empresa)
    print("\n--- Historial de Movimientos ---")
    if not movimientos:
        print("No hay movimientos registrados para esta empresa.")
        return

    for m in movimientos:
        rec_txt = "Recurrente" if m["es_recurrente"] else "Único"
        print(
            f"ID {m['id_movimiento']} | {m['fecha']} | {m['tipo']:7} | "
            f"{m['categoria']} ({m['tipo_costo']}) | ${float(m['monto']):,.0f} | {rec_txt}"
        )

    accion = pedir_opcion("\n¿Desea eliminar algún movimiento? (S/N): ", ["S", "N"])
    if accion == "S":
        id_borrar = pedir_entero("Ingrese el ID del movimiento a eliminar: ", minimo=1)
        if eliminar_movimiento(id_borrar):
            print("Movimiento eliminado.")
        else:
            print("No se encontró ese ID.")


def _flujo_analisis_y_graficos(empresa):
    id_empresa = empresa["id_empresa"]
    meses, categorias, matriz, vector_totales_mes = construir_matriz_gastos(id_empresa)

    print("\n" + "=" * 55)
    print("   ANÁLISIS MATRICIAL Y PROYECCIÓN (UNIDADES 1 Y 4)")
    print("=" * 55)

    if not meses:
        print("No hay egresos registrados para construir la matriz.")
        return

    # 1. Mostrar Matriz de Gastos (Unidad 4)
    print("\n[1] Matriz de Gastos (Meses x Categorías):")
    encabezado = f"{'Mes':<10} | " + " | ".join(f"{c[:12]:>12}" for c in categorias) + f" | {'Total Mes':>12}"
    print(encabezado)
    print("-" * len(encabezado))
    for i, mes in enumerate(meses):
        fila_str = " | ".join(f"${val:>11,.0f}" for val in matriz[i])
        print(f"{mes:<10} | {fila_str} | ${vector_totales_mes[i]:>11,.0f}")

    if len(vector_totales_mes) < 2:
        print("\nAviso: registre gastos en al menos 2 meses distintos para calcular la proyección lineal.")
        return

    # 2. Proyección Lineal y Punto de Equilibrio (Unidad 1)
    horizonte = pedir_entero(
        "\n¿Cuántos meses hacia el futuro desea predecir? (1-12): ",
        minimo=1,
        maximo=12,
    )

    m, b = calcular_recta(vector_totales_mes)
    proyectados = proyectar(m, b, len(vector_totales_mes), n_meses=horizonte)

    movimientos = listar_movimientos(id_empresa)
    n_meses_hist = len(meses)

    total_ingresos = sum(float(x["monto"]) for x in movimientos if x["tipo"] == "INGRESO")
    total_fijos = sum(
        float(x["monto"]) for x in movimientos
        if x["tipo"] == "EGRESO" and x["tipo_costo"] == "FIJO"
    )
    total_variables = sum(
        float(x["monto"]) for x in movimientos
        if x["tipo"] == "EGRESO" and x["tipo_costo"] == "VARIABLE"
    )

    ingreso_prom = (total_ingresos / n_meses_hist) if total_ingresos > 0 else float(empresa["presupuesto_mensual"])
    fijos_prom = total_fijos / n_meses_hist
    variables_prom = total_variables / n_meses_hist

    punto_eq = calcular_punto_equilibrio(fijos_prom, variables_prom, ingreso_prom)
    alerta = evaluar_riesgo(ingreso_prom, proyectados)

    guardar_proyeccion(id_empresa, m, b, punto_eq, horizonte, alerta)

    print("\n[2] Modelo Lineal y Resultados:")
    print(f"  • Ecuación de tendencia: f(x) = {m:,.2f}x + {b:,.0f}")
    print(f"  • Punto de equilibrio mensual: ${punto_eq:,.0f}")
    print(f"  • Ingreso/Presupuesto mensual de referencia: ${ingreso_prom:,.0f}")
    print(f"  • Gasto proyectado próximos {horizonte} meses:")
    for idx, monto_p in enumerate(proyectados, start=1):
        print(f"      Mes +{idx}: ${monto_p:,.0f}")
    print(f"  • Sumatoria total proyectada: ${sum(proyectados):,.0f}")

    if alerta:
        nivel, mensaje = alerta
        print(f"\n[!] ALERTA DE RIESGO ({nivel.upper()}): {mensaje}")
    else:
        print("\n[OK] Sin riesgo de sobreendeudamiento en el horizonte proyectado.")

    ver_graf = pedir_opcion("\n¿Desea abrir los gráficos en pantalla? (S/N): ", ["S", "N"])
    if ver_graf == "S":
        totales_cat = total_gastos_por_categoria(id_empresa)
        mostrar_dashboard_financiero(
            empresa["nombre_empresa"],
            meses,
            vector_totales_mes,
            proyectados,
            punto_eq,
            totales_cat,
        )