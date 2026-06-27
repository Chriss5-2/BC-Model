# agentes.py
import numpy as np
from config import *

class Bacteria:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.energia = 0
        self.viva = True
        # Direcciones posibles (arriba, abajo, izq, der) y una preferida al azar
        self.movimientos = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        self.direccion_preferida = np.random.randint(0, 4)

    def step(self, entorno):
        if not self.viva:
            return
            
        # Estado: Emisión de químico
        entorno.quimico[self.x, self.y] += EMISION_QUIMICO
        self.energia += 1

        # Estado: Expansión (Contagio sesgado espacialmente)
        if self.energia >= TIEMPO_REPRODUCCION_BACTERIA:
            vecinos_vacios = entorno.obtener_vecinos_vacios(self.x, self.y)
            if vecinos_vacios:
                # Determinar la coordenada si se moviera en su dirección preferida
                dx, dy = self.movimientos[self.direccion_preferida]
                pref_x, pref_y = self.x + dx, self.y + dy
                
                # Hay un 80% de probabilidad de que intente crecer en su dirección preferida si está libre
                if (pref_x, pref_y) in vecinos_vacios and np.random.rand() < 0.8:
                    nx, ny = pref_x, pref_y
                else:
                    # De lo contrario, elige una dirección al azar de las vacías
                    nx, ny = vecinos_vacios[np.random.randint(len(vecinos_vacios))]
                    
                entorno.agregar_bacteria(nx, ny)
                self.energia = 0 # Reinicia su temporizador

class Macrofago:
    def __init__(self, x, y, limite_digestion=LIMITE_DIGESTION_BASE):
        self.x = x
        self.y = y
        self.bacterias_comidas = 0
        self.limite_digestion = limite_digestion

    def step(self, entorno):
        # 1. Sentir el entorno adyacente (Arriba, Abajo, Izq, Der)
        vecinos = entorno.obtener_coordenadas_vecinas(self.x, self.y)
        
        # 2. Estado: Fagocitosis (Buscar bacterias adyacentes para comer)
        for vx, vy in vecinos:
            if entorno.grid[vx, vy] == BACTERIA:
                # Probabilidad de morir en el intento (toxinas bacterianas)
                if np.random.rand() < PROB_MUERTE_MACROFAGO:
                    entorno.eliminar_macrofago(self)
                    return
                
                entorno.eliminar_bacteria(vx, vy)
                self.bacterias_comidas += 1
                
                # Morir si excede su límite de digestión
                if self.bacterias_comidas >= self.limite_digestion:
                    entorno.eliminar_macrofago(self)
                return # Si come (o muere), termina su turno

        # 3. Filtrar solo las casillas donde físicamente puede moverse (vacías)
        vecinos_vacios = entorno.obtener_vecinos_vacios(self.x, self.y)
        if not vecinos_vacios:
            return # Estado: Bloqueo (Atascado en el enjambre, espera)

        # 4. Estado: Quimiotaxis vs Exploración
        mejor_casilla = None
        max_quimico = 0

        for vx, vy in vecinos_vacios:
            nivel = entorno.quimico[vx, vy]
            if nivel > max_quimico:
                max_quimico = nivel
                mejor_casilla = (vx, vy)

        # Si detectó químico, va a la mejor casilla. Si no (todo es 0), va al azar.
        if max_quimico > 0:
            nx, ny = mejor_casilla
        else:
            nx, ny = vecinos_vacios[np.random.randint(len(vecinos_vacios))]

        # Ejecutar movimiento: Actualizar la matriz física y sus coordenadas
        entorno.grid[self.x, self.y] = VACIO
        self.x, self.y = nx, ny
        entorno.grid[self.x, self.y] = MACROFAGO