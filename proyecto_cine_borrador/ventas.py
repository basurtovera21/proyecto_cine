import archivos


def registrar_venta(pelicula_actual, asiento, nombre_completo, numero_cedula):
    tarifa = pelicula_actual.get("tarifa", 0.0)
    archivos.guardar_en_csv(pelicula_actual, asiento, nombre_completo, numero_cedula, "Venta", tarifa)


def procesar_cancelacion(pelicula_actual, asiento, nombre_completo, numero_cedula):
    tarifa = pelicula_actual.get("tarifa", 0.0)
    archivos.guardar_en_csv(pelicula_actual, asiento, nombre_completo, numero_cedula, "Cancelado", tarifa)