import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import qmc

# Importamos los módulos para poder parchear sus variables globales dinámicamente
import config
import agentes
import entorno

# --- 1. DEFINIR PARÁMETROS Y RANGOS ---
# Definimos el nombre de la variable y sus límites [min, max]
parametros = {
    'num_macrofagos': [10, 80],
    'limite_digestion': [2, 15],
    'prob_muerte_macrofago': [0.0, 0.4],
    'tiempo_reproduccion_bacteria': [5, 20],
    'tasa_difusion': [0.4, 0.9]
}
nombres_params = list(parametros.keys())
num_params = len(nombres_params)
NUM_MUESTRAS = 200  # Cuántas simulaciones correr (puedes subirlo a 500 o 1000 para el informe final)
MAX_TICKS = 500     # Tiempo límite para cada simulación

# --- 2. MUESTREO LHS (Hypercubo Latino) ---
print(f"Generando {NUM_MUESTRAS} muestras mediante LHS...")
sampler = qmc.LatinHypercube(d=num_params)
muestras_lhs_raw = sampler.random(n=NUM_MUESTRAS)

# Escalar las muestras crudas a nuestros límites biológicos reales
muestras = np.zeros_like(muestras_lhs_raw)
for i, nombre in enumerate(nombres_params):
    l_min, l_max = parametros[nombre]
    muestras[:, i] = l_min + muestras_lhs_raw[:, i] * (l_max - l_min)

df_muestras = pd.DataFrame(muestras, columns=nombres_params)
# Asegurar que los parámetros discretos sean enteros
df_muestras['num_macrofagos'] = df_muestras['num_macrofagos'].astype(int)
df_muestras['limite_digestion'] = df_muestras['limite_digestion'].astype(int)
df_muestras['tiempo_reproduccion_bacteria'] = df_muestras['tiempo_reproduccion_bacteria'].astype(int)

# --- 3. EJECUCIÓN MASIVA (HEADLESS) ---
resultados = []

print(f"\nIniciando {NUM_MUESTRAS} simulaciones en segundo plano. Esto puede tardar un minuto...")
for idx, row in df_muestras.iterrows():
    if idx % 20 == 0:
        print(f"Progreso: Simulaciones {idx}/{NUM_MUESTRAS}...")
        
    # Parchear variables globales de los módulos
    agentes.PROB_MUERTE_MACROFAGO = row['prob_muerte_macrofago']
    agentes.TIEMPO_REPRODUCCION_BACTERIA = int(row['tiempo_reproduccion_bacteria'])
    entorno.TASA_DIFUSION = row['tasa_difusion']
    
    # Crear modelo
    modelo = entorno.Entorno()
    # Para la prueba estadística, siempre iniciamos con 10 bacterias agrupadas en el centro
    modelo.inicializar_mundo(
        num_macrofagos=int(row['num_macrofagos']), 
        num_bacterias=10, 
        limite_digestion=int(row['limite_digestion'])
    )
    
    # Correr hasta MAX_TICKS o hasta que los macrófagos ganen
    ticks_tomados = MAX_TICKS
    for t in range(MAX_TICKS):
        modelo.step()
        if len(modelo.bacterias) == 0:
            ticks_tomados = t
            break
            
    resultados.append(ticks_tomados)

df_muestras['ticks_limpiar'] = resultados

# --- 4. CÁLCULO DE PRCC ---
print("\nCalculando PRCC...")
def calcular_prcc(df_in, df_out):
    """
    Calcula el PRCC (Coeficiente de Correlación de Rango Parcial) invirtiendo
    la matriz de covarianza de los rangos de los datos.
    """
    df_full = df_in.copy()
    df_full['OUTPUT'] = df_out
    
    # Transformación a Rangos (Rank Transformation)
    # Esto es crucial para el PRCC porque aplana cualquier relación no lineal
    df_ranks = df_full.rank()
    
    # Matriz de correlación sobre los rangos (Equivalente a Spearman)
    C = df_ranks.corr().values
    
    # Matriz de precisión (inversa de la matriz de correlación)
    try:
        P = np.linalg.inv(C)
    except np.linalg.LinAlgError:
        print("Error: Matriz singular.")
        return np.zeros(df_in.shape[1])
        
    prcc_values = []
    out_idx = C.shape[0] - 1 # El índice de la variable 'OUTPUT'
    
    for i in range(df_in.shape[1]):
        # Fórmula matemática PRCC: r_{ij} = - P_{ij} / sqrt(P_{ii} * P_{jj})
        val = -P[i, out_idx] / np.sqrt(P[i, i] * P[out_idx, out_idx])
        prcc_values.append(val)
        
    return prcc_values

prcc_vals = calcular_prcc(df_muestras[nombres_params], df_muestras['ticks_limpiar'])

# --- 5. VISUALIZACIÓN (GRÁFICO TORNADO) ---
plt.figure(figsize=(10, 6))

# Ordenar valores de menor a mayor impacto para que quede en forma de tornado
indices = np.argsort(prcc_vals)
nombres_ordenados = [nombres_params[i] for i in indices]
valores_ordenados = [prcc_vals[i] for i in indices]

# Colores: Rojo si acorta el tiempo (ayuda al macrófago), Azul si alarga el tiempo (ayuda a la bacteria)
colores = ['red' if val < 0 else 'blue' for val in valores_ordenados]

plt.barh(nombres_ordenados, valores_ordenados, color=colores)
plt.axvline(x=0, color='black', linestyle='--')
plt.xlabel("Coeficiente PRCC")
plt.title("Análisis de Sensibilidad PRCC\n(Impacto en el Tiempo Necesario para Limpiar la Infección)")
plt.xlim(-1.1, 1.1)

# Agregar etiquetas numéricas en las barras
for index, value in enumerate(valores_ordenados):
    plt.text(value, index, f" {value:.2f} ", va='center', 
             ha='left' if value > 0 else 'right', color='black', fontweight='bold')

plt.tight_layout()
plt.savefig("tornado_prcc.png")
print("\n¡Análisis completado! Gráfico guardado como 'tornado_prcc.png'.")
plt.show()
