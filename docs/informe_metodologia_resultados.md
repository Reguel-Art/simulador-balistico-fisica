# Borrador — Metodología y Resultados

> Trabajo: *Desarrollo de un Simulador Computacional de Trayectorias Balísticas con
> Resistencia Aerodinámica mediante el Método de Euler.*
> Texto base editable. Las cifras provienen de las corridas del simulador con los
> parámetros por defecto (v₀ = 30 m/s, θ = 45°, m = 1.0 kg, k = 0.04, dt = 0.001 s).

---

## 3. Metodología

### 3.1 Modelo físico

El proyectil se lanza desde el origen del sistema de referencia, con velocidad
inicial **v₀** y ángulo de elevación **θ**. Sus componentes iniciales de velocidad son:

$$v_{x,0} = v_0\cos\theta, \qquad v_{y,0} = v_0\sin\theta$$

Se estudian dos modelos:

**a) Modelo ideal (vacío).** La única fuerza es el peso, de modo que la aceleración
es constante:

$$a_x = 0, \qquad a_y = -g$$

con $g = 9.81\ \mathrm{m/s^2}$. Este modelo posee solución analítica conocida y se
emplea como referencia para validar el método numérico.

**b) Modelo real (con resistencia del aire).** Además del peso actúa una fuerza de
arrastre aerodinámico de tipo **cuadrático**, opuesta a la velocidad:

$$\vec{F}_{\text{drag}} = -k\,\lvert \vec{v}\rvert\,\vec{v}$$

donde $\lvert\vec v\rvert = \sqrt{v_x^2 + v_y^2}$ es la rapidez instantánea y $k$ un
coeficiente de arrastre que agrupa las propiedades físicas del medio y del cuerpo
$\left(k = \tfrac{1}{2}\rho\,C_d\,A\right)$. Aplicando la segunda ley de Newton y
dividiendo entre la masa $m$, se obtienen las **ecuaciones de aceleración acopladas**:

$$a_x = -\frac{k}{m}\sqrt{v_x^2 + v_y^2}\;v_x$$

$$a_y = -g - \frac{k}{m}\sqrt{v_x^2 + v_y^2}\;v_y$$

El acoplamiento (cada componente depende de la rapidez total) impide una solución
analítica cerrada y justifica el uso de un **método numérico**.

### 3.2 Método numérico de Euler

El método de Euler explícito aproxima la solución de una ecuación diferencial
$\frac{dy}{dt} = f(t, y)$ avanzando en pasos discretos de tamaño $\Delta t$:

$$y_{n+1} = y_n + f(t_n, y_n)\,\Delta t$$

Aplicado a nuestro sistema de cuatro variables de estado
$(x, y, v_x, v_y)$, las ecuaciones de actualización en cada paso $n \to n+1$ son:

$$
\begin{aligned}
x_{n+1} &= x_n + v_{x,n}\,\Delta t \\
y_{n+1} &= y_n + v_{y,n}\,\Delta t \\
v_{x,n+1} &= v_{x,n} + a_{x,n}\,\Delta t \\
v_{y,n+1} &= v_{y,n} + a_{y,n}\,\Delta t
\end{aligned}
$$

donde $a_{x,n}$ y $a_{y,n}$ se evalúan con las velocidades del instante $n$.
Se empleó un paso de tiempo **$\Delta t = 0.001\ \mathrm{s}$**. La simulación se
detiene cuando el proyectil regresa al suelo ($y \le 0$); en ese instante se
**interpola linealmente** entre los dos últimos puntos para hallar con precisión el
punto de impacto, el alcance y el tiempo de vuelo, evitando el error de
discretización en el último paso.

### 3.3 Pseudocódigo

```
ENTRADAS: v0, θ, m, k, g, Δt
vx ← v0·cos(θ);  vy ← v0·sin(θ)
x ← 0;  y ← 0;  t ← 0
mientras (y ≥ 0):
    v ← √(vx² + vy²)                  # rapidez instantánea
    ax ← −(k/m)·v·vx                  # aceleración en x
    ay ← −g − (k/m)·v·vy              # aceleración en y
    x  ← x + vx·Δt                    # paso de Euler (posición)
    y  ← y + vy·Δt
    vx ← vx + ax·Δt                   # paso de Euler (velocidad)
    vy ← vy + ay·Δt
    t  ← t + Δt
    guardar (t, x, y)
interpolar el punto exacto de impacto en y = 0
SALIDAS: trayectoria (t, x, y), alcance, altura máxima, tiempo de vuelo
```

Para el modelo ideal basta con fijar $k = 0$, lo que anula el término de arrastre y
reduce las ecuaciones al tiro parabólico clásico.

### 3.4 Implementación e interfaz

El simulador se programó en **Python 3**, empleando `tkinter` para la interfaz
gráfica y `matplotlib` (integrado mediante `FigureCanvasTkAgg`) para la
visualización. La herramienta permite modificar en tiempo real $v_0$, $\theta$, $m$
y $k$ mediante deslizadores, y muestra simultáneamente ambas trayectorias junto con
un panel de resultados numéricos (alcance, altura máxima, tiempo de vuelo, y rapidez
y ángulo de impacto). Adicionalmente, un módulo de análisis genera los estudios de
convergencia y de ángulo óptimo descritos en la sección de resultados.

---

## 4. Resultados y discusión

### 4.1 Validación del método: convergencia

Para verificar la implementación se comparó el alcance calculado por el método de
Euler (modelo ideal) contra el valor **analítico exacto**
$R = \dfrac{v_0^2\sin(2\theta)}{g} = 91.743\ \mathrm{m}$ (para $v_0 = 30$ m/s,
$\theta = 45°$), variando el paso de tiempo $\Delta t$.

| $\Delta t$ (s) | Alcance Euler (m) | Error absoluto (m) |
|:---:|:---:|:---:|
| 0.1000 | 93.856 | 2.1125 |
| 0.0500 | 92.801 | 1.0576 |
| 0.0200 | 92.167 | 0.4239 |
| 0.0100 | 91.955 | 0.2120 |
| 0.0050 | 91.849 | 0.1061 |
| 0.0020 | 91.786 | 0.0424 |
| 0.0010 | 91.764 | 0.0212 |
| 0.0005 | 91.754 | 0.0106 |

Se observa que **al reducir $\Delta t$ a la mitad, el error también se reduce
aproximadamente a la mitad**. Este comportamiento lineal confirma que el método de
Euler es de **primer orden**, es decir, su error global es proporcional a $\Delta t$
($\text{error} \propto \Delta t^{1}$). En la Figura 1 (escala log-log) los puntos se
alinean con una recta de pendiente 1, lo que valida tanto la implementación como la
elección de $\Delta t = 0.001\ \mathrm{s}$, que produce un error de apenas
$\approx 0.02$ m (≈ 0.02 %), despreciable para los fines del estudio.

> *(Insertar aquí `fig_convergencia.png` — Figura 1: Convergencia del método de Euler.)*

### 4.2 Comparación ideal vs. real

Con los parámetros por defecto ($v_0 = 30$ m/s, $\theta = 45°$, $m = 1.0$ kg,
$k = 0.04$) se obtuvieron los siguientes resultados:

| Magnitud | Modelo ideal | Modelo real | Reducción |
|:---|:---:|:---:|:---:|
| Alcance máximo X (m) | 91.76 | 28.46 | 69 % |
| Altura máxima Y (m) | 22.95 | 10.75 | 53 % |
| Tiempo de vuelo (s) | 4.33 | 2.93 | 32 % |
| Rapidez de impacto (m/s) | 30.00 | 12.47 | — |
| Ángulo de impacto (°) | 45.0 | 67.5 | — |

La resistencia del aire produce una **drástica disminución del alcance (≈ 69 %)** y
de la altura máxima. Además, se evidencian dos efectos físicos relevantes:

1. **Pérdida de simetría.** En el vacío la trayectoria es una parábola simétrica y el
   proyectil impacta con la misma rapidez (30 m/s) y el mismo ángulo (45°) de salida,
   por conservación de la energía mecánica. Con aire, en cambio, el proyectil llega al
   suelo con **menor rapidez (12.47 m/s)** y con un **ángulo más empinado (67.5°)**:
   el arrastre disipa energía y frena con mayor intensidad la componente horizontal,
   por lo que la rama descendente es más vertical que la ascendente.

2. **Velocidad límite.** Durante la caída, el arrastre tiende a equilibrar al peso, de
   modo que la rapidez de impacto es mucho menor que en el caso ideal.

> *(Insertar aquí la captura de la GUI mostrando ambas trayectorias.)*

### 4.3 Ángulo óptimo de alcance

Se barrió el ángulo de lanzamiento de 10° a 89° (manteniendo $v_0 = 30$ m/s) para
ambos modelos. En el **modelo ideal el alcance máximo se obtiene a 45°**, en perfecto
acuerdo con la predicción teórica. Sin embargo, en el **modelo real el óptimo se
desplaza a $\approx 37°$**.

Este resultado tiene una explicación física clara: ángulos elevados implican
trayectorias más largas y velocidades mayores durante más tiempo, sobre las cuales el
arrastre (proporcional a $v^2$) actúa de forma más penalizante. El sistema "prefiere"
entonces un ángulo menor que reduce el tiempo de exposición al arrastre. La Figura 2
muestra ambas curvas de alcance frente al ángulo, con sus respectivos máximos.

> *(Insertar aquí `fig_angulo_optimo.png` — Figura 2: Alcance vs. ángulo de lanzamiento.)*

### 4.4 Limitaciones del modelo

El modelo asume: gravedad constante, coeficiente de arrastre $k$ constante (en la
realidad $C_d$ depende del número de Reynolds), densidad del aire uniforme, ausencia
de viento y de efecto Magnus (rotación del proyectil). Estas simplificaciones son
razonables para el alcance y las velocidades estudiadas, pero deben tenerse en cuenta
al extrapolar los resultados a situaciones reales.

---

## 5. Conclusiones (esbozo)

- Se desarrolló un simulador interactivo que integra numéricamente, mediante el
  método de Euler, el movimiento de un proyectil con y sin resistencia del aire.
- El método fue **validado**: su error es de primer orden y, con $\Delta t = 0.001$ s,
  reproduce la solución analítica con un error inferior al 0.03 %.
- La resistencia aerodinámica **reduce el alcance en ≈ 69 %**, rompe la simetría de la
  trayectoria y **desplaza el ángulo óptimo de 45° a ≈ 37°**, demostrando la
  importancia de incluir el arrastre en aplicaciones de ingeniería.
