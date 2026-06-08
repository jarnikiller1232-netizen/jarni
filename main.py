import os
from datetime import datetime
from flask import Flask, render_template, request

app = Flask(__name__)

opciones_estado = [
    "Guardia", "Exento a litera", "Exento a formacion", "Motivo", 
    "Clinica", "Clinica Gye", "D. domicilio", "Comision", 
    "P. No formar", "Enc. Camara", "Estudio", "Crucero", "Otro"
]

lista_cursos = {
    "3 ALFA": "3_alfa.txt",
    "3 BRAVO": "3_bravo.txt",
    "3 AB": "3_ab.txt",
    "2 ALFA": "2_alfa.txt",
    "2 BRAVO": "2_bravo.txt",
    "1 ALFA": "1_alfa.txt",
    "1 BRAVO": "1_bravo.txt",
    "1 CHARLIE": "1_charlie.txt",
    "1 DELTA": "1_delta.txt",
    "1 ECHO": "1_echo.txt",
    "4 ALFA": "4_alfa.txt",
    "4 BRAVO": "4_bravo.txt",
    "4 AB": "4_ab.txt"
}

def cargar_curso(nombre_archivo):
    if os.path.exists(nombre_archivo):
        with open(nombre_archivo, 'r', encoding='utf-8') as f:
            return [linea.strip() for linea in f if linea.strip()]
    return []

@app.route('/', methods=['GET', 'POST'])
def index():
    datos_cursos = {}
    for nombre, archivo in lista_cursos.items():
        datos_cursos[nombre] = cargar_curso(archivo)
    
    resumen_novedades = {opcion: 0 for opcion in opciones_estado}
    
    fijos = {
        "Reingreso A/T": 1,
        "Becados": 10
    }
    total_fijos = sum(fijos.values())
    
    filas_por_curso = {nombre: len(gm) for nombre, gm in datos_cursos.items()}
    
    novedades_consolidadas = 0
    calculo_base = 0
    mostrar_resultados = False
    archivo_generado = ""
    selecciones = {}

    if request.method == 'POST':
        mostrar_resultados = True
        selecciones = request.form
        detalles_novedades = []

        for nombre_curso, guardiamarinas in datos_cursos.items():
            prefijo = nombre_curso.replace(" ", "_").lower()
            
            for gm in guardiamarinas:
                estado = request.form.get(f"{prefijo}_{gm}")
                if estado and estado != "Fila":
                    resumen_novedades[estado] += 1
                    filas_por_curso[nombre_curso] -= 1
                    novedades_consolidadas += 1
                    detalles_novedades.append(f"{nombre_curso} - {gm}: {estado}")

        total_filas_combinado = sum(filas_por_curso.values())
        
        # Cálculo de control estructurado con la base cuantitativa 301
        calculo_base = 301 - total_fijos - novedades_consolidadas
        
        resumen_novedades = {k: v for k, v in resumen_novedades.items() if v > 0}

        if not os.path.exists("registros"):
            os.makedirs("registros")
            
        fecha_hora_actual = datetime.now()
        timestamp_archivo = fecha_hora_actual.strftime("%Y-%m-%d_%H-%M-%S")
        timestamp_texto = fecha_hora_actual.strftime("%Y-%m-%d %H:%M:%S")
        
        archivo_generado = f"parte_{timestamp_archivo}.txt"
        ruta_archivo = os.path.join("registros", archivo_generado)
        
        contenido_txt = f"--- PARTE NUMÉRICO GENERADO EL {timestamp_texto} ---\n\n"
        
        contenido_txt += "NOVEDADES FIJAS:\n"
        for k, v in fijos.items():
            contenido_txt += f"- {k}: {v}\n"
            
        contenido_txt += "\nLISTADO DE NOVEDADES CONSOLIDADAS:\n"
        if detalles_novedades:
            for detalle in detalles_novedades:
                contenido_txt += f"- {detalle}\n"
        else:
            contenido_txt += "- Sin novedades en los cursos.\n"
            
        contenido_txt += "\n--- TOTALES POR CURSO ---\n"
        for curso, total_fila in filas_por_curso.items():
            contenido_txt += f"Fila {curso}: {total_fila}\n"
            
        contenido_txt += f"\nTOTAL FILA GENERAL: {total_filas_combinado}\n"
        contenido_txt += f"TOTAL NOVEDADES (Fijos + Consolidadas): {total_fijos + novedades_consolidadas}\n"
        contenido_txt += f"CÁLCULO CONTROL: {calculo_base}\n"
        
        with open(ruta_archivo, "w", encoding="utf-8") as f:
            f.write(contenido_txt)

    total_filas_general = sum(filas_por_curso.values())

    return render_template('index.html', 
                           datos_cursos=datos_cursos,
                           opciones_estado=opciones_estado, 
                           resumen=resumen_novedades, 
                           fijos=fijos,
                           total_fijos=total_fijos,
                           filas_por_curso=filas_por_curso,
                           total_filas=total_filas_general,
                           novedades_consolidadas=novedades_consolidadas,
                           calculo_base=calculo_base,
                           mostrar_resultados=mostrar_resultados,
                           selecciones=selecciones,
                           archivo_generado=archivo_generado)

if __name__ == '__main__':
    # host='0.0.0.0' permite conexiones desde cualquier dispositivo en la red local
    # port=5000 es el puerto por donde entrarán (puedes cambiarlo si quieres)
    app.run(host='0.0.0.0', port=5000, debug=True)