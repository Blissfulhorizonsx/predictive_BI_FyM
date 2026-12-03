import matplotlib.pyplot as plt


def mostrar_dashboard_financiero(
    nombre_empresa,
    meses_historicos,
    gastos_historicos,
    gastos_proyectados,
    punto_equilibrio,
    totales_categoria,
):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    fig.suptitle(f"Predictive BI — Panel Financiero: {nombre_empresa}", fontsize=13, fontweight="bold")

    # Gráfico 1: Historial + Proyección Lineal + Punto de Equilibrio (Unidad 1)
    n_hist = len(gastos_historicos)
    n_proy = len(gastos_proyectados)

    x_hist = list(range(1, n_hist + 1))
    x_proy = list(range(n_hist, n_hist + n_proy + 1))
    y_proy = [gastos_historicos[-1]] + gastos_proyectados

    etiquetas_x = meses_historicos + [f"Proy +{i}" for i in range(1, n_proy + 1)]

    ax1.plot(x_hist, gastos_historicos, marker="o", color="#1f77b4", linewidth=2, label="Gasto real")
    ax1.plot(x_proy, y_proy, marker="s", linestyle="--", color="#ff7f0e", linewidth=2, label="Tendencia lineal f(x)=mx+b")
    ax1.axhline(punto_equilibrio, color="#d62728", linestyle=":", linewidth=1.8, label=f"Punto equilibrio (${punto_equilibrio:,.0f})")

    ax1.set_title("Tendencia de Gastos y Punto de Equilibrio")
    ax1.set_xticks(range(1, n_hist + n_proy + 1))
    ax1.set_xticklabels(etiquetas_x, rotation=30, ha="right")
    ax1.set_ylabel("Monto ($)")
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend()

    # Gráfico 2: Gastos Totales por Categoría (Unidad 4)
    if totales_categoria:
        categorias = [fila["categoria"] for fila in totales_categoria]
        montos = [float(fila["total"]) for fila in totales_categoria]

        barras = ax2.bar(categorias, montos, color="#2ca02c", alpha=0.85)
        ax2.set_title("Gasto Acumulado por Categoría")
        ax2.set_ylabel("Total ($)")
        ax2.tick_params(axis="x", rotation=25)
        ax2.grid(axis="y", linestyle="--", alpha=0.4)

        for barra in barras:
            altura = barra.get_height()
            ax2.annotate(
                f"${altura:,.0f}",
                xy=(barra.get_x() + barra.get_width() / 2, altura),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                fontsize=8,
            )
    else:
        ax2.text(0.5, 0.5, "Sin egresos registrados", ha="center", va="center")

    plt.tight_layout()
    plt.show()