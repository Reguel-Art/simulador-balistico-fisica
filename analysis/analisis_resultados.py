# -*- coding: utf-8 -*-
"""
Análisis de resultados para el informe de investigación.

Genera dos estudios cuantitativos que NO requieren la interfaz gráfica y
guarda las figuras en PNG (alta resolución) listas para insertar en el documento:

    1. ESTUDIO DE CONVERGENCIA del Método de Euler
       Demuestra que el error del método es de PRIMER ORDEN: al reducir el
       paso de tiempo dt, el error del alcance disminuye de forma proporcional
       a dt. Se compara el alcance numérico (modelo ideal) contra la solución
       analítica exacta.

    2. ÁNGULO ÓPTIMO DE ALCANCE
       Barre el ángulo de lanzamiento de 10° a 89° y grafica el alcance para el
       modelo ideal (vacío) y el real (con aire). En el vacío el óptimo es 45°,
       pero con resistencia del aire el ángulo óptimo DISMINUYE: un resultado
       físico relevante que el simulador permite demostrar.

Uso:
    python analisis_resultados.py
"""

import math
import os
import sys

import matplotlib
matplotlib.use("Agg")  # sin ventana: solo guardamos imágenes
import matplotlib.pyplot as plt

# El núcleo físico vive en la carpeta hermana 'desktop'. Añadimos su ruta al
# path para poder reutilizar la función simular_trayectoria sin duplicar código.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "desktop"))
from simulador_trayectorias import simular_trayectoria, G  # noqa: E402

# Carpeta donde se guardan las figuras generadas (analysis/figures/)
FIGURES_DIR = os.path.join(os.path.dirname(__file__), "figures")
os.makedirs(FIGURES_DIR, exist_ok=True)


# --------------------------------------------------------------------------- #
#  1. Estudio de convergencia del método de Euler
# --------------------------------------------------------------------------- #
def estudio_convergencia(v0=30.0, angulo=45.0, masa=1.0):
    """Compara el alcance numérico (ideal) vs. analítico para varios dt."""
    ang = math.radians(angulo)
    alcance_exacto = v0 ** 2 * math.sin(2 * ang) / G  # solución analítica

    pasos_dt = [0.1, 0.05, 0.02, 0.01, 0.005, 0.002, 0.001, 0.0005]
    errores = []

    print("=" * 60)
    print(" ESTUDIO DE CONVERGENCIA  (modelo ideal, sin aire)")
    print(f" v0 = {v0} m/s, ángulo = {angulo}°")
    print(f" Alcance analítico exacto = {alcance_exacto:.5f} m")
    print("=" * 60)
    print(f"{'dt (s)':>10} | {'Alcance Euler (m)':>18} | {'Error abs. (m)':>15}")
    print("-" * 60)

    for dt in pasos_dt:
        res = simular_trayectoria(v0, angulo, masa, k=0.0, dt=dt)
        error = abs(res["alcance"] - alcance_exacto)
        errores.append(error)
        print(f"{dt:>10.4f} | {res['alcance']:>18.5f} | {error:>15.6f}")

    # Gráfica log-log: si el error ~ dt^1, los puntos forman una recta de pendiente 1
    fig, ax = plt.subplots(figsize=(7, 5), dpi=100)
    ax.loglog(pasos_dt, errores, "o-", color="#1f77b4", label="Error del método de Euler")

    # Recta de referencia de pendiente 1 (primer orden)
    ref = [errores[0] * (dt / pasos_dt[0]) for dt in pasos_dt]
    ax.loglog(pasos_dt, ref, "k--", alpha=0.6, label="Referencia  O(dt)  (pendiente 1)")

    ax.set_xlabel("Paso de tiempo  dt  (s)")
    ax.set_ylabel("Error absoluto del alcance  (m)")
    ax.set_title("Convergencia del Método de Euler (error de primer orden)")
    ax.grid(True, which="both", ls="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "fig_convergencia.png"),
                dpi=200, bbox_inches="tight")
    print("\n[OK] Figura guardada: figures/fig_convergencia.png")
    plt.close(fig)


# --------------------------------------------------------------------------- #
#  2. Ángulo óptimo de alcance: ideal vs. real
# --------------------------------------------------------------------------- #
def estudio_angulo_optimo(v0=30.0, masa=1.0, k=0.04):
    """Barre el ángulo de lanzamiento y grafica el alcance ideal vs. real."""
    angulos = list(range(10, 90))  # 10° .. 89°
    alcance_ideal = []
    alcance_real = []

    for a in angulos:
        alcance_ideal.append(simular_trayectoria(v0, a, masa, k=0.0)["alcance"])
        alcance_real.append(simular_trayectoria(v0, a, masa, k=k)["alcance"])

    # Ángulo que maximiza el alcance en cada modelo
    opt_ideal = angulos[max(range(len(angulos)), key=lambda i: alcance_ideal[i])]
    i_real = max(range(len(angulos)), key=lambda i: alcance_real[i])
    opt_real = angulos[i_real]

    print("\n" + "=" * 60)
    print(" ÁNGULO ÓPTIMO DE ALCANCE")
    print(f" v0 = {v0} m/s, masa = {masa} kg, k = {k}")
    print("=" * 60)
    print(f" Ángulo óptimo IDEAL (vacío) : {opt_ideal}°  (teórico: 45°)")
    print(f" Ángulo óptimo REAL  (aire)  : {opt_real}°  "
          f"(alcance máx. = {alcance_real[i_real]:.2f} m)")
    print(" -> La resistencia del aire reduce el ángulo óptimo respecto a 45°.")

    fig, ax = plt.subplots(figsize=(7, 5), dpi=100)
    ax.plot(angulos, alcance_ideal, color="#1f77b4", lw=2, label="Ideal (vacío)")
    ax.plot(angulos, alcance_real, color="#d62728", lw=2, label=f"Real (aire, k={k})")
    ax.axvline(opt_ideal, color="#1f77b4", ls=":", alpha=0.7)
    ax.axvline(opt_real, color="#d62728", ls=":", alpha=0.7)
    ax.annotate(f"óptimo ideal ≈ {opt_ideal}°", xy=(opt_ideal, max(alcance_ideal)),
                xytext=(opt_ideal + 2, max(alcance_ideal) * 0.9),
                color="#1f77b4", fontsize=9)
    ax.annotate(f"óptimo real ≈ {opt_real}°", xy=(opt_real, alcance_real[i_real]),
                xytext=(opt_real - 28, alcance_real[i_real] * 1.02),
                color="#d62728", fontsize=9)

    ax.set_xlabel("Ángulo de lanzamiento  (°)")
    ax.set_ylabel("Alcance horizontal  (m)")
    ax.set_title("Alcance vs. ángulo de lanzamiento: ideal vs. real")
    ax.grid(True, ls="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "fig_angulo_optimo.png"),
                dpi=200, bbox_inches="tight")
    print("[OK] Figura guardada: figures/fig_angulo_optimo.png")
    plt.close(fig)


if __name__ == "__main__":
    estudio_convergencia()
    estudio_angulo_optimo()
    print("\nListo. Inserta fig_convergencia.png y fig_angulo_optimo.png en tu informe.")
