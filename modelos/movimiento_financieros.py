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