import csv
import tkinter as tk
from tkinter import messagebox, simpledialog
import archivos

def registrar_reserva(pelicula_actual, asiento, nombre, cedula):
    archivos.guardar_en_csv(pelicula_actual, asiento, nombre, cedula, "Reserva", 0.0)


#Función recursiva
def leer_historial(lista_filas, iteracion, reservas):
    #Caso base
    if iteracion == len(lista_filas):
        return reservas

    fila = lista_filas[iteracion]

    if fila:
        clave = f"{fila[0]}_{fila[1]}_{fila[5]}" 
        accion = fila[4]
        if accion == "Reserva":
            reservas[clave] = fila
            
        else:
            # Si se realiza la venta/cancela
            reservas.pop(clave, None)
            
    #Recursión
    return leer_historial(lista_filas, iteracion + 1, reservas)


def buscar_reserva():
    cedula_buscar = simpledialog.askstring("Buscar Reserva", "Registre el número de cédula")
    if not cedula_buscar: 
        return

    reservas_finales = {}

    try:
        with open("historial_ventas.csv", "r", encoding="utf-8") as hv:
            filas = csv.reader(hv, delimiter=";")
            next(filas, None)

            historial_ventas = list(filas)

            reservas_finales = leer_historial(historial_ventas, 0, {})

    except FileNotFoundError:
        messagebox.showerror("Error", "No se ha encontrado historial_ventas.csv.")
        return

    resultados = []
    
    #Recorrer reservas actuales
    for reserva in reservas_finales.values():
        numero_cedula = reserva[7]
        
        if numero_cedula == cedula_buscar:
            reserva_información = f"Nombre: {reserva[6]} ({reserva[0]}). {reserva[1]}/{reserva[2]}/{reserva[3]}/{reserva[5]}"
            resultados.append(reserva_información)

    if resultados:
        resultados_información = ""
        
        for linea in resultados:
            resultados_información += linea + "\n"  
        messagebox.showinfo("Reserva(s)", resultados_información)
        
    else:
        messagebox.showinfo("No existen reservas activas", "Sin información.")
        
import csv

def obtener_cedula_reserva(pelicula_actual, asiento_reservado):
    ruta_historial = "historial_ventas.csv"
    id_pelicula_actual = str(pelicula_actual.get("id", "-"))
    
    cedula_reserva = None

    try:
        with open(ruta_historial, "r", encoding = "utf-8") as rh:
            historial_ventas = csv.reader(rh, delimiter = ";")
            next(historial_ventas, None)

            for fila in historial_ventas:
                if not fila: 
                    continue

                id = str(fila[1])
                accion = fila[4]
                asiento = fila[5]
                numero_cedula = fila[7]

                if id == id_pelicula_actual and asiento == asiento_reservado:
                    if accion == "Reserva":
                        cedula_reserva = numero_cedula

                    elif accion in ["Venta", "Cancelado"]:
                        cedula_reserva = None
                        
        return cedula_reserva

    except FileNotFoundError:
        return None