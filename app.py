from flask import Flask, request, redirect, render_template
import json
import os

app = Flask(__name__)

# Nombre del archivo JSON para persistencia
ARCHIVO_TAREAS = 'tareas.json'

# Almacenamiento de tareas (en memoria)
tareas = []
siguiente_id = 1

# Funciones para persistencia
def cargar_tareas():
    """Carga las tareas desde el archivo JSON"""
    global tareas, siguiente_id
    if os.path.exists(ARCHIVO_TAREAS):
        try:
            with open(ARCHIVO_TAREAS, 'r', encoding='utf-8') as f:
                datos = json.load(f)
                tareas = datos.get('tareas', [])
                siguiente_id = datos.get('siguiente_id', 1)
        except (json.JSONDecodeError, IOError):
            # Si hay error al leer, empezar con lista vacía
            tareas = []
            siguiente_id = 1
    else:
        tareas = []
        siguiente_id = 1

def guardar_tareas():
    """Guarda las tareas en el archivo JSON"""
    datos = {
        'tareas': tareas,
        'siguiente_id': siguiente_id
    }
    try:
        with open(ARCHIVO_TAREAS, 'w', encoding='utf-8') as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
    except IOError:
        # Si hay error al escribir, continuar sin guardar
        pass

# Funciones para gestionar tareas
def agregar_tarea(texto):
    global siguiente_id
    tareas.append({'id': siguiente_id, 'texto': texto, 'hecho': False})
    siguiente_id += 1
    guardar_tareas()

def completar_tarea(id):
    for tarea in tareas:
        if tarea['id'] == id:
            tarea['hecho'] = True
            break
    guardar_tareas()

# Cargar tareas al iniciar la aplicación
cargar_tareas()

# Rutas
@app.route('/')
def index():
    # Ordenar tareas: incompletas primero, luego completadas
    tareas_ordenadas = sorted(tareas, key=lambda t: t['hecho'])
    return render_template('index.html', tareas=tareas_ordenadas)

@app.route('/agregar', methods=['POST'])
def agregar():
    texto_tarea = request.form.get('texto_tarea')
    if texto_tarea:
        agregar_tarea(texto_tarea)
    return redirect('/')

@app.route('/completar/<int:id>')
def completar(id):
    completar_tarea(id)
    return redirect('/')

@app.route('/about')
def about():
    return render_template('about.html')

if __name__ == '__main__':
    app.run(debug=True)
