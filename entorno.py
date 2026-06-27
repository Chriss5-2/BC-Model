# entorno.py
import numpy as np
from scipy.signal import convolve2d
from config import *
from agentes import Macrofago, Bacteria

class Entorno:
    def __init__(self):
        # Matriz física (quién está dónde) y Matriz química (gradiente)
        self.grid = np.zeros((TAMANO_GRID, TAMANO_GRID), dtype=int)
        self.quimico = np.zeros((TAMANO_GRID, TAMANO_GRID), dtype=float)
        
        self.macrofagos = []
        self.bacterias = []
        
        # Kernel de difusión (cómo se esparce el líquido en cruz)
        self.kernel_difusion = np.array([[0.0, 0.2, 0.0],
                                         [0.2, 0.2, 0.2],
                                         [0.0, 0.2, 0.0]])

    def inicializar_mundo(self, num_macrofagos=NUM_MACROFAGOS, num_bacterias=NUM_BACTERIAS_INICIO, limite_digestion=LIMITE_DIGESTION_BASE):
        # Limpiar el estado anterior (para reinicios)
        self.grid.fill(VACIO)
        self.quimico.fill(0.0)
        self.macrofagos = []
        self.bacterias = []

        # Colocar obstáculos aleatorios
        for _ in range(NUM_OBSTACULOS):
            x, y = np.random.randint(0, TAMANO_GRID, 2)
            self.grid[x, y] = OBSTACULO

        # Colocar Bacterias agrupadas en el centro
        centro = TAMANO_GRID // 2
        for _ in range(num_bacterias):
            x, y = centro + np.random.randint(-2, 3), centro + np.random.randint(-2, 3)
            # Aseguramos no caer en obstáculo
            if self.grid[x, y] == VACIO:
                self.agregar_bacteria(x, y)

        # Colocar Macrófagos
        for _ in range(num_macrofagos):
            x, y = np.random.randint(0, TAMANO_GRID, 2)
            if self.grid[x, y] == VACIO:
                m = Macrofago(x, y, limite_digestion=limite_digestion)
                self.macrofagos.append(m)
                self.grid[x, y] = MACROFAGO

    def generar_herida(self, x, y, cantidad):
        # Intenta colocar bacterias alrededor del punto de clic (la herida)
        for _ in range(cantidad):
            nx = x + np.random.randint(-3, 4)
            ny = y + np.random.randint(-3, 4)
            # Verificar límites y que esté vacío
            if 0 <= nx < TAMANO_GRID and 0 <= ny < TAMANO_GRID:
                if self.grid[nx, ny] == VACIO:
                    self.agregar_bacteria(nx, ny)

    def agregar_bacteria(self, x, y):
        if self.grid[x, y] == VACIO:
            b = Bacteria(x, y)
            self.bacterias.append(b)
            self.grid[x, y] = BACTERIA

    def eliminar_bacteria(self, x, y):
        self.grid[x, y] = VACIO
        # Encontrar la bacteria, marcarla como muerta y sacarla de la lista activa
        for b in self.bacterias:
            if b.x == x and b.y == y:
                b.viva = False
        self.bacterias = [b for b in self.bacterias if b.viva]

    def eliminar_macrofago(self, m):
        if self.grid[m.x, m.y] == MACROFAGO:
            self.grid[m.x, m.y] = VACIO
        if m in self.macrofagos:
            self.macrofagos.remove(m)

    def obtener_coordenadas_vecinas(self, x, y):
        # Devuelve vecinos en cruz (arriba, abajo, izq, der) dentro de los límites
        movimientos = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        # Aleatorizar para que los agentes no tengan un sesgo direccional al buscar (ej. no mirar siempre arriba primero)
        np.random.shuffle(movimientos)
        vecinos = []
        for dx, dy in movimientos:
            nx, ny = x + dx, y + dy
            if 0 <= nx < TAMANO_GRID and 0 <= ny < TAMANO_GRID:
                vecinos.append((nx, ny))
        return vecinos

    def obtener_vecinos_vacios(self, x, y):
        return [(vx, vy) for vx, vy in self.obtener_coordenadas_vecinas(x, y) if self.grid[vx, vy] == VACIO]

    def step(self):
        # 1. Difusión del químico
        self.quimico = convolve2d(self.quimico, self.kernel_difusion * TASA_DIFUSION, mode='same')
        self.quimico *= TASA_DECAIMIENTO # El químico se evapora lentamente

        # 2. Turno de Bacterias (pueden modificar la lista al reproducirse)
        for b in list(self.bacterias): 
            b.step(self)

        # 3. Turno de Macrófagos
        # Desordenar la lista evita que un agente siempre mueva primero (sesgo direccional)
        np.random.shuffle(self.macrofagos) 
        # Iteramos sobre una copia en caso de que un macrófago muera (se elimine) durante su turno
        for m in list(self.macrofagos):
            if m in self.macrofagos: # Verificar que no haya sido eliminado ya
                m.step(self)