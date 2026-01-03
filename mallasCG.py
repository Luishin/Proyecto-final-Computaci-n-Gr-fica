import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# --- 1. Lógica Matemática (Algoritmo de Tiempo de Escape) ---
def calcular_iteraciones(c, max_iter):
    """
    Determina si un punto 'c' pertenece al conjunto de Mandelbrot.
    Retorna el número de iteraciones antes de escapar o max_iter.
    """
    z = 0 + 0j
    for n in range(max_iter):
        if abs(z) > 2:
            return n
        z = z*z + c
    return max_iter

# --- 2. Generación de Geometría (Mallado) ---
def generar_malla_mandelbrot(res_x=100, res_y=100, max_iter=50):
    """
    Genera vértices y caras 3D basados en el conjunto de Mandelbrot.
    """
    # Definición del plano complejo
    x_min, x_max = -2.0, 1.0
    y_min, y_max = -1.5, 1.5
    
    # Creación de grillas
    x = np.linspace(x_min, x_max, res_x)
    y = np.linspace(y_min, y_max, res_y)
    xx, yy = np.meshgrid(x, y)
    c = xx + 1j * yy
    
    # Cálculo vectorial (Optimización con NumPy)
    vectorized_calc = np.vectorize(calcular_iteraciones)
    altura_z = vectorized_calc(c, max_iter)
    
    # Normalización de alturas para estética 3D
    altura_z[altura_z == max_iter] = 0.0
    if np.max(altura_z) > 0:
        altura_z = altura_z / np.max(altura_z)
    
    # FASE 1: Vértices (x, y, z)
    vertices_grid = np.stack((xx, yy, altura_z), axis=-1)
    vertices = vertices_grid.reshape(-1, 3)
    
    # FASE 2: Caras (Triangulación de la grilla)
    lista_de_indices = []
    for j in range(res_y - 1):
        for i in range(res_x - 1):
            # Índices de los 4 vecinos
            v0 = (j * res_x) + i
            v1 = (j * res_x) + (i + 1)
            v2 = ((j + 1) * res_x) + i
            v3 = ((j + 1) * res_x) + (i + 1)
            
            # Dos triángulos por celda
            lista_de_indices.append([v0, v1, v2])
            lista_de_indices.append([v1, v3, v2])

    faces = np.array(lista_de_indices)
    return vertices, faces

# --- 3. Funcionalidad Extra: Exportar a OBJ ---
def guardar_obj(vertices, faces, nombre_archivo="mandelbrot_terrain.obj"):
    """Guarda la malla en formato estándar .obj"""
    with open(nombre_archivo, 'w') as f:
        f.write(f"# Malla generada por Proyecto Fractales - Luis Angel Zarate\n")
        for v in vertices:
            f.write(f"v {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}\n")
        for face in faces:
            # OBJ usa índices base-1, Python usa base-0
            f.write(f"f {face[0]+1} {face[1]+1} {face[2]+1}\n")
    print(f"Archivo guardado exitosamente: {nombre_archivo}")

# --- EJECUCIÓN PRINCIPAL ---
if __name__ == "__main__":
    print("Iniciando cálculo de fractales...")
    
    # 1. Generar Malla (Puedes aumentar res_x/res_y si tu PC lo aguanta)
    v, f = generar_malla_mandelbrot(res_x=150, res_y=150, max_iter=40)
    print(f"Malla generada: {len(v)} vértices, {len(f)} caras.")

    # 2. Guardar archivo (¡Valor agregado para tu proyecto!)
    guardar_obj(v, f)

    # 3. Visualizar
    print("Renderizando vista previa...")
    x = v[:, 0]
    y = v[:, 1]
    z = v[:, 2]

    fig = plt.figure(figsize=(12, 8))
    ax = fig.add_subplot(111, projection='3d')
    
    # Plot con mapa de colores 'magma' o 'inferno' para aspecto volcánico
    surf = ax.plot_trisurf(x, y, z, triangles=f, cmap='magma', edgecolor='none', alpha=0.9)
    
    ax.set_title("Topografía Fractal: Conjunto de Mandelbrot")
    ax.set_xlabel("Reales")
    ax.set_ylabel("Imaginarios")
    ax.set_zlabel("Iteraciones (Normalizado)")
    
    # Barra de color
    fig.colorbar(surf, ax=ax, shrink=0.5, aspect=5)
    
    plt.show()