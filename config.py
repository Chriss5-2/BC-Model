# config.py

# Dimensiones del tejido (Grid)
TAMANO_GRID = 50

# Parámetros iniciales
NUM_MACROFAGOS = 40
NUM_BACTERIAS_INICIO = 4
NUM_OBSTACULOS = 80

# Reglas biológicas
TIEMPO_REPRODUCCION_BACTERIA = 10  # Ticks necesarios para clonarse
EMISION_QUIMICO = 100.0            # Cantidad de citoquinas que emite una bacteria por tick
TASA_DIFUSION = 0.7                # Qué tan rápido se esparce el químico (0 a 1)
TASA_DECAIMIENTO = 0.9             # Qué tan rápido desaparece el químico (0 a 1)
PROB_MUERTE_MACROFAGO = 0.10       # Probabilidad de morir al intentar comer una bacteria
LIMITE_DIGESTION_BASE = 5          # Cuántas bacterias puede comer antes de morir


# Diccionario de IDs para la matriz física
VACIO = 0
MACROFAGO = 1
BACTERIA = 2
OBSTACULO = 3