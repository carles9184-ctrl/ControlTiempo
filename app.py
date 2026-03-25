import customtkinter as ctk
import tkinter as tk
from datetime import datetime, timedelta
import csv
import os
import subprocess
import platform

# ============================
# CONFIGURACIÓN DE INTERFAZ
# ============================
ctk.set_appearance_mode("system")   # "light", "dark", or "system"
ctk.set_default_color_theme("blue") # puedes usar: "blue", "green", "dark-blue"

# ============================
# VARIABLES
# ============================
inicio = None
tiempo_total = timedelta()
pausado = False
momento_pausa = None

# ============================
# FORMATEAR TIEMPO
# ============================
def formatear_tiempo(td):
    total_segundos = int(td.total_seconds())
    horas = total_segundos // 3600
    minutos = (total_segundos % 3600) // 60
    segundos = total_segundos % 60
    return f"{horas:02d}:{minutos:02d}:{segundos:02d}"

# ============================
# GUARDAR REGISTRO
# ============================
def guardar_registro(inicio, fin, duracion):
    archivo = "registro.csv"
    escribir_encabezado = not os.path.exists(archivo)

    with open(archivo, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        
        if escribir_encabezado:
            writer.writerow(["Fecha", "Inicio", "Fin", "Duración"])

        writer.writerow([
            inicio.strftime("%Y-%m-%d"),
            inicio.strftime("%H:%M:%S"),
            fin.strftime("%H:%M:%S"),
            formatear_tiempo(duracion)
        ])

# ============================
# CRONÓMETRO EN VIVO
# ============================
def actualizar_cronometro():
    if inicio is not None and not pausado:
        tiempo_actual = tiempo_total + (datetime.now() - inicio)
        estado_label.configure(text=f"⏳ Trabajando: {formatear_tiempo(tiempo_actual)}")
    app.after(1000, actualizar_cronometro)

# ============================
# BOTONES LÓGICOS
# ============================
def iniciar():
    global inicio
    if inicio is None:
        inicio = datetime.now()
        estado_label.configure(text="⏳ Trabajando...")
    else:
        estado_label.configure(text="Ya está iniciado.")

def pausar():
    global pausado, momento_pausa
    if inicio is not None and not pausado:
        pausado = True
        momento_pausa = datetime.now()
        estado_label.configure(text="⏸️ Pausado")

def reanudar():
    global pausado, inicio, momento_pausa
    if pausado:
        pausa_duracion = datetime.now() - momento_pausa
        inicio = inicio + pausa_duracion
        pausado = False
        estado_label.configure(text="▶️ Reanudado")

def toggle_pausa():
    if pausado:
        reanudar()
        boton_pausa.configure(text="Pausa")
    else:
        pausar()
        boton_pausa.configure(text="Reanudar")

def parar():
    global inicio, tiempo_total, pausado
    if inicio is not None:
        pausado = False
        fin = datetime.now()
        duracion_sesion = fin - inicio
        tiempo_total += duracion_sesion

        guardar_registro(inicio, fin, duracion_sesion)

        inicio = None
        estado_label.configure(text=f"🟢 Total acumulado: {formatear_tiempo(tiempo_total)}")
        boton_pausa.configure(text="Pausa")

def resetear():
    global inicio, tiempo_total, pausado
    inicio = None
    tiempo_total = timedelta()
    pausado = False
    estado_label.configure(text="🔄 Reiniciado (00:00:00)")
    boton_pausa.configure(text="Pausa")

# ============================
# ESTADÍSTICAS
# ============================
def cargar_registros():
    archivo = "registro.csv"
    registros = []
    
    if not os.path.exists(archivo):
        return registros
    
    with open(archivo, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for fila in reader:
            fecha = datetime.strptime(fila["Fecha"], "%Y-%m-%d")
            h, m, s = map(int, fila["Duración"].split(":"))
            duracion_td = timedelta(hours=h, minutes=m, seconds=s)
            registros.append((fecha, duracion_td))
    
    return registros

def calcular_estadisticas():
    registros = cargar_registros()
    if not registros:
        return timedelta(), timedelta(), timedelta()

    hoy = datetime.now().date()
    semana = hoy.isocalendar()[1]
    mes = hoy.month
    año = hoy.year

    total_hoy = timedelta()
    total_semana = timedelta()
    total_mes = timedelta()

    for fecha, duracion in registros:
        if fecha.date() == hoy:
            total_hoy += duracion
        if fecha.isocalendar()[1] == semana and fecha.year == año:
            total_semana += duracion
        if fecha.month == mes and fecha.year == año:
            total_mes += duracion

    return total_hoy, total_semana, total_mes

def mostrar_estadisticas():
    total_hoy, total_semana, total_mes = calcular_estadisticas()

    stats = ctk.CTkToplevel(app)
    stats.title("📊 Estadísticas")
    stats.geometry("350x250")

    ctk.CTkLabel(stats, text="📊 Estadísticas", font=("Arial", 18)).pack(pady=10)
    ctk.CTkLabel(stats, text=f"Hoy: {formatear_tiempo(total_hoy)}", font=("Arial", 14)).pack(pady=5)
    ctk.CTkLabel(stats, text=f"Semana: {formatear_tiempo(total_semana)}", font=("Arial", 14)).pack(pady=5)
    ctk.CTkLabel(stats, text=f"Mes: {formatear_tiempo(total_mes)}", font=("Arial", 14)).pack(pady=5)

# ============================
# ABRIR CSV
# ============================
def abrir_registro():
    archivo = "registro.csv"
    if not os.path.exists(archivo):
        estado_label.configure(text="⚠️ No existe registro.csv aún")
        return

    try:
        if platform.system() == "Windows":
            os.startfile(archivo)
        elif platform.system() == "Darwin":
            subprocess.call(["open", archivo])
        else:
            subprocess.call(["xdg-open", archivo])

        estado_label.configure(text="📂 Registro abierto")
    except Exception as e:
        estado_label.configure(text=f"Error: {e}")

# ============================
# INTERFAZ MODERNA CON EMOJIS
# ============================
app = ctk.CTk()
app.title("Control de Tiempo - Moderno")
app.geometry("420x450")

titulo = ctk.CTkLabel(app, text="⏱️ Control de Tiempo", font=("Arial", 22))
titulo.pack(pady=15)

contenedor_botones = ctk.CTkFrame(app, fg_color="transparent")
contenedor_botones.pack(pady=10)

# ---------------------------------
# FILA 1: Iniciar - Pausa - Parar
# ---------------------------------
fila1 = ctk.CTkFrame(contenedor_botones, fg_color="transparent")
fila1.pack(pady=10)

boton_inicio = ctk.CTkButton(
    fila1, text="▶️", width=90, height=60, font=("Arial", 32),
    command=iniciar
)
boton_inicio.grid(row=0, column=0, padx=12)

boton_pausa = ctk.CTkButton(
    fila1, text="⏸️", width=90, height=60, font=("Arial", 32),
    command=toggle_pausa
)
boton_pausa.grid(row=0, column=1, padx=12)

boton_paro = ctk.CTkButton(
    fila1, text="⏹️", width=90, height=60, font=("Arial", 32),
    command=parar
)
boton_paro.grid(row=0, column=2, padx=12)

# ---------------------------------
# FILA 2: Reset - Estadísticas - Abrir Archivo
# ---------------------------------
fila2 = ctk.CTkFrame(contenedor_botones, fg_color="transparent")
fila2.pack(pady=10)

boton_reset = ctk.CTkButton(
    fila2, text="🔄", width=90, height=60, font=("Arial", 32),
    command=resetear
)
boton_reset.grid(row=0, column=0, padx=12)

boton_stats = ctk.CTkButton(
    fila2, text="📊", width=90, height=60, font=("Arial", 32),
    command=mostrar_estadisticas
)
boton_stats.grid(row=0, column=1, padx=12)

boton_abrir = ctk.CTkButton(
    fila2, text="📂", width=90, height=60, font=("Arial", 32),
    command=abrir_registro
)
boton_abrir.grid(row=0, column=2, padx=12)

estado_label = ctk.CTkLabel(app, text="Listo", font=("Arial", 16))
estado_label.pack(pady=20)

actualizar_cronometro()
app.mainloop()