# 🎯 Simulador de Trayectorias Balísticas con Resistencia Aerodinámica

Simulador computacional del movimiento de un proyectil que compara un **modelo
ideal** (vacío, solo gravedad) frente a un **modelo real** (con arrastre
aerodinámico cuadrático y viento horizontal), resuelto numéricamente mediante el
**Método de Euler**.

> Proyecto final del curso **Física I para Ingeniería**.
> Título: *Desarrollo de un Simulador Computacional de Trayectorias Balísticas con
> Resistencia Aerodinámica mediante el Método de Euler.*

---

## 📐 Modelo físico

El proyectil parte del origen con velocidad `v₀` y ángulo `θ`. El arrastre depende
de la velocidad **relativa al aire** (viento horizontal `v_w`):

```
v_rel_x = v_x − v_w        v_rel_y = v_y
v_inst  = √(v_rel_x² + v_rel_y²)

a_x = −(k/m) · v_inst · v_rel_x
a_y = −g − (k/m) · v_inst · v_rel_y
```

Integración: **Método de Euler explícito**
(`Δt = 0.001 s` en escritorio, `Δt = 0.01 s` en el backend web).

---

## 📂 Estructura del proyecto

```
simulador-trayectorias/
├── backend/        API REST en Flask (POST /simular)
│   └── app.py
├── frontend/       Dashboard web (Tailwind CSS + Chart.js)
│   └── index.html
├── desktop/        Aplicación de escritorio (tkinter + matplotlib, tema HUD)
│   └── simulador_trayectorias.py
├── analysis/       Estudios científicos para el informe
│   ├── analisis_resultados.py
│   └── figures/    Figuras generadas (convergencia, ángulo óptimo)
├── docs/           Documentación y material del curso
│   ├── informe_metodologia_resultados.md
│   ├── clases/     (PDFs de clase)
│   └── rubricas/   (rúbricas de evaluación)
├── requirements.txt
└── README.md
```

---

## 🚀 Instalación

Requiere **Python 3.10+**. Desde la raíz del proyecto:

```bash
pip install -r requirements.txt
```

---

## ▶️ Cómo ejecutar

### 1) Aplicación de escritorio (todo en uno)
Interfaz interactiva con tema HUD/radar, sliders en tiempo real y exportación.
```bash
python desktop/simulador_trayectorias.py
```

### 2) Versión web (Cliente–Servidor)
**Terminal 1 — backend (servidor Flask):**
```bash
python backend/app.py
```
El servidor queda en `http://127.0.0.1:5000`.

**Luego — frontend:** abre `frontend/index.html` en el navegador
(doble clic). El dashboard hace peticiones `fetch` a la API.

### 3) Análisis para el informe
Genera las figuras de convergencia y de ángulo óptimo en `analysis/figures/`.
```bash
python analysis/analisis_resultados.py
```

---

## ✨ Características

- Comparación simultánea **ideal vs. real** en una misma gráfica.
- **Viento horizontal** configurable (a favor / en contra) vía velocidad relativa.
- Controles en tiempo real: `v₀`, ángulo, masa, coeficiente de fricción `k`, viento.
- Métricas: alcance, altura máxima, tiempo de vuelo (y velocidad/ángulo de impacto en escritorio).
- Marcadores automáticos de vértice e impacto.
- Exportación de datos (CSV) y de la gráfica (PNG).
- **Validación numérica**: el error del método de Euler es de primer orden `O(Δt)`,
  comprobado contra la solución analítica exacta.

---

## 🧪 Resultados destacados

- Con resistencia del aire (`k=0.04`), el alcance se reduce **≈ 69 %** respecto al vacío.
- El **ángulo óptimo de alcance** baja de **45° (ideal)** a **≈ 37° (con aire)**.
- El error del alcance se reduce a la mitad al reducir `Δt` a la mitad → método de **primer orden**.

---

## 🛠️ Tecnologías

| Capa | Tecnología |
|------|-----------|
| Backend | Python · Flask · flask-cors |
| Frontend | HTML · Tailwind CSS · Chart.js |
| Escritorio | Python · tkinter · matplotlib |
| Cálculo | Método de Euler (integración numérica) |

---

## 👤 Autor

**Reguel_Art** — Física I para Ingeniería.


Ejecucion:
  Y si es la primera vez o en otra máquina, instala dependencias antes:
  pip install -r requirements.txt
  
cd "E:\\Uni.Cientifica\\Ciclo 4\\Fisica I\\Simulador de Trayectorias"
python "simulador_trayectorias.py"
