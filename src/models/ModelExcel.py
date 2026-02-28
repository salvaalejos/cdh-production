import xlsxwriter as xw
import io
from flask import make_response
from .ModelUser import ModelUser
from .ModelForm import ModelForm
from .ModelQuestion import ModelQuestion
from .ModelOption import ModelOption
from .ModelEncuestado import ModelEncuestado
from .ModelAnswer import ModelAnswer

class ModelExcel():
    @classmethod
    def byForm(self, db, id):
        encuestas_realizadas = ModelEncuestado.byForm(db, id)
        if encuestas_realizadas is None:
            return None

        nombre_encuesta = ModelForm.showByID(db, id)
        preguntas = ModelQuestion.showQuestionsByForm(db, id)

        # ====== OPTIMIZACIÓN EXTREMA DE MEMORIA ======
        cursor = db.connection.cursor()
        
        # 1. Traer SOLO las respuestas de esta encuesta (no toda la BD)
        cursor.execute("SELECT * FROM respuestas WHERE id_encuestado IN (SELECT id_encuestado FROM encuestados WHERE id_encuesta = %s)", (id,))
        respuestas_raw = cursor.fetchall()
        
        # 2. Agrupar respuestas por encuestado en un Diccionario (Busca en 0.001 segundos)
        respuestas_dict = {}
        for r in respuestas_raw:
            id_enc = r[2] # id_encuestado
            if id_enc not in respuestas_dict:
                respuestas_dict[id_enc] = []
            respuestas_dict[id_enc].append(r)
            
        # 3. Traer todos los nombres de usuarios en una sola consulta
        cursor.execute("SELECT id_user, name FROM users")
        usuarios_dict = {row[0]: row[1] for row in cursor.fetchall()}
        
        cursor.close()
        # =============================================

        output = io.BytesIO()
        libro = xw.Workbook(output)
        hoja = libro.add_worksheet('Encuestas')

        # Formatos
        merge_format = libro.add_format({'align': 'center', 'valign': 'vcenter', 'border': 1})
        header_format = libro.add_format({'bold': True, 'border': 1, 'align': 'center', 'valign': 'vcenter', 'bg_color': '#CA6121', 'font_color': 'white'})
        subopciones_format = libro.add_format({'bold': True, 'border': 1, 'align': 'center', 'valign': 'vcenter', 'bg_color': '#5D8A9F', 'font_color': 'white'})
        preguntas_format = libro.add_format({'bold': True, 'border': 1, 'align': 'center', 'valign': 'vcenter', 'bg_color': '#254C72', 'font_color': 'white'})
        total_format = libro.add_format({'bold': True, 'border': 1, 'align': 'center', 'bg_color': '#717175', 'font_color': 'white'})
        percent_format = libro.add_format({'num_format': '0.00%', 'border': 1, 'align': 'center'})

        # Escribir encabezados
        hoja.merge_range('A1:A3', 'Encuestador', preguntas_format)
        hoja.merge_range('B1:B3', 'Encuesta', preguntas_format)
        hoja.merge_range('C1:C3', 'Edad', preguntas_format)
        hoja.merge_range('D1:G1', 'Escolaridad', preguntas_format)
        hoja.merge_range('D2:D3', 'Sin estudios', header_format)
        hoja.merge_range('E2:E3', 'Basico', header_format)
        hoja.merge_range('F2:F3', 'Licenciatura', header_format)
        hoja.merge_range('G2:G3', 'Posgrado', header_format)
        hoja.merge_range('H1:I1', 'Ubicación', preguntas_format)
        hoja.merge_range('H2:H3', 'Latitud', header_format)
        hoja.merge_range('I2:I3', 'Longitud', header_format)
        hoja.merge_range('J1:K1', 'Género', preguntas_format)
        hoja.merge_range('J2:J3', 'Hombre', header_format)
        hoja.merge_range('K2:K3', 'Mujer', header_format)

        current_col = 11
        opciones_por_pregunta = {}

        for pregunta in preguntas:
            id_pregunta = pregunta[0]
            txt_pregunta = pregunta[2]
            tipo_pregunta = pregunta[3]

            if tipo_pregunta != 1:
                opciones = ModelOption.showOptionsByQuestion(db, id_pregunta)
                subopciones = ModelOption.showSubOptionsByQuestion(db, id_pregunta)
                col_inicio = current_col

                if subopciones and len(subopciones) > 0:
                    total_cols = len(opciones) * len(subopciones)
                    hoja.merge_range(0, current_col, 0, current_col + total_cols - 1, txt_pregunta, preguntas_format)
                    for opcion in opciones:
                        hoja.merge_range(1, current_col, 1, current_col + len(subopciones) - 1, opcion[2], header_format)
                        for subopcion in subopciones:
                            hoja.write(2, current_col, subopcion[2], subopciones_format)
                            current_col += 1
                else:
                    hoja.merge_range(0, current_col, 0, current_col + len(opciones) - 1, txt_pregunta, preguntas_format)
                    for opcion in opciones:
                        hoja.write(1, current_col, opcion[2], header_format)
                        hoja.write(2, current_col, '', header_format)
                        current_col += 1

                opciones_por_pregunta[id_pregunta] = {
                    'texto': txt_pregunta,
                    'tipo': tipo_pregunta,
                    'opciones': opciones,
                    'subopciones': subopciones,
                    'col_inicio': col_inicio,
                    'col_fin': current_col - 1
                }
            else:
                opciones_por_pregunta[id_pregunta] = {
                    'texto': txt_pregunta,
                    'tipo': 1,
                    'columna': current_col
                }
                hoja.merge_range(0, current_col, 2, current_col, txt_pregunta, header_format)
                current_col += 1

        for row_idx, encuesta in enumerate(encuestas_realizadas, start=3):
            id_encuestado = encuesta[0]
            id_encuestador = encuesta[1]
            # Sacamos el nombre del diccionario en vez de hacer consulta
            nombre_encuestador = usuarios_dict.get(id_encuestador, "Desconocido")
            edad = encuesta[3]
            genero = encuesta[4]
            escolaridad = encuesta[5]
            sin_estudios = 1 if escolaridad == "Sin Estudios" else 0
            basica = 1 if escolaridad == "Basico" else 0
            licenciatura = 1 if escolaridad == "Licenciatura" else 0
            posgrado = 1 if escolaridad == "Posgrado" else 0
            latitud = encuesta[6]
            longitud = encuesta[7]
            hombre = 1 if genero == 'Hombre' else 0
            mujer = 1 if genero == 'Mujer' else 0

            hoja.write(row_idx, 0, nombre_encuestador)
            hoja.write(row_idx, 1, nombre_encuesta[0] if isinstance(nombre_encuesta, tuple) else nombre_encuesta)
            hoja.write(row_idx, 2, edad)
            hoja.write(row_idx, 3, sin_estudios)
            hoja.write(row_idx, 4, basica)
            hoja.write(row_idx, 5, licenciatura)
            hoja.write(row_idx, 6, posgrado)
            hoja.write(row_idx, 7, latitud)
            hoja.write(row_idx, 8, longitud)
            hoja.write(row_idx, 9, hombre)
            hoja.write(row_idx, 10, mujer)

            # Sacamos SOLO las respuestas de esta persona del diccionario (búsqueda ultrarrápida)
            respuestas_encuestado = respuestas_dict.get(id_encuestado, [])

            for pregunta in preguntas:
                id_pregunta = pregunta[0]
                tipo_pregunta = pregunta[3]
                pregunta_data = opciones_por_pregunta[id_pregunta]

                if tipo_pregunta == 1:
                    respuesta_texto = ''
                    for respuesta in respuestas_encuestado:
                        if respuesta[1] == id_pregunta:
                            respuesta_texto = respuesta[3]
                            break
                    hoja.write(row_idx, pregunta_data['columna'], respuesta_texto)
                else:
                    respuestas_pregunta = [r for r in respuestas_encuestado if r[1] == id_pregunta]

                    if pregunta_data['subopciones'] and len(pregunta_data['subopciones']) > 0:
                        for opcion_idx, opcion in enumerate(pregunta_data['opciones']):
                            for sub_idx, subopcion in enumerate(pregunta_data['subopciones']):
                                col = pregunta_data['col_inicio'] + (opcion_idx * len(pregunta_data['subopciones'])) + sub_idx
                                seleccionada = 0
                                for respuesta in respuestas_pregunta:
                                    if respuesta[4] == opcion[0] and respuesta[5] == subopcion[0]:
                                        seleccionada = 1
                                        break
                                hoja.write(row_idx, col, seleccionada)
                    else:
                        for opcion_idx, opcion in enumerate(pregunta_data['opciones']):
                            col = pregunta_data['col_inicio'] + opcion_idx
                            seleccionada = 0
                            for respuesta in respuestas_pregunta:
                                if respuesta[4] == opcion[0]:
                                    seleccionada = 1
                                    break
                            hoja.write(row_idx, col, seleccionada)

        total_row = len(encuestas_realizadas) + 3
        percent_row = total_row + 1

        hoja.write(total_row, 0, 'TOTALES', total_format)
        hoja.write(percent_row, 0, 'PORCENTAJE', total_format)
        hoja.write(total_row, 1, len(encuestas_realizadas), total_format)
        hoja.write(total_row, 3, f'=SUM(D4:D{total_row})', total_format)
        hoja.write(total_row, 4, f'=SUM(E4:E{total_row})', total_format)
        hoja.write(total_row, 5, f'=SUM(F4:F{total_row})', total_format)
        hoja.write(total_row, 6, f'=SUM(G4:G{total_row})', total_format)
        hoja.write(total_row, 9, f'=SUM(J4:J{total_row})', total_format)
        hoja.write(total_row, 10, f'=SUM(K4:K{total_row})', total_format)
        hoja.write(percent_row, 1, '100%', percent_format)
        hoja.write(percent_row, 3, f'=D{total_row + 1}/COUNT(D4:D{total_row})', percent_format)
        hoja.write(percent_row, 4, f'=E{total_row + 1}/COUNT(E4:E{total_row})', percent_format)
        hoja.write(percent_row, 5, f'=F{total_row + 1}/COUNT(F4:F{total_row})', percent_format)
        hoja.write(percent_row, 6, f'=G{total_row + 1}/COUNT(G4:G{total_row})', percent_format)
        hoja.write(percent_row, 9, f'=J{total_row + 1}/COUNT(J4:J{total_row})', percent_format)
        hoja.write(percent_row, 10, f'=K{total_row + 1}/COUNT(K4:K{total_row})', percent_format)

        for pregunta in preguntas:
            id_pregunta = pregunta[0]
            tipo_pregunta = pregunta[3]
            pregunta_data = opciones_por_pregunta[id_pregunta]

            if tipo_pregunta == 1:
                continue

            col_ini = pregunta_data['col_inicio']
            col_fin = pregunta_data['col_fin']
            for col in range(col_ini, col_fin + 1):
                col_name = xw.utility.xl_col_to_name(col)
                hoja.write_formula(total_row, col, f'=SUM({col_name}4:{col_name}{total_row})', total_format)
                hoja.write_formula(percent_row, col, f'={col_name}{total_row + 1}/COUNT({col_name}4:{col_name}{total_row})', percent_format)

        libro.close()
        output.seek(0)
        response = make_response(output.getvalue())
        response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        response.headers['Content-Disposition'] = f'attachment; filename={nombre_encuesta[0] if isinstance(nombre_encuesta, tuple) else nombre_encuesta}.xlsx'
        return response
