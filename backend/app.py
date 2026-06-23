# -*- coding: utf-8 -*-
"""
BACKEND — API REST del Simulador Balístico (Cliente-Servidor)
==============================================================

Servidor Flask que expone un único endpoint POST /simular. Recibe los
parámetros físicos en JSON, integra el movimiento del proyectil con el
Método de Euler (dt = 0.01 s) para dos escenarios (Ideal y Real) y devuelve
las coordenadas de ambas trayectorias junto con sus métricas.

Modelo físico (escenario Real, con viento horizontal v_w):
    v_rel_x = v_x - v_w        v_rel_y = v_y
    v_inst  = sqrt(v_rel_x^2 + v_rel_y^2)
    a_x = -(k/m) * v_inst * v_rel_x
    a_y = -9.81 - (k/m) * v_inst * v_rel_y

Ejecución (desde la raíz del proyecto):
    pip install -r requirements.txt
    python backend/app.py
El servidor queda escuchando en http://127.0.0.1:5000
"""

import math

from flask import Flask, request, jsonify
from flask_cors import CORS

# --------------------------------------------------------------------------- #
#  Configuración
# --------------------------------------------------------------------------- #
app = Flask(__name__)
CORS(app)  # habilita peticiones desde el frontend (otro origen/puerto)

G = 9.81           # gravedad [m/s^2]
DT = 0.01          # paso de tiempo del Método de Euler [s]
MAX_STEPS = 200_000  # tope de seguridad
MAX_PUNTOS = 400   # nº máx. de puntos enviados por curva (aligera el JSON)


# --------------------------------------------------------------------------- #
#  Núcleo físico: integrador de Euler
# --------------------------------------------------------------------------- #
def simular(v0, angulo_grados, masa, k, viento, g=G, dt=DT):
    """
    Integra una trayectoria con el Método de Euler explícito.

    Si k == 0 el arrastre es nulo (escenario ideal) y el viento no influye.
    Devuelve (xs, ys, alcance, altura_max, tiempo_vuelo).
    """
    ang = math.radians(angulo_grados)

    x, y = 0.0, 0.0
    vx = v0 * math.cos(ang)
    vy = v0 * math.sin(ang)

    xs = [0.0]
    ys = [0.0]

    altura_max = 0.0
    t = 0.0
    k_sobre_m = (k / masa) if masa > 0 else 0.0

    for _ in range(MAX_STEPS):
        # Velocidad relativa al aire (viento horizontal)
        v_rel_x = vx - viento
        v_rel_y = vy
        v_inst = math.hypot(v_rel_x, v_rel_y)

        # Aceleraciones
        ax = -k_sobre_m * v_inst * v_rel_x
        ay = -g - k_sobre_m * v_inst * v_rel_y

        # --- Paso de Euler ---
        x_nuevo = x + vx * dt
        y_nuevo = y + vy * dt
        vx += ax * dt
        vy += ay * dt
        t += dt

        if y_nuevo <= 0.0:
            # Interpolación lineal del punto exacto de impacto (y = 0)
            frac = y / (y - y_nuevo) if (y - y_nuevo) != 0 else 0.0
            x_impacto = x + (x_nuevo - x) * frac
            t_impacto = (t - dt) + dt * frac
            xs.append(x_impacto)
            ys.append(0.0)
            return xs, ys, x_impacto, altura_max, t_impacto

        x, y = x_nuevo, y_nuevo
        xs.append(x)
        ys.append(y)
        if y > altura_max:
            altura_max = y

    return xs, ys, x, altura_max, t


def _a_puntos(xs, ys, maximo=MAX_PUNTOS):
    """Convierte (xs, ys) en lista [{x, y}] para Chart.js, con submuestreo."""
    n = len(xs)
    paso = max(1, n // maximo)
    puntos = [{"x": round(xs[i], 3), "y": round(ys[i], 3)}
              for i in range(0, n, paso)]
    # Garantiza que el último punto (impacto) siempre se incluya
    if puntos and (puntos[-1]["x"] != round(xs[-1], 3)):
        puntos.append({"x": round(xs[-1], 3), "y": round(ys[-1], 3)})
    return puntos


def _empaquetar(xs, ys, alcance, altura_max, tiempo):
    """Arma el sub-diccionario de respuesta para una curva."""
    return {
        "puntos": _a_puntos(xs, ys),
        "alcance": round(alcance, 2),
        "altura_max": round(altura_max, 2),
        "tiempo": round(tiempo, 2),
    }


# --------------------------------------------------------------------------- #
#  Endpoints
# --------------------------------------------------------------------------- #
@app.route("/simular", methods=["POST"])
def simular_endpoint():
    """Recibe los parámetros y devuelve ambas trayectorias + métricas."""
    datos = request.get_json(force=True, silent=True) or {}

    try:
        v0 = float(datos.get("v0", 30.0))
        angulo = float(datos.get("angulo", 45.0))
        masa = float(datos.get("masa", 1.0))
        k = float(datos.get("k", 0.04))
        viento = float(datos.get("viento", 0.0))
    except (TypeError, ValueError):
        return jsonify({"error": "Parámetros inválidos"}), 400

    if masa <= 0:
        return jsonify({"error": "La masa debe ser mayor que 0"}), 400

    # Escenario IDEAL: sin fricción ni viento
    ideal = simular(v0, angulo, masa, k=0.0, viento=0.0)
    # Escenario REAL: con fricción y viento
    real = simular(v0, angulo, masa, k=k, viento=viento)

    return jsonify({
        "ideal": _empaquetar(*ideal),
        "real": _empaquetar(*real),
        "parametros": {"v0": v0, "angulo": angulo, "masa": masa,
                       "k": k, "viento": viento, "dt": DT},
    })


@app.route("/", methods=["GET"])
def salud():
    """Endpoint simple de comprobación de estado."""
    return jsonify({"estado": "activo",
                    "mensaje": "API del Simulador Balístico — usa POST /simular"})


if __name__ == "__main__":
    # debug=True recarga el servidor al editar el código
    app.run(host="127.0.0.1", port=5000, debug=True)
