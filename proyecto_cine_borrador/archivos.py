import csv
import json
import os
import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
from datetime import datetime #Fechas automáticas

COLOR_FONDO = "#FFFFFF"
COLOR_TEXTO = "#000000"

SALAS_CREADAS = "salas_creadas"

def cargar_funciones(): 
    try:
        with open('proyecto_cine_borrador/funciones.json', 'r', encoding = 'utf-8') as f: 
            funciones = json.load(f) 
            return funciones
            
    except FileNotFoundError:
        print("No se ha encontrado funciones.json")
        return []
        
    except json.JSONDecodeError:
        print("Error de sintaxis y/o formato en funciones.json")
        return []


def guardar_en_csv(pelicula_actual, asiento, nombre_completo, numero_cedula, accion, tarifa):
    historial_ventas = "historial_ventas.csv"

    #Fecha actual
    fecha_actual = datetime.now().strftime("%d/%m/%Y")
    
    id = pelicula_actual.get("id", "-")
    titulo = pelicula_actual.get("titulo", "No especificado.")
    hora = pelicula_actual.get("hora", "  :  ")
    
    if accion == "Cancelado":
        tarifa_final = -float(tarifa)
        
    else:
        tarifa_final = tarifa

    historial_existe = False
    try:
        with open(historial_ventas, "r", encoding = "utf-8") as hv:
            historial_existe = True
            
    except FileNotFoundError:
        historial_existe = False

    try:
        with open(historial_ventas, "a", newline = "", encoding = "utf-8") as hv:
            guardar = csv.writer(hv, delimiter = ";")

            if not historial_existe:
                guardar.writerow(["Fecha", "ID", "Película", "Hora", "Acción", "Asiento", "Nombre completo", "Número de cédula", "Tarifa"])

            guardar.writerow([fecha_actual, id, titulo, hora, accion, asiento, nombre_completo, numero_cedula, tarifa_final])
            
    except Exception as e:
        messagebox.showerror("Error", f"{e}")


def mostrar_reporte_csv():
    accion_seleccionada = [None] 

    def btn_registro_diario():
        accion_seleccionada[0] = True
        ventana_eleccion.destroy()

    def btn_historico():
        accion_seleccionada[0] = False
        ventana_eleccion.destroy()

    ventana_eleccion = tk.Toplevel()
    ventana_eleccion.title("Historial de ventas")
    ventana_eleccion.geometry("350x180")
    ventana_eleccion.resizable(False, False)
    
    tk.Label(ventana_eleccion, text = "Especifique la información de ventas a visualizar", font = ("Calibri", 11, "bold")).pack(pady = (20, 10))

    btn_diario = tk.Button(ventana_eleccion, text = "Registro diario", command = btn_registro_diario, bg = "#E1E1E1", height = 2)
    btn_diario.pack(pady = 5, fill = "x", padx = 40)

    btn_historial = tk.Button(ventana_eleccion, text = "Histórico", command = btn_historico, bg = "#E1E1E1", height = 2)
    btn_historial.pack(pady = 5, fill = "x", padx = 40)

    ventana_eleccion.wait_window() 

    respuesta = accion_seleccionada[0]

    if respuesta is None:
        return

    registro_diario = respuesta
    
    fecha_actual = datetime.now().strftime("%d/%m/%Y")
    
    if registro_diario:
        titulo_ventana = f"Cierre administrativo ({fecha_actual})" 
    else:
        titulo_ventana = "Histórico de ventas"

    ventana = tk.Toplevel()
    ventana.title(titulo_ventana)
    ventana.geometry("1100x600")
    ventana.configure(bg = COLOR_FONDO)
    
    campos_referencia = ("Fecha", "ID", "Película", "Hora", "Acción", "Asiento", "Nombre completo", "Número de cédula", "Tarifa")
    tabla = ttk.Treeview(ventana, columns = campos_referencia, show = "headings")
    
    tabla.heading("Fecha", text = "Fecha"); tabla.column("Fecha", width = 80, anchor = "center")
    tabla.heading("ID", text = "ID"); tabla.column("ID", width = 50, anchor = "center")
    tabla.heading("Película", text = "Película"); tabla.column("Película", width = 200)
    tabla.heading("Hora", text = "Hora"); tabla.column("Hora", width = 60, anchor = "center")
    tabla.heading("Acción", text = "Acción"); tabla.column("Acción", width = 80, anchor = "center")
    tabla.heading("Asiento", text = "Asiento"); tabla.column("Asiento", width = 60, anchor = "center")
    tabla.heading("Nombre completo", text = "Nombre completo"); tabla.column("Nombre completo", width = 150)
    tabla.heading("Número de cédula", text = "Número de cédula"); tabla.column("Número de cédula", width = 100, anchor = "center")
    tabla.heading("Tarifa", text = "Tarifa"); tabla.column("Tarifa", width = 80, anchor = "e")
    
    scroll = ttk.Scrollbar(ventana, orient = "vertical", command = tabla.yview)
    tabla.configure(yscrollcommand = scroll.set)
    
    scroll.pack(side = "right", fill = "y")
    tabla.pack(fill = "both", expand = True, padx = 10, pady = 10)
    
    total_recaudado = 0.0
    total_por_funcion = {}
    
    try:
        with open("historial_ventas.csv", "r", encoding = "utf-8") as h:
            historial_ventas = csv.reader(h, delimiter = ";")
            next(historial_ventas, None)
            
            for fila in historial_ventas:
                if fila:
                    registro_fecha = fila[0]
                    
                    if registro_diario and registro_fecha != fecha_actual:
                        continue
                    
                    tabla.insert("", "end", values = fila)

                    valor = float(fila[8]) 
                    total_recaudado += valor

                    id_especifico = fila[1]
                    nombre_especifico = fila[2]
                    hora_especifica = fila[3]
                    clave = f"{id_especifico} {nombre_especifico} ({hora_especifica})"

                    if clave in total_por_funcion:
                        total_por_funcion[clave] += valor
                    else:
                        total_por_funcion[clave] = valor
                    
    except FileNotFoundError:
        messagebox.showinfo("Información", "No existen registros de información.")
        ventana.destroy()
        return
    
    except Exception as e:
        messagebox.showerror("Error", f"Error al leer archivo: {e}")
        ventana.destroy()
        return
    
    if registro_diario:
        texto_total = f"Valor recaudado ({fecha_actual}): ${total_recaudado:.2f}"
    else:
        texto_total = f"Valor total recaudado: ${total_recaudado:.2f}"

    tk.Label(ventana, text = texto_total, font = ("Calibri", 11, "bold"), bg = COLOR_FONDO, fg = COLOR_TEXTO).pack(fill = "x", pady = (10, 5))
    tk.Label(ventana, text = "Valor por función", font = ("Calibri", 10), bg = COLOR_FONDO, fg = COLOR_TEXTO).pack()

    for clave, valor in total_por_funcion.items():
        texto_total_parcial = f"{clave}: ${valor:.2f}"
        tk.Label(ventana, text = texto_total_parcial, font = ("Calibri", 11), bg = COLOR_FONDO, fg = COLOR_TEXTO).pack()

    tk.Button(ventana, text = "Cerrar", command = ventana.destroy, width = 20, bg = "black", fg = "white").pack(pady = 20)


def verificar_carpeta_salas():
    if not os.path.exists(SALAS_CREADAS):
        try:
            os.makedirs(SALAS_CREADAS)
        except OSError as e:
            print(f"Error: {e}")
            

def generar_ruta_sala(pelicula):
    verificar_carpeta_salas() 
    id = pelicula.get("id", "-")
    nombre_txt = f"sala_{id}.txt"
    
    return os.path.join(SALAS_CREADAS, nombre_txt)


def guardar_matriz_sala(funcion, matriz):
    ruta_txt = generar_ruta_sala(funcion)
    try:
        with open(ruta_txt, "w", encoding = "utf-8") as s:
            for fila in matriz:
                linea = ",".join(fila)
                s.write(linea + "\n")

                
    except Exception as e:
        print(f"Error: {e}")


def cargar_matriz_sala(funcion, filas, columnas):
    ruta_txt = generar_ruta_sala(funcion)
    matriz = []
    
    try:
        with open(ruta_txt, "r", encoding = "utf-8") as fila:
            for linea in fila:
                datos_fila = linea.strip().split(",")
                matriz.append(datos_fila)

        if len(matriz) != filas:
            print("Dimensiones no simétricas; se reiniciará la matriz al estado inicial.")
            raise ValueError("Dimensiones no simétricas")
  
        if len(matriz[0]) != columnas:
            print("Dimensiones no simétricas; se reiniciará la matriz al estado inicial.")
            raise ValueError("Dimensiones no simétricas")

        return matriz
        
    except (FileNotFoundError, ValueError, IndexError):
        matriz_inicial = []
        for fila in range(filas):
            fila_nueva = []
            for columna in range(columnas):
                fila_nueva.append("[L]")
            matriz_inicial.append(fila_nueva)
        return matriz_inicial

def reiniciar_sala_txt(funcion):
    ruta_archivo = generar_ruta_sala(funcion)
    if os.path.exists(ruta_archivo):
        try:
            os.remove(ruta_archivo)
            return True
        
        except Exception as e:
            print(f"Error: {e}")
            return False
        
    return True