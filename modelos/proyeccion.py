from basededatos.conn import Conex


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
    return round(m, 2), round(b)


def calcular_punto_equilibrio(gastos_fijos, gastos_variables, ingresos):
    if ingresos <= 0:
        return round(gastos_fijos + gastos_variables)
    margen_contribucion = 1 - (gastos_variables / ingresos)
    if margen_contribucion <= 0:
        return round(gastos_fijos + gastos_variables)
    return round(gastos_fijos / margen_contribucion)


def proyectar(m, b, ultimo_mes, n_meses=3):
    return [round(m * x + b) for x in range(ultimo_mes + 1, ultimo_mes + n_meses + 1)]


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


def guardar_proyeccion(id_empresa, m, b, punto_equilibrio, horizonte_meses, alerta=None):
    db = Conex()
    try:
        conexion = db.getConex()
        with conexion.cursor() as cursor:
            cursor.execute(
                "INSERT INTO proyeccion_financiera "
                "(id_empresa, pendiente, intercepto, punto_equilibrio, horizonte_meses) "
                "VALUES (%s, %s, %s, %s, %s)",
                (id_empresa, m, b, punto_equilibrio, horizonte_meses),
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
            return id_proyeccion
    finally:
        db.closeConex()