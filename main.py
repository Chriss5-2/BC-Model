# main.py
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.colors import ListedColormap
from matplotlib.widgets import Slider, Button
from entorno import Entorno
from config import *

# Inicializar modelo
modelo = Entorno()
# Empezar sin bacterias para la demostración interactiva
modelo.inicializar_mundo(num_bacterias=0)

# Configuración Visual
# 0: Fondo (Negro), 1: Macrofago (Blanco), 2: Bacteria (Rojo), 3: Obstáculo (Gris oscuro)
colores = ListedColormap(['#111111', '#ffffff', '#ff3333', '#444444'])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
plt.subplots_adjust(bottom=0.35) # Hacer más espacio en la parte inferior para 3 controles
fig.suptitle("Simulación Basada en Agentes: Respuesta Inmunológica")

# Eje 1: Visualización física (Los agentes)
img_grid = ax1.imshow(modelo.grid, cmap=colores, vmin=0, vmax=3)
ax1.set_title("Tejido (Agentes)")
ax1.axis('off')

# Eje 2: Visualización del químico (El rastro invisible)
img_quimico = ax2.imshow(modelo.quimico, cmap='viridis')
ax2.set_title("Gradiente de Citoquinas (Químico)")
ax2.axis('off')

# --- CONTROLES INTERACTIVOS ---
ax_mac = plt.axes([0.15, 0.20, 0.50, 0.03])
slider_mac = Slider(ax_mac, 'Macrófagos', 1, 200, valinit=NUM_MACROFAGOS, valstep=1)

ax_bac = plt.axes([0.15, 0.13, 0.50, 0.03])
slider_bac = Slider(ax_bac, 'Bact/Herida', 1, 50, valinit=NUM_BACTERIAS_INICIO, valstep=1)

ax_dig = plt.axes([0.15, 0.06, 0.50, 0.03])
slider_dig = Slider(ax_dig, 'Lím. Digestión', 1, 20, valinit=LIMITE_DIGESTION_BASE, valstep=1)

# Botones a la derecha
ax_pause = plt.axes([0.72, 0.20, 0.20, 0.04])
btn_pause = Button(ax_pause, 'Pausa / Jugar')

ax_step = plt.axes([0.72, 0.13, 0.20, 0.04])
btn_step = Button(ax_step, 'Paso a Paso')

ax_reset = plt.axes([0.72, 0.06, 0.20, 0.04])
btn_reset = Button(ax_reset, 'Reiniciar')

is_paused = False

def toggle_pause(event):
    global is_paused
    if is_paused:
        anim.event_source.start()
        is_paused = False
    else:
        anim.event_source.stop()
        is_paused = True

btn_pause.on_clicked(toggle_pause)

def next_step(event):
    # Solo avanza si la animación está en pausa para evitar choques
    if is_paused:
        actualizar(0)
        fig.canvas.draw_idle()

btn_step.on_clicked(next_step)

def reiniciar_sim(event):
    # Reiniciar con 0 bacterias y los parámetros de los sliders
    modelo.inicializar_mundo(
        num_macrofagos=int(slider_mac.val), 
        num_bacterias=0,
        limite_digestion=int(slider_dig.val)
    )
    img_grid.set_data(modelo.grid)
    img_quimico.set_data(modelo.quimico)
    fig.canvas.draw_idle()

btn_reset.on_clicked(reiniciar_sim)

def onclick(event):
    # Si el clic ocurre en el gráfico del tejido (ax1)
    if event.inaxes == ax1:
        # imshow muestra la matriz numpy donde ydata=fila(x) y xdata=columna(y)
        x = int(event.ydata + 0.5)
        y = int(event.xdata + 0.5)
        # Generar herida con la cantidad de bacterias del slider
        modelo.generar_herida(x, y, int(slider_bac.val))

fig.canvas.mpl_connect('button_press_event', onclick)

def actualizar(frame):
    modelo.step()
    
    # Actualizar gráficos
    img_grid.set_data(modelo.grid)
    img_quimico.set_data(modelo.quimico)
    
    # Ajustar el brillo del mapa químico dinámicamente
    img_quimico.set_clim(vmin=0, vmax=max(1, modelo.quimico.max()))
    
    return img_grid, img_quimico

# Ejecutar bucle
anim = animation.FuncAnimation(fig, actualizar, frames=200, interval=100, blit=False)
plt.show()