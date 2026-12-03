from basededatos.conn import obtener_conexion

def calcular_recta(gastos):
    n = len(gastos)
    if n < 2:
        raise ValueError("Se necesitan al menos 2 meses de datos")
    xs = range(1, n + 1)
    sx = sum(xs)
    sy = sum(gastos)
    sxy = sum(x * y for x, y in zip(xs, gastos))
    sxx = sum(x * x for x in xs)
    m = (n * sxy - sx * sy) / (n * sxx - sx ** 2)
    b = (sy - m * sx) / n
    return m, b

def proyectar(m, b, ultimo_mes, n_meses=3):
    return [m * x + b for x in range(ultimo_mes + 1, ultimo_mes + n_meses + 1)]

def evaluar_riesgo(ingreso_promedio, proyectados):
    meses_deficit = [g for g in proyectados if g > ingreso_promedio]
    if not meses_deficit:
        return None
    nivel = "alto" if len(meses_deficit) == len(proyectados) else "medio"
    mensaje = (
        f"Gasto proyectado supera el ingreso promedio ({ingreso_promedio:,.0f}) "
        f"en {len(meses_deficit)} de {len(proyectados)} meses"
    )
    return nivel, mensaje


def guardar_proyeccion(id_empresa, m, b, alerta=None):
    conexion = obtener_conexion()
    if conexion is None:
        return
    cursor = conexion.cursor()
    try:
        cursor.execute(
            "INSERT INTO proyeccion_financiera (id_empresa, pendiente, intercepto) "
            "VALUES (%s, %s, %s)",
            (id_empresa, m, b),
        )
        id_proyeccion = cursor.lastrowid
        if alerta:
            nivel, mensaje = alerta
            cursor.execute(
                "INSERT INTO alerta_riesgo (id_proyeccion, nivel, mensaje) "
                "VALUES (%s, %s, %s)",
                (id_proyeccion, nivel, mensaje),
            )
        conexion.commit()
    finally:
        cursor.close()
        conexion.close()




