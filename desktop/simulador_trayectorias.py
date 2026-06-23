# -*- coding: utf-8 -*-
"""
Simulador Computacional de Trayectorias Balísticas con Resistencia Aerodinámica
mediante el Método de Euler.  ── VERSIÓN 2.0 (HUD / Radar Militar) ──

Trabajo de investigación - Física I para Ingeniería.

Compara dos modelos de un proyectil lanzado desde el origen (0, 0):
    1. Modelo Ideal (vacío): solo actúa la gravedad.
    2. Modelo Real (aire) : gravedad + arrastre cuadrático con VIENTO horizontal.

Con viento de velocidad v_w, el arrastre depende de la velocidad RELATIVA al aire:
    v_rel_x = v_x - v_w        v_rel_y = v_y
    v_inst  = sqrt(v_rel_x^2 + v_rel_y^2)
    a_x = -(k/m) * v_inst * v_rel_x
    a_y = -g - (k/m) * v_inst * v_rel_y

Integración numérica: Método de Euler explícito con dt = 0.001 s.

Autor: Reguel_Art
Ejecucion:
cd "E:\\Uni.Cientifica\\Ciclo 4\\Fisica I\\Simulador de Trayectorias\\desktop"
python "simulador_trayectorias.py"
"""

import csv
import math
import tkinter as tk
from tkinter import filedialog, messagebox

import matplotlib

matplotlib.use("TkAgg")          # backend para integración con Tkinter
import matplotlib.pyplot as plt  # noqa: E402
plt.style.use("dark_background")  # estética HUD / radar
from matplotlib.figure import Figure                       # noqa: E402
from matplotlib.backends.backend_tkagg import (            # noqa: E402
    FigureCanvasTkAgg,
)

# --------------------------------------------------------------------------- #
#  Constantes físicas y numéricas
# --------------------------------------------------------------------------- #
G = 9.81             # aceleración de la gravedad [m/s^2]
DT = 0.001           # paso de tiempo del método de Euler [s]
MAX_STEPS = 500_000  # tope de seguridad para evitar bucles infinitos

# --------------------------------------------------------------------------- #
#  Paleta de colores del tema oscuro
# --------------------------------------------------------------------------- #
COL_FONDO = "#1e1e1e"      # fondo de la ventana
COL_PANEL = "#2d2d2d"      # paneles de control
COL_TEXTO = "#e0e0e0"      # texto general claro
COL_IDEAL = "#00ffcc"      # cyan  -> modelo ideal
COL_REAL = "#ff00ff"       # magenta neón -> modelo real
COL_VIENTO = "#ffff00"     # amarillo -> info del viento
COL_IMPACTO = "#ff3333"    # rojo -> punto de impacto
COL_VERTICE = "#ffffff"    # blanco -> vértice (altura máxima)


# --------------------------------------------------------------------------- #
#  Núcleo físico: integrador de Euler (con viento)
# --------------------------------------------------------------------------- #
def simular_trayectoria(v0, angulo_grados, masa, k, viento=0.0, g=G, dt=DT):
    """
    Integra la trayectoria de un proyectil con el método de Euler.

    El arrastre se calcula con la velocidad RELATIVA al aire, de modo que un
    viento horizontal v_w (positivo = a favor, en +x) altera la fuerza de
    fricción. Si k == 0 el arrastre es nulo (modelo ideal) y el viento no influye.

    Devuelve un diccionario con:
        xs, ys        -> listas con la trayectoria (para graficar)
        alcance       -> alcance horizontal del impacto [m]
        altura_max    -> altura máxima alcanzada [m]
        x_altura_max  -> posición x del vértice [m]
        tiempo_vuelo  -> tiempo total de vuelo [s]
    """
    ang = math.radians(angulo_grados)

    # Estado inicial
    x, y = 0.0, 0.0
    vx = v0 * math.cos(ang)
    vy = v0 * math.sin(ang)

    xs = [x]
    ys = [y]

    altura_max = 0.0
    x_altura_max = 0.0
    t = 0.0
    k_sobre_m = (k / masa) if masa > 0 else 0.0     

    for _ in range(MAX_STEPS):
        # Velocidad relativa al aire (viento horizontal)
        v_rel_x = vx - viento
        v_rel_y = vy
        v_inst = math.hypot(v_rel_x, v_rel_y)

        # Aceleraciones (con k=0 se reduce al modelo ideal)
        ax = -k_sobre_m * v_inst * v_rel_x
        ay = -g - k_sobre_m * v_inst * v_rel_y

        # --- Paso de Euler explícito ---
        x_nuevo = x + vx * dt
        y_nuevo = y + vy * dt
        vx += ax * dt
        vy += ay * dt
        t += dt

        if y_nuevo <= 0.0:
            # Interpolación lineal para hallar el impacto exacto en y = 0
            frac = y / (y - y_nuevo) if (y - y_nuevo) != 0 else 0.0
            x_impacto = x + (x_nuevo - x) * frac
            t_impacto = (t - dt) + dt * frac
            xs.append(x_impacto)
            ys.append(0.0)
            return {
                "xs": xs,
                "ys": ys,
                "alcance": x_impacto,
                "altura_max": altura_max,
                "x_altura_max": x_altura_max,
                "tiempo_vuelo": t_impacto,
            }

        x, y = x_nuevo, y_nuevo
        xs.append(x)
        ys.append(y)
        if y > altura_max:
            altura_max = y
            x_altura_max = x

    # Si por algún motivo no impacta (no debería ocurrir con estos parámetros)
    return {
        "xs": xs,
        "ys": ys,
        "alcance": x,
        "altura_max": altura_max,
        "x_altura_max": x_altura_max,
        "tiempo_vuelo": t,
    }


# --------------------------------------------------------------------------- #
#  Interfaz gráfica
# --------------------------------------------------------------------------- #
class SimuladorGUI(tk.Tk):
    """Ventana principal del simulador (tema oscuro HUD)."""

    # (etiqueta, clave, min, max, default, resolución, formato)
    PARAMETROS = [
        ("Velocidad inicial  v₀ (m/s)", "v0", 10.0, 60.0, 30.0, 0.5, "{:.1f}"),
        ("Ángulo de lanzamiento (°)", "angulo", 10.0, 90.0, 45.0, 1.0, "{:.0f}"),
        ("Masa del proyectil (kg)", "masa", 0.1, 10.0, 1.0, 0.1, "{:.2f}"),
        ("Coeficiente de fricción  k", "k", 0.0, 0.1, 0.04, 0.001, "{:.3f}"),
        ("Velocidad del viento  v_w (m/s)", "viento", -20.0, 20.0, 0.0, 1.0, "{:.0f}"),
    ]

    def __init__(self):
        super().__init__()
        self.title("Simulador Balístico V2.0 — HUD Radar | Método de Euler")
        self.geometry("1240x780")
        self.minsize(1040, 660)
        self.configure(bg=COL_FONDO)

        self.vars = {}             # tk.DoubleVar por parámetro
        self.value_labels = {}     # etiquetas con el valor actual
        self._after_id = None      # debounce de actualizaciones
        self._artistas = []        # artistas dinámicos (fill, marcadores, textos)
        self._ultimo_ideal = None
        self._ultimo_real = None

        self._construir_layout()
        self._construir_grafico()
        self._construir_controles()
        self._construir_panel_resultados()

        self.actualizar()

    # ------------------------------------------------------------------ #
    #  Construcción de la interfaz
    # ------------------------------------------------------------------ #
    def _construir_layout(self):
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=0)
        self.rowconfigure(0, weight=1)

        self.frame_grafico = tk.Frame(self, bg=COL_FONDO)
        self.frame_grafico.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)

        self.panel = tk.Frame(self, bg=COL_PANEL, width=380)
        self.panel.grid(row=0, column=1, sticky="ns", padx=(0, 6), pady=6)
        self.panel.grid_propagate(False)

    def _construir_grafico(self):
        self.fig = Figure(figsize=(7, 6), dpi=100, facecolor=COL_FONDO)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor("#101010")

        # Curvas principales (se actualizan sin recrear los ejes)
        (self.linea_ideal,) = self.ax.plot(
            [], [], color=COL_IDEAL, lw=1.8, ls="--", alpha=0.7,
            label="Modelo ideal (vacío)",
        )
        (self.linea_real,) = self.ax.plot(
            [], [], color=COL_REAL, lw=3.0, alpha=0.95,
            label="Modelo real (aire + viento)",
        )

        self.ax.set_title("⊕  TRAYECTORIA BALÍSTICA — MODO RADAR", color=COL_IDEAL,
                           fontsize=12, fontweight="bold", pad=12)
        self.ax.set_xlabel("Distancia horizontal  x  (m)", color=COL_TEXTO)
        self.ax.set_ylabel("Altura  y  (m)", color=COL_TEXTO)
        self.ax.grid(True, linestyle=":", color=COL_IDEAL, alpha=0.20)
        self.ax.tick_params(colors=COL_TEXTO)
        for spine in self.ax.spines.values():
            spine.set_color("#444444")
        self.ax.legend(loc="upper right", fontsize=8, framealpha=0.3)
        self.fig.tight_layout()

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.frame_grafico)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def _construir_controles(self):
        tk.Label(self.panel, text="◢ PARÁMETROS DE LANZAMIENTO", bg=COL_PANEL,
                 fg=COL_IDEAL, font=("Consolas", 11, "bold")).pack(
            anchor="w", padx=12, pady=(12, 6))

        for etiqueta, clave, vmin, vmax, default, paso, fmt in self.PARAMETROS:
            self._crear_slider(etiqueta, clave, vmin, vmax, default, paso, fmt)

    def _crear_slider(self, etiqueta, clave, vmin, vmax, default, paso, fmt):
        cont = tk.Frame(self.panel, bg=COL_PANEL)
        cont.pack(fill="x", padx=12, pady=3)

        fila = tk.Frame(cont, bg=COL_PANEL)
        fila.pack(fill="x")
        tk.Label(fila, text=etiqueta, bg=COL_PANEL, fg=COL_TEXTO,
                 font=("Segoe UI", 9)).pack(side="left")
        valor_lbl = tk.Label(fila, text=fmt.format(default), bg=COL_PANEL,
                             fg=COL_VIENTO, font=("Consolas", 10, "bold"))
        valor_lbl.pack(side="right")
        self.value_labels[clave] = (valor_lbl, fmt)

        var = tk.DoubleVar(value=default)
        self.vars[clave] = var

        slider = tk.Scale(
            cont, from_=vmin, to=vmax, resolution=paso, orient="horizontal",
            variable=var, showvalue=False,
            command=lambda _=None, c=clave: self._on_slider(c),
            bg=COL_PANEL, fg=COL_TEXTO, troughcolor="#101010",
            highlightthickness=0, borderwidth=0, sliderrelief="flat",
            activebackground=COL_IDEAL, length=340,
        )
        slider.pack(fill="x")

    def _construir_panel_resultados(self):
        tk.Frame(self.panel, bg="#444444", height=2).pack(fill="x", padx=12, pady=10)
        tk.Label(self.panel, text="◢ RESULTADOS NUMÉRICOS", bg=COL_PANEL,
                 fg=COL_IDEAL, font=("Consolas", 11, "bold")).pack(
            anchor="w", padx=12, pady=(0, 8))

        tabla = tk.Frame(self.panel, bg=COL_PANEL)
        tabla.pack(fill="x", padx=12)

        # Encabezados con los colores de cada modelo
        tk.Label(tabla, text="Magnitud", bg=COL_PANEL, fg=COL_TEXTO, width=18,
                 anchor="w", font=("Segoe UI", 9, "bold")).grid(row=0, column=0, pady=3)
        tk.Label(tabla, text="IDEAL", bg=COL_PANEL, fg=COL_IDEAL, width=8,
                 font=("Consolas", 9, "bold")).grid(row=0, column=1, pady=3)
        tk.Label(tabla, text="REAL", bg=COL_PANEL, fg=COL_REAL, width=8,
                 font=("Consolas", 9, "bold")).grid(row=0, column=2, pady=3)

        self.celdas = {}
        metricas = [
            ("alcance", "Alcance máx. X (m)"),
            ("altura_max", "Altura máx. Y (m)"),
            ("tiempo_vuelo", "Tiempo de vuelo (s)"),
        ]
        for r, (clave, etiqueta) in enumerate(metricas, start=1):
            tk.Label(tabla, text=etiqueta, bg=COL_PANEL, fg=COL_TEXTO, width=18,
                     anchor="w", font=("Segoe UI", 9)).grid(row=r, column=0, pady=4)
            for c, (modelo, color) in enumerate(
                    (("ideal", COL_IDEAL), ("real", COL_REAL)), start=1):
                lbl = tk.Label(tabla, text="—", bg=COL_PANEL, fg=color, width=8,
                               font=("Consolas", 11, "bold"))
                lbl.grid(row=r, column=c, pady=4)
                self.celdas[(clave, modelo)] = lbl

        tk.Frame(self.panel, bg="#444444", height=2).pack(fill="x", padx=12, pady=10)
        self.lbl_dif = tk.Label(self.panel, text="", bg=COL_PANEL, fg="#aaaaaa",
                                justify="left", font=("Segoe UI", 9), wraplength=340)
        self.lbl_dif.pack(anchor="w", padx=12)

        # Exportación + reinicio
        botones = tk.Frame(self.panel, bg=COL_PANEL)
        botones.pack(fill="x", padx=12, pady=(14, 4))
        estilo_btn = dict(bg="#3a3a3a", fg=COL_TEXTO, relief="flat",
                          activebackground=COL_IDEAL, font=("Segoe UI", 9),
                          borderwidth=0)
        tk.Button(botones, text="Exportar CSV", command=self._exportar_csv,
                  **estilo_btn).pack(side="left", expand=True, fill="x", padx=(0, 3))
        tk.Button(botones, text="Guardar PNG", command=self._exportar_png,
                  **estilo_btn).pack(side="left", expand=True, fill="x", padx=3)
        tk.Button(botones, text="Reiniciar", command=self._restablecer,
                  **estilo_btn).pack(side="left", expand=True, fill="x", padx=(3, 0))

    # ------------------------------------------------------------------ #
    #  Eventos / actualización
    # ------------------------------------------------------------------ #
    def _on_slider(self, clave):
        lbl, fmt = self.value_labels[clave]
        lbl.config(text=fmt.format(self.vars[clave].get()))
        # Debounce: no recalcula decenas de veces por segundo al arrastrar
        if self._after_id is not None:
            self.after_cancel(self._after_id)
        self._after_id = self.after(20, self.actualizar)

    def _restablecer(self):
        for etiqueta, clave, vmin, vmax, default, paso, fmt in self.PARAMETROS:
            self.vars[clave].set(default)
            lbl, f = self.value_labels[clave]
            lbl.config(text=f.format(default))
        self.actualizar()

    def actualizar(self):
        """Recalcula ambas trayectorias y refresca gráfico + panel."""
        self._after_id = None

        v0 = self.vars["v0"].get()
        angulo = self.vars["angulo"].get()
        masa = self.vars["masa"].get()
        k = self.vars["k"].get()
        viento = self.vars["viento"].get()

        # Ideal: sin arrastre (k=0) -> el viento no influye
        ideal = simular_trayectoria(v0, angulo, masa, k=0.0, viento=0.0)
        # Real: arrastre con viento
        real = simular_trayectoria(v0, angulo, masa, k=k, viento=viento)
        self._ultimo_ideal, self._ultimo_real = ideal, real

        # --- Curvas (solo se actualizan los datos: rápido) ---
        self.linea_ideal.set_data(ideal["xs"], ideal["ys"])
        self.linea_real.set_data(real["xs"], real["ys"])

        # --- Artistas dinámicos: se eliminan y se vuelven a crear ---
        for art in self._artistas:
            art.remove()
        self._artistas = []

        # Relleno bajo la curva real
        relleno = self.ax.fill_between(real["xs"], real["ys"], color=COL_REAL,
                                       alpha=0.10)
        self._artistas.append(relleno)

        # Marcador del vértice (altura máxima del modelo real) -> punto blanco
        (m_vert,) = self.ax.plot([real["x_altura_max"]], [real["altura_max"]],
                                 "o", color=COL_VERTICE, ms=8, zorder=6,
                                 markeredgecolor="black")
        # Marcador de impacto -> punto rojo
        (m_imp,) = self.ax.plot([real["alcance"]], [0.0], "o", color=COL_IMPACTO,
                                ms=9, zorder=6, markeredgecolor="white")
        self._artistas.extend([m_vert, m_imp])

        # Etiquetas de los marcadores
        a_vert = self.ax.annotate(
            f"VÉRTICE\n{real['altura_max']:.1f} m", xy=(real["x_altura_max"],
            real["altura_max"]), xytext=(0, 14), textcoords="offset points",
            color=COL_VERTICE, fontsize=8, ha="center", fontweight="bold")
        a_imp = self.ax.annotate(
            f"IMPACTO\n{real['alcance']:.1f} m", xy=(real["alcance"], 0),
            xytext=(0, 16), textcoords="offset points", color=COL_IMPACTO,
            fontsize=8, ha="center", fontweight="bold")
        self._artistas.extend([a_vert, a_imp])

        # Caja de información del viento (coordenadas relativas a los ejes)
        if abs(viento) > 1e-9:
            if viento > 0:
                texto = f"Viento a Favor →  ({viento:.0f} m/s)"
            else:
                texto = f"←  Viento en Contra  ({abs(viento):.0f} m/s)"
            t_viento = self.ax.text(
                0.5, 0.93, texto, transform=self.ax.transAxes, color=COL_VIENTO,
                fontsize=11, fontweight="bold", ha="center",
                bbox=dict(boxstyle="round,pad=0.4", fc="#202000", ec=COL_VIENTO,
                          alpha=0.85))
            self._artistas.append(t_viento)

        # --- Límites dinámicos (el viento puede desplazar la curva) ---
        x_min = min(0.0, min(real["xs"]))
        x_max = max(ideal["alcance"], max(real["xs"]), 1.0)
        y_max = max(ideal["altura_max"], real["altura_max"], 1.0)
        margen_x = (x_max - x_min) * 0.08 + 1.0
        self.ax.set_xlim(x_min - margen_x, x_max + margen_x)
        self.ax.set_ylim(0, y_max * 1.20)

        self.canvas.draw_idle()

        # --- Panel numérico ---
        for clave in ("alcance", "altura_max", "tiempo_vuelo"):
            self.celdas[(clave, "ideal")].config(text=f"{ideal[clave]:.2f}")
            self.celdas[(clave, "real")].config(text=f"{real[clave]:.2f}")

        d_alcance = ideal["alcance"] - real["alcance"]
        pct = (d_alcance / ideal["alcance"] * 100) if ideal["alcance"] > 0 else 0.0
        self.lbl_dif.config(
            text=(f"Efecto aire+viento sobre el alcance:\n"
                  f"Δ = {d_alcance:.2f} m  ({pct:.1f} %)\n"
                  f"(dt = {DT} s · g = {G} m/s²)"))

    # ------------------------------------------------------------------ #
    #  Exportación
    # ------------------------------------------------------------------ #
    def _exportar_csv(self):
        if not (self._ultimo_ideal and self._ultimo_real):
            return
        ruta = filedialog.asksaveasfilename(
            title="Guardar datos", defaultextension=".csv",
            filetypes=[("Archivo CSV", "*.csv")], initialfile="trayectorias.csv")
        if not ruta:
            return
        try:
            with open(ruta, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["modelo", "x (m)", "y (m)"])
                for modelo, datos in (("ideal", self._ultimo_ideal),
                                      ("real", self._ultimo_real)):
                    for x, y in zip(datos["xs"], datos["ys"]):
                        w.writerow([modelo, f"{x:.5f}", f"{y:.5f}"])
            messagebox.showinfo("Exportar", f"Datos guardados en:\n{ruta}")
        except OSError as e:
            messagebox.showerror("Error", str(e))

    def _exportar_png(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar gráfica", defaultextension=".png",
            filetypes=[("Imagen PNG", "*.png"), ("Documento PDF", "*.pdf")],
            initialfile="grafica_trayectorias.png")
        if not ruta:
            return
        try:
            self.fig.savefig(ruta, dpi=200, bbox_inches="tight",
                             facecolor=self.fig.get_facecolor())
            messagebox.showinfo("Exportar", f"Gráfica guardada en:\n{ruta}")
        except OSError as e:
            messagebox.showerror("Error", str(e))


# --------------------------------------------------------------------------- #
#  Punto de entrada
# --------------------------------------------------------------------------- #
if __name__ == "__main__":
    app = SimuladorGUI()
    app.mainloop()
