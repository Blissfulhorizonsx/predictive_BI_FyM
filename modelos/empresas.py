from basededatos.conn import Conex



MAX_EMPRESAS = 2


def listar_empresas(id_usuario):
    db = Conex()
    try:
        with db.getConex().cursor() as cursor:
            cursor.execute(
                "SELECT id_empresa, id_usuario, nombre_empresa, fecha_registro, presupuesto_mensual "
                "FROM empresa WHERE id_usuario = %s",
                (id_usuario,),
            )
            return cursor.fetchall()
    finally:
        db.closeConex()


def crear_empresa(id_usuario, nombre, presupuesto=0):
    if len(listar_empresas(id_usuario)) >= MAX_EMPRESAS:
        return None
    db = Conex()
    try:
        conexion = db.getConex()
        with conexion.cursor() as cursor:
            cursor.execute(
                "INSERT INTO empresa (id_usuario, nombre_empresa, fecha_registro, presupuesto_mensual) "
                "VALUES (%s, %s, CURDATE(), %s)",
                (id_usuario, nombre, presupuesto),
            )
            conexion.commit()
            return cursor.lastrowid
    finally:
        db.closeConex()


def actualizar_presupuesto(id_empresa, valor):
    if not isinstance(valor, int) or valor < 0:
        return False
    db = Conex()
    try:
        conexion = db.getConex()
        with conexion.cursor() as cursor:
            cursor.execute(
                "UPDATE empresa SET presupuesto_mensual = %s WHERE id_empresa = %s",
                (valor, id_empresa),
            )
            conexion.commit()
            return cursor.rowcount > 0
    finally:
        db.closeConex()