from basededatos.conn import Conex


def obtener_categorias():
    conexion = Conex()
    try:
        cursor = conexion.getConex().cursor()
        cursor.execute(
            "SELECT id_categoria, nombre, tipo_costo, descripcion "
            "FROM categoria ORDER BY nombre"
        )
        return list(cursor.fetchall())
    except Exception as error:
        print(f"Error al obtener categorias: {error}")
        return []
    finally:
        conexion.closeConex()


def obtener_categoria(id_categoria):
    conexion = Conex()
    try:
        cursor = conexion.getConex().cursor()
        cursor.execute(
            "SELECT id_categoria, nombre, tipo_costo, descripcion "
            "FROM categoria WHERE id_categoria = %s",
            (id_categoria,),
        )
        return cursor.fetchone()
    except Exception as error:
        print(f"Error al obtener categoria: {error}")
        return None
    finally:
        conexion.closeConex()


def crear_categoria(nombre, tipo_costo, descripcion=None):
    if tipo_costo not in ("FIJO", "VARIABLE"):
        print("El tipo de costo debe ser FIJO o VARIABLE.")
        return None

    conexion = Conex()
    try:
        cursor = conexion.getConex().cursor()
        cursor.execute(
            "INSERT INTO categoria (nombre, tipo_costo, descripcion) "
            "VALUES (%s, %s, %s)",
            (nombre, tipo_costo, descripcion),
        )
        conexion.getConex().commit()
        return cursor.lastrowid
    except Exception as error:
        print(f"Error al crear categoria: {error}")
        return None
    finally:
        conexion.closeConex()


def actualizar_categoria(id_categoria, nombre, tipo_costo, descripcion=None):
    if tipo_costo not in ("FIJO", "VARIABLE"):
        print("El tipo de costo debe ser FIJO o VARIABLE.")
        return False

    conexion = Conex()
    try:
        cursor = conexion.getConex().cursor()
        cursor.execute(
            "UPDATE categoria SET nombre = %s, tipo_costo = %s, "
            "descripcion = %s WHERE id_categoria = %s",
            (nombre, tipo_costo, descripcion, id_categoria),
        )
        conexion.getConex().commit()
        return cursor.rowcount > 0
    except Exception as error:
        print(f"Error al actualizar categoria: {error}")
        return False
    finally:
        conexion.closeConex()


def eliminar_categoria(id_categoria):
    conexion = Conex()
    try:
        cursor = conexion.getConex().cursor()
        cursor.execute(
            "DELETE FROM categoria WHERE id_categoria = %s",
            (id_categoria,),
        )
        conexion.getConex().commit()
        return cursor.rowcount > 0
    except Exception as error:
        print(f"Error al eliminar categoria: {error}")
        return False
    finally:
        conexion.closeConex()


def validar_monto_positivo(monto):
    return monto > 0


def insertar_movimiento(id_empresa, id_categoria, tipo, monto, fecha,
                        es_recurrente=False, descripcion=None):
    if not validar_monto_positivo(monto):
        print("El monto debe ser mayor que 0.")
        return None

    if tipo not in ("INGRESO", "EGRESO"):
        print("El tipo debe ser INGRESO o EGRESO.")
        return None

    conexion = Conex()
    try:
        cursor = conexion.getConex().cursor()
        cursor.execute(
            "INSERT INTO movimiento_financiero "
            "(id_empresa, id_categoria, tipo, monto, fecha, es_recurrente, descripcion) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (id_empresa, id_categoria, tipo, monto, fecha, es_recurrente, descripcion),
        )
        conexion.getConex().commit()
        return cursor.lastrowid
    except Exception as error:
        print(f"Error al insertar el movimiento: {error}")
        return None
    finally:
        conexion.closeConex()


def listar_movimientos(id_empresa):
    conexion = Conex()
    try:
        cursor = conexion.getConex().cursor()
        cursor.execute(
            "SELECT m.id_movimiento, m.tipo, m.monto, m.fecha, "
            "m.es_recurrente, m.descripcion, c.nombre AS categoria, "
            "c.tipo_costo "
            "FROM movimiento_financiero AS m "
            "INNER JOIN categoria AS c ON c.id_categoria = m.id_categoria "
            "WHERE m.id_empresa = %s "
            "ORDER BY m.fecha DESC, m.id_movimiento DESC",
            (id_empresa,),
        )
        return list(cursor.fetchall())
    except Exception as error:
        print(f"Error al listar movimientos: {error}")
        return []
    finally:
        conexion.closeConex()


def obtener_movimiento(id_movimiento):
    conexion = Conex()
    try:
        cursor = conexion.getConex().cursor()
        cursor.execute(
            "SELECT m.id_movimiento, m.id_empresa, m.id_categoria, "
            "m.tipo, m.monto, m.fecha, m.es_recurrente, "
            "m.descripcion, c.nombre AS categoria "
            "FROM movimiento_financiero AS m "
            "INNER JOIN categoria AS c ON c.id_categoria = m.id_categoria "
            "WHERE m.id_movimiento = %s",
            (id_movimiento,),
        )
        return cursor.fetchone()
    except Exception as error:
        print(f"Error al obtener movimiento: {error}")
        return None
    finally:
        conexion.closeConex()


def actualizar_movimiento(id_movimiento, id_categoria, tipo, monto, fecha,
                          es_recurrente=False, descripcion=None):
    if not validar_monto_positivo(monto):
        return False
    if tipo not in ("INGRESO", "EGRESO"):
        return False

    conexion = Conex()
    try:
        cursor = conexion.getConex().cursor()
        cursor.execute(
            "UPDATE movimiento_financiero "
            "SET id_categoria = %s, tipo = %s, monto = %s, "
            "fecha = %s, es_recurrente = %s, descripcion = %s "
            "WHERE id_movimiento = %s",
            (id_categoria, tipo, monto, fecha, es_recurrente, descripcion,
             id_movimiento),
        )
        conexion.getConex().commit()
        return cursor.rowcount > 0
    except Exception as error:
        print(f"Error al actualizar movimiento: {error}")
        return False
    finally:
        conexion.closeConex()


def eliminar_movimiento(id_movimiento):
    conexion = Conex()
    try:
        cursor = conexion.getConex().cursor()
        cursor.execute(
            "DELETE FROM movimiento_financiero WHERE id_movimiento = %s",
            (id_movimiento,),
        )
        conexion.getConex().commit()
        return cursor.rowcount > 0
    except Exception as error:
        print(f"Error al eliminar movimiento: {error}")
        return False
    finally:
        conexion.closeConex()


def total_gastos_por_categoria(id_empresa):
    conexion = Conex()
    try:
        cursor = conexion.getConex().cursor()
        cursor.execute(
            "SELECT c.nombre AS categoria, SUM(m.monto) AS total "
            "FROM movimiento_financiero AS m "
            "INNER JOIN categoria AS c ON c.id_categoria = m.id_categoria "
            "WHERE m.id_empresa = %s AND m.tipo = 'EGRESO' "
            "GROUP BY c.id_categoria, c.nombre "
            "ORDER BY total DESC",
            (id_empresa,),
        )
        return list(cursor.fetchall())
    except Exception as error:
        print(f"Error al calcular totales por categoria: {error}")
        return []
    finally:
        conexion.closeConex()


def total_gastos_por_tipo_costo(id_empresa):
    conexion = Conex()
    try:
        cursor = conexion.getConex().cursor()
        cursor.execute(
            "SELECT c.tipo_costo, SUM(m.monto) AS total "
            "FROM movimiento_financiero AS m "
            "INNER JOIN categoria AS c ON c.id_categoria = m.id_categoria "
            "WHERE m.id_empresa = %s AND m.tipo = 'EGRESO' "
            "GROUP BY c.tipo_costo",
            (id_empresa,),
        )
        return list(cursor.fetchall())
    except Exception as error:
        print(f"Error al calcular totales por tipo de costo: {error}")
        return []
    finally:
        conexion.closeConex()


def total_gastos_por_mes(id_empresa):
    conexion = Conex()
    try:
        cursor = conexion.getConex().cursor()
        cursor.execute(
            "SELECT DATE_FORMAT(m.fecha, '%%Y-%%m') AS mes, "
            "SUM(m.monto) AS total "
            "FROM movimiento_financiero AS m "
            "WHERE m.id_empresa = %s AND m.tipo = 'EGRESO' "
            "GROUP BY mes "
            "ORDER BY mes",
            (id_empresa,),
        )
        return list(cursor.fetchall())
    except Exception as error:
        print(f"Error al calcular totales por mes: {error}")
        return []
    finally:
        conexion.closeConex()

def construir_matriz_gastos(id_empresa):  # Define la función recibiendo el ID de la empresa a analizar
    movimientos = listar_movimientos(id_empresa)  # Trae todos los movimientos (ingresos y egresos) de esa empresa desde MySQL
    egresos = [m for m in movimientos if m["tipo"] == "EGRESO"]  # Filtra la lista y deja solo los gastos ("EGRESO"), ignorando los ingresos

    meses = sorted({m["fecha"].strftime("%Y-%m") for m in egresos})  # Extrae los meses únicos (ej. "2026-10") usando llaves {} para eliminar repetidos y los ordena cronológicamente
    categorias = sorted({m["categoria"] for m in egresos})  # Extrae los nombres únicos de categorías (ej. "Arriendo", "Luz") y los ordena alfabéticamente

    matriz = []  # Crea la lista principal vacía que funcionará como la matriz (lista de listas)
    for mes in meses:  # Recorre cada mes único: cada vuelta de este ciclo construye una FILA de la matriz
        fila = []  # Crea una fila vacía para ir guardando el gasto de cada categoría en ese mes
        for cat in categorias:  # Recorre cada categoría única: cada vuelta construye una COLUMNA dentro de la fila
            suma_celda = sum(  # Suma todos los montos que pertenezcan a ese cruce exacto de mes y categoría
                float(m["monto"])  # Convierte el monto desde Decimal (tipo de MySQL) a float para poder operarlo en Python
                for m in egresos  # Recorre todos los gastos filtrados
                if m["fecha"].strftime("%Y-%m") == mes and m["categoria"] == cat  # Condición: solo incluye el gasto si coincide en mes Y en categoría
            )  # Cierra la suma de la celda (si no hubo gastos en ese mes y categoría, el resultado es 0.0)
            fila.append(suma_celda)  # Agrega el total de esa categoría al final de la fila del mes actual
        matriz.append(fila)  # Guarda la fila completa dentro de la matriz principal

    vector_totales_mes = [sum(fila) for fila in matriz]  # Crea un vector (lista 1D) sumando los valores de cada fila para obtener el gasto total de cada mes
    return meses, categorias, matriz, vector_totales_mes  # Devuelve los encabezados de filas, encabezados de columnas, la matriz 2D y el vector de totales