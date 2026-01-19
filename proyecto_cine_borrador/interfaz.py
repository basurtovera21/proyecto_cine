import tkinter as tk
from tkinter import messagebox, simpledialog
import csv
import os
import archivos
import reservas
import ventas
import sonidos

filas = 10
columnas = 10
letra_fila = ['A','B','C','D','E','F','G','H','I','J']
sala = []
pelicula_actual = {}
accion_actual = "Sin selección"

vista_usuario = ""

COLOR_FONDO = "#FFFFFF"
COLOR_BOTON = "#E0E0E0"
COLOR_TEXTO = "#000000"
COLOR_LIBERADO = "#F0F0F0"
COLOR_VENDIDO = "#000000"
COLOR_RESERVADO = "#808080"


def inicializar_sala():
    global sala
    sala = archivos.cargar_matriz_sala(pelicula_actual, filas, columnas)


def registrar_datos_cliente(titulo):
    ventana = tk.Toplevel()
    ventana.title(titulo)
    ventana.geometry("300x180")
    ventana.resizable(False, False)
    ventana.grab_set()

    resultado = {"nombre": None, "cedula": None}

    tk.Label(ventana, text = "Nombre completo").pack(pady = (10, 0))
    entry_nombre = tk.Entry(ventana, width = 30)
    entry_nombre.pack(pady = 5)
    tk.Label(ventana, text = "Número de cédula").pack(pady = (10, 0))
    entry_cedula = tk.Entry(ventana, width = 30)
    entry_cedula.pack(pady = 5)

    def registrar():
        nombre = entry_nombre.get().strip()
        numero_cedula = entry_cedula.get().strip()

        if not nombre or not numero_cedula:
            messagebox.showerror("Error", "Registre los campos requeridos.")
            return

        #Validación nombre
        if len(nombre) > 50:
            messagebox.showerror("Error", "El número de caracteres ha sido excedido (50).")
            return
            
        #Validación cédula
        if not numero_cedula.isdigit():
            messagebox.showerror("Error", "Caracter en número de cédula no permitido.")
            return
        
        #Validación para csv
        if ";" in nombre or ";" in numero_cedula:
            messagebox.showerror("Error", "Caracter no permitido.")
            return

        #Validación cédula
        if len(numero_cedula) != 10:
            messagebox.showerror("Error", "Número no válido de caracteres en número de cédula.")
            return

        resultado["nombre"] = nombre
        resultado["cedula"] = numero_cedula
        ventana.destroy()

    def cancelar():
        ventana.destroy()

    frame_botones = tk.Frame(ventana)
    frame_botones.pack(pady = 15)
    tk.Button(frame_botones, text = "Registrar", width = 10, command = registrar).pack(side = "left", padx = 5)
    tk.Button(frame_botones, text = "Cancelar", width = 10, command = cancelar).pack(side = "left", padx = 5)

    ventana.wait_window()

    if resultado["nombre"] and resultado["cedula"]:
        return resultado["nombre"], resultado["cedula"]
    
    else:
        return None
    
    
def clic_en_asiento(fila_numero, columna_numero):
    global sala

    estado_asiento = sala[fila_numero][columna_numero]
    ubicacion_asiento = f"{letra_fila[fila_numero]}-{columna_numero + 1}"
    
    titulo = pelicula_actual.get('titulo', 'No definido')
    hora = pelicula_actual.get('hora', '  :  ')
    tarifa = pelicula_actual.get('tarifa', 0.0)
    id = pelicula_actual.get('id', '-')

    #Vender
    if accion_actual == "Vender entrada.":
        permitir_venta = False

        if estado_asiento == "[L]":
            permitir_venta = True
            
        elif estado_asiento == "[R]":
            
            #Empleado
            if vista_usuario == "EMPLEADO": 
                if messagebox.askyesno("Asiento reservado", f"El asiento {ubicacion_asiento} se encuentra reservado.\n¿Procesar la venta?"):
                    permitir_venta = True
            
            #Cliente
            elif vista_usuario == "CLIENTE":
                if messagebox.askyesno("Confirmación de pago", f"El asiento {ubicacion_asiento} se encuentra reservado.\n¿Es el titular y desea realizar el pago?"):
                    
                    cedula_reserva = simpledialog.askstring("Confirmación de pago", "Número de cédula")
                    
                    if cedula_reserva:
                        validar_reserva = reservas.obtener_cedula_reserva(pelicula_actual, ubicacion_asiento)
                        
                        if validar_reserva and validar_reserva.strip() == cedula_reserva.strip():
                            messagebox.showinfo("La información es válida", "Redirección al pago.")
                            permitir_venta = True
                            
                        else:
                            messagebox.showerror("La información no es válida", "El registro no coincide con la reserva seleccionada.\nNo puede realizar esta compra.")
                            return
                    else:
                        return #Cancelación

        if permitir_venta:
            datos_registro = registrar_datos_cliente(f"Registro de información ({ubicacion_asiento})")
            
            if not datos_registro:
                return #Si se cierra la ventana

            nombre_completo, numero_cedula = datos_registro

            if vista_usuario == "CLIENTE":
                titulo_confirmacion = "Registro de pago"
                mensaje_confirmacion = (f"Resumen:\n" f"Función: {titulo}\n" f"Sala: {id}\n" f"Asiento: {ubicacion_asiento}\n" f"Valor a pagar: ${tarifa}\n\n" f"¿Procesar la compra?")
                
            else: #Empleado
                titulo_confirmacion = "Confirmar venta"
                mensaje_confirmacion = (f"Confirmar transacción:\n" f"Nombre completo: {nombre_completo}\n" f"Función: {titulo}\n" f"Sala: {id}\n" f"Asiento: {ubicacion_asiento}\n" f"Monto a cobrar: ${tarifa}\n\n" f"¿Procesar la venta?")

            if messagebox.askokcancel(titulo_confirmacion, mensaje_confirmacion):
                #Actualizar csv
                sala[fila_numero][columna_numero] = "[V]"
                ventas.registrar_venta(pelicula_actual, ubicacion_asiento, nombre_completo, numero_cedula)
                archivos.guardar_matriz_sala(pelicula_actual, sala)
                
                #Actualizar visual
                dibujar_sala()
                
                # 3. Ticket
                recibo = (f"Recibo de compra\n\n" f"Número de cédula: {numero_cedula}\n" f"Titular: {nombre_completo}\n" f"Función: {titulo}\n" f"Sala: {id}\n" f"Hora: {hora}\n" f"Asiento: {ubicacion_asiento}\n")        
                messagebox.showinfo("Recibo de compra", recibo)
        
        else:
            if estado_asiento == "[V]":
                messagebox.showwarning("No disponible", "El asiento ya ha sido vendido.")


    elif accion_actual == "Reservar asiento.":
        if estado_asiento == "[L]":
            datos_registro = registrar_datos_cliente(f"Registro de información ({ubicacion_asiento})")
            if not datos_registro:
                return

            nombre_completo, numero_cedula = datos_registro
            
            confirmacion_reserva = (f"{id} - {titulo} ({hora})\n" f"¿Reservar el asiento {ubicacion_asiento}?" )
            if messagebox.askokcancel("Confirmar Reserva", confirmacion_reserva):
                sala[fila_numero][columna_numero] = "[R]"
                reservas.registrar_reserva(pelicula_actual, ubicacion_asiento, nombre_completo, numero_cedula)
                archivos.guardar_matriz_sala(pelicula_actual, sala)
                dibujar_sala()
                
                confirmacion_reserva = (f"Reserva confirmada\n\n" f"Titular: {nombre_completo}\n" f"Función: {titulo}\n" f"Sala: {id}\n" f"Hora: {hora}\n" f"Asiento: {ubicacion_asiento}\n" f"Para procesar el pago, seleccione el asiento nuevamente y confirme su identidad.")
                messagebox.showinfo("Reserva confirmada", confirmacion_reserva)
        else:
            messagebox.showwarning("Error", "El asiento no está disponible.")


    elif accion_actual == "Cancelar/liberar.":
        
        #Verificación
        if vista_usuario != "EMPLEADO":
            messagebox.showerror("Error", "La función está restringida al personal.")
            return

        if estado_asiento != "[L]":
            if messagebox.askyesno("Liberar asiento", f"¿Está seguro de liberar el asiento {ubicacion_asiento}?"):
                
                #Contraseña para liberar
                contrasena_admin = "12345678"
                confirmacion_liberar = simpledialog.askstring("Procesar liberación", "Registre la contraseña", show='*')

                # Validación
                if confirmacion_liberar == contrasena_admin:
                    sala[fila_numero][columna_numero] = "[L]"
                    ventas.procesar_cancelacion(pelicula_actual, ubicacion_asiento, "", "")
                    archivos.guardar_matriz_sala(pelicula_actual, sala)
                    dibujar_sala()
                    messagebox.showinfo("Confirmación", "El asiento ha sido liberado.")
                
                elif confirmacion_liberar is None:
                    return #Si se cierra la ventana
                else:
                    messagebox.showerror("Error", "La contraseña no es correcta. La acción ha sido denegada.")
                    
        else:
            messagebox.showinfo("Información", "El asiento ya está libre.")

def cambiar_modo(nuevo_modo):
    global accion_actual
    accion_actual = nuevo_modo
    lbl_accion_configuracion.config(text = f"{nuevo_modo}")


def dibujar_sala():
    #Limpiar
    for elemento in contenedor_asientos.winfo_children():
        elemento.destroy()

    asientos_libres = 0
    total_asientos = filas * columnas

    for columna in range(columnas):
        tk.Label(contenedor_asientos, text = str(columna + 1), font = ("Calibri", 10, "bold"), bg = COLOR_FONDO).grid(row = 0, column = columna + 1, pady = 5)

    for fila in range(filas):
        tk.Label(contenedor_asientos, text = letra_fila[fila], font = ("Calibri", 10, "bold"), bg = COLOR_FONDO).grid(row = fila + 1, column = 0, padx = 10)

        for columna in range(columnas):
            estado = sala[fila][columna]
            
            if estado == "[L]":
                asientos_libres += 1
            color_boton = COLOR_LIBERADO
            color_texto = "black"
            
            if estado == "[V]":
                color_boton = COLOR_VENDIDO
                color_texto = "white"
                
            elif estado == "[R]":
                color_boton = COLOR_RESERVADO
                color_texto = "white"

            btn = tk.Button(contenedor_asientos, text = estado, bg = color_boton, fg = color_texto, width = 4, height = 2, command = lambda f = fila, c = columna: clic_en_asiento(f, c))
            btn.grid(row = fila + 1, column = columna + 1, padx = 2, pady = 2)

    #Actualizar conteo
    texto_contador = f"Asientos disponibles: {asientos_libres}/{total_asientos}"
    
    if asientos_libres == 0:
        lbl_contador_configuracion.config(text = "La sala ha alcanzado la capacidad total.", fg = "red")
        
    elif asientos_libres < 10:
        lbl_contador_configuracion.config(text = f"La sala está por alcanzar su capacidad total ({texto_contador})", fg = "orange")
        
    else:
        lbl_contador_configuracion.config(text=texto_contador, fg = "blue")
        

def accion_reiniciar_sala():
    if messagebox.askyesno("Reiniciar estado de sala", "¿Está seguro de reiniciar el estado de la sala (el historial de ventas no se actualizará)."):
        if messagebox.askyesno("Confirmación", "¿Realmente desea reiniciar los valores de la sala?"):
            
            if archivos.reiniciar_sala_txt(pelicula_actual):
                inicializar_sala()
                dibujar_sala()
                messagebox.showinfo("Confirmación", "La sala ha sido reiniciada correctamente.")
            else:
                messagebox.showerror("Error", "No se ha podido reiniciar el estado de la sala.")
                
                
def ir_a_pantalla_principal(pelicula_seleccionada): 
    global pelicula_actual, contenedor_asientos, lbl_accion_configuracion, lbl_contador_configuracion 
    
    pelicula_actual = pelicula_seleccionada
    
    for elemento in principal.winfo_children(): 
        elemento.destroy()
   
    # Encabezado
    encabezado = tk.Frame(principal, bg = COLOR_FONDO, pady = 10)
    encabezado.pack(fill = "x")
    
    if vista_usuario == "EMPLEADO":
        titulo_vista = "Interfaz empleado"
    else:
        titulo_vista = "Interfaz cliente"
    tk.Label(encabezado, text = f"S. CINE - {titulo_vista}", font = ("Calibri", 10), bg = "#DDD").pack(fill = "x")
    
    tk.Label(encabezado, text = f"Función: {pelicula_actual['titulo']}", font = ("Calibri", 16, "bold"), bg = COLOR_FONDO).pack()
    tk.Label(encabezado, text = f"Tarifa: ${pelicula_actual.get('tarifa',0)} | Hora: {pelicula_actual.get('hora','  :  ')}", font = ("Calibri", 11), bg = COLOR_FONDO).pack()
    
    lbl_contador_configuracion = tk.Label(encabezado, text = "Disponibilidad de sala", font = ("Calibri", 12, "bold"), fg = "blue", bg = COLOR_FONDO)
    lbl_contador_configuracion.pack(pady = 2)

    tk.Button(encabezado, text = "Cambiar selección", command = pantalla_funciones).pack(pady = 5) 

    zona_central = tk.Frame(principal, bg = COLOR_FONDO)
    zona_central.pack(expand = True, fill = "both", padx = 20)

    menu_izquierdo = tk.Frame(zona_central, bg = COLOR_FONDO)
    menu_izquierdo.pack(side = "left", fill = "y", padx = 20)
    
    if vista_usuario == "EMPLEADO":
        tk.Button(menu_izquierdo, text = "1. Vender entrada (V)", width = 22, bg = COLOR_BOTON, command = lambda: cambiar_modo("Vender entrada.")).pack(pady = 5, anchor = "w", fill = "x")
        tk.Button(menu_izquierdo, text = "2. Reservar asiento (R)", width = 22, bg = COLOR_BOTON, command = lambda: cambiar_modo("Reservar asiento.")).pack(pady = 5, anchor = "w", fill = "x")
        tk.Button(menu_izquierdo, text = "3. Cancelar/liberar (L)", width = 22, bg = COLOR_BOTON, command = lambda: cambiar_modo("Cancelar/liberar.")).pack(pady = 5, anchor = "w", fill = "x")
        tk.Frame(menu_izquierdo, height = 10, bg = COLOR_FONDO).pack()
        tk.Button(menu_izquierdo, text = "4. Buscar reserva", width = 22, bg="#D6EAF8", command = reservas.buscar_reserva).pack(pady = 5, anchor = "w", fill = "x")
        tk.Button(menu_izquierdo, text = "5. Ver historial de ventas", width = 22, bg  ="#F9E79F", command = archivos.mostrar_reporte_csv).pack(pady = 5, anchor = "w", fill = "x")
        tk.Button(menu_izquierdo, text = "6. Reiniciar sala", width = 22, bg = "#E6B0AA", fg = "black", command = accion_reiniciar_sala).pack(pady = 5, anchor = "w", fill = "x")
        tk.Button(menu_izquierdo, text = "7. Salir (volver a inicio)", width = 22, bg = "black", fg = "white", command=pantalla_inicio).pack(pady = 20, anchor = "w", fill = "x")
        
    else:
        tk.Button(menu_izquierdo, text = "1. Comprar entrada (V)", width = 22, bg = "#ABEBC6", command = lambda: cambiar_modo("Vender entrada.")).pack(pady = 5, anchor = "w", fill = "x")
        tk.Button(menu_izquierdo, text = "2. Reservar asiento (R)", width = 22, bg = COLOR_BOTON, command = lambda: cambiar_modo("Reservar asiento.")).pack(pady = 5, anchor = "w", fill = "x")
        tk.Button(menu_izquierdo, text = "3. Salir (volver al inicio)", width = 22, bg = "black", fg = "white", command = pantalla_inicio).pack(pady = 20, anchor = "w", fill = "x")

    contenedor_asientos = tk.Frame(zona_central, bg = COLOR_FONDO)
    contenedor_asientos.pack(side="right", expand = True)

    lbl_accion_configuracion = tk.Label(principal, text = "Seleccione una opción del menú.", font = ("Calibri", 11, "bold"), bg = "#DDD")
    lbl_accion_configuracion.pack(fill="x", side = "bottom")

    inicializar_sala()
    dibujar_sala()


def pantalla_funciones():
    #Limpiar
    for elemento in principal.winfo_children():
        elemento.destroy()
        
    listado_funciones = archivos.cargar_funciones()
    
    frame_header = tk.Frame(principal, bg = COLOR_FONDO)
    frame_header.pack(fill = "x", pady = 10)
    tk.Label(frame_header, text = "Funciones habilitadas", font = ("Calibri", 16, "bold"), bg = COLOR_FONDO).pack()

    if not listado_funciones:
        tk.Label(principal, text = "No se encontraron funciones (.json)", fg = "red", bg = COLOR_FONDO).pack(pady = 20)
        tk.Button(principal, text = "Salir/volver", command = pantalla_inicio, bg = "black", fg = "white").pack(pady = 20)
        return

    contenedor_funciones = tk.Frame(principal, bg = COLOR_FONDO)
    contenedor_funciones.pack(fill = "both", expand = True, padx = 20)

    vista_desplazable = tk.Canvas(contenedor_funciones, bg = COLOR_FONDO, highlightthickness = 0)
    barra_desplazamiento = tk.Scrollbar(contenedor_funciones, orient = "vertical", command = vista_desplazable.yview)
    
    frame_botones = tk.Frame(vista_desplazable, bg = COLOR_FONDO)

    ventana_funciones = vista_desplazable.create_window((0, 0), window = frame_botones, anchor = "nw")

    #Configuración; asi contenido de funciones no entra en vista.
    frame_botones.bind("<Configure>",lambda e: vista_desplazable.configure(scrollregion = vista_desplazable.bbox("all"))
    )

    #Configuración; redimensionar ventana.
    def ajustar_ancho(event):
        vista_desplazable.itemconfig(ventana_funciones, width = event.width)

    vista_desplazable.bind("<Configure>", ajustar_ancho)
    vista_desplazable.configure(yscrollcommand = barra_desplazamiento.set)

    barra_desplazamiento.pack(side = "right", fill = "y")
    vista_desplazable.pack(side = "left", fill = "both", expand = True)

    #Botones funciones.
    for funcion in listado_funciones:
        texto_btn = f"{funcion['titulo']}\nHora: {funcion.get('hora','--')} - Tarifa: ${funcion.get('tarifa', 0)}"
        
        btn_funcion = tk.Button(frame_botones, text = texto_btn, font = ("Calibri", 11), width = 50, height = 3, bg = COLOR_BOTON, command = lambda p = funcion: ir_a_pantalla_principal(p))
        btn_funcion.pack(pady = 10) 


    def controlar_desplazamiento_mouse(event):
        vista_desplazable.yview_scroll(int(-1 * (event.delta/120)), "units")
    
    vista_desplazable.bind_all("<MouseWheel>", controlar_desplazamiento_mouse)

    barra_inferior = tk.Frame(principal, bg = COLOR_FONDO, pady = 10)
    barra_inferior.pack(fill = "x")
    
    tk.Button(barra_inferior, text = "Volver (cambiar usuario)", command = pantalla_inicio, bg = "#555", fg = "white", width = 20).pack()


def pantalla_inicio():
    # Limpiar
    for elemento in principal.winfo_children():
        elemento.destroy()

    tk.Label(principal, text = "BIENVENIDO A S. CINE", font = ("Calibri", 24, "bold"), bg = COLOR_FONDO).pack(pady = (80, 40))
    tk.Label(principal, text = "Tipo de interfaz", font = ("Calibri", 12), bg = COLOR_FONDO).pack(pady = 10)

    def definir_interfaz(modo):
        global vista_usuario
        vista_usuario = modo
        pantalla_funciones()

    btn_empleado = tk.Button(principal, text = "Interfaz de empleado\n(control total)", font = ("Calibri", 12, "bold"), width = 30, height = 3, bg = "#AED6F1", command = lambda: definir_interfaz("EMPLEADO"))
    btn_empleado.pack(pady = 10)

    btn_cliente = tk.Button(principal, text = "Interfaz de cliente\n(comprar/reservar)", font = ("Calibri", 12), width = 30, height = 3, bg = "#ABEBC6", command = lambda: definir_interfaz("CLIENTE"))
    btn_cliente.pack(pady=10)
    
    tk.Button(principal, text = "Cerrar sistema", command = principal.quit, bg = "black", fg = "white").pack(pady = 50)


def iniciar_app():
    global principal
    principal = tk.Tk()
    principal.title("S. CINE")
    principal.geometry("950x650")
    principal.configure(bg = COLOR_FONDO)
    pantalla_inicio()
    principal.mainloop()