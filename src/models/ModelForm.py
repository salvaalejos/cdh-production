from .Entities.Form import Form
class ModelForm():
    @classmethod # Retorna el ID de una encuesta específica desde la base de datos.
    def returnID(self, db, encuesta):
        #Retorna:
            #str o None: ID de la encuesta si se encuentra, None si no se encuentra.
        try:
            cursor = db.connection.cursor()
            query = f"SELECT id_encuesta FROM encuestas WHERE titulo = '{encuesta.titulo}' AND hora_creacion = '{encuesta.hora_creacion}'"
            cursor.execute(query)
            id = cursor.fetchone()
            return id[0]
            
        except Exception as ex:
            raise Exception(ex)
    
    @classmethod # Crea una nueva encuesta en la base de datos.
    def createForm(cls, db, encuesta):
        #Returns:
            #bool: True si la encuesta se creó correctamente, False si no.
        try:
            cursor = db.connection.cursor()

            query = """INSERT INTO encuestas 
                    (titulo, descripcion, fecha_creacion, hora_creacion, ubicacion, status) 
                    VALUES (%s, %s, %s, %s, %s, %s)"""

            values = (encuesta.titulo, encuesta.descripcion, encuesta.fecha_creacion, encuesta.hora_creacion, 
                    encuesta.ubicacion, encuesta.status)

            cursor.execute(query, values)
            db.connection.commit()

            confirmar_query = "SELECT * FROM encuestas WHERE titulo = %s AND hora_creacion = %s"
            confirmar_values = (encuesta.titulo, encuesta.hora_creacion)

            cursor.execute(confirmar_query, confirmar_values)
            resultado_confirmar = cursor.fetchone()

            if resultado_confirmar:
                return True
            else:
                return False

        except Exception as ex:
            raise Exception(ex)

    @classmethod #Obtiene todas las encuestas almacenadas en la base de datos.
    def showForms(self, db):
            #Returns:
            #list: Lista de todas las encuestas almacenadas en la base de datos.
        try:
            cursor = db.connection.cursor()
            query = "SELECT * FROM encuestas"
            cursor.execute(query)
            encuestas = cursor.fetchall()
            return encuestas
            
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod
    def showFormsByPage(cls, db, page, per_page):
        try:
            offset = (page - 1) * per_page
            cursor = db.connection.cursor()
            query = "SELECT * FROM encuestas LIMIT %s OFFSET %s"
            cursor.execute(query, (per_page, offset))
            encuestas = cursor.fetchall()
            return encuestas
        except Exception as ex:
            raise Exception(ex)

    @classmethod
    def countForms(cls, db):
        try:
            cursor = db.connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM encuestas")
            total = cursor.fetchone()[0]
            return total
        except Exception as ex:
            raise Exception(ex)

    
    @classmethod #Obtiene todas las encuestas activas almacenadas en la base de datos
    def showFormsActives(self, db):
        #Returns:
            #list: Lista de todas las encuestas activas almacenadas en la base de datos.
        try:
            cursor = db.connection.cursor()
            query = "SELECT * FROM encuestas WHERE status = '1'"
            cursor.execute(query)
            encuestas = cursor.fetchall()
            return encuestas
            
        except Exception as ex:
            raise Exception(ex)
    
    @classmethod #Obtiene los detalles de una encuesta específica por su ID desde la base de datos.
    def showFormsByID(self, db, id, id_asignacion, id_usuario):
        #Returns:
            #list or bool: Una lista con los detalles de la encuesta si se encuentra, False si no se encuentra.
        try:
            cursor = db.connection.cursor()
            query = f"SELECT id_encuesta, titulo, descripcion, status FROM encuestas WHERE id_encuesta = {id}"
            cursor.execute(query)
            encuestas = cursor.fetchone()
            if encuestas != None:
                pasar = [id_asignacion, encuestas[0], encuestas[1], encuestas[2], encuestas[3], id_usuario]
                return pasar
                
            else:
                return False
            
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod #Obtiene los detalles de una encuesta específica por su ID desde la base de datos.
    def showFormByID(self, db, id):
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM encuestas WHERE id_encuesta = {id}"
            cursor.execute(query)
            encuestas = cursor.fetchone()
            if encuestas != None:
                return encuestas
                
            else:
                return False
            
        except Exception as ex:
            raise Exception(ex)
    
    @classmethod #Obtiene los detalles de una encuesta específica por su ID desde la base de datos.
    def showByID(self, db, id):
        #Returns:
            #list or bool: Una lista con los detalles de la encuesta si se encuentra, False si no se encuentra.
        try:
            cursor = db.connection.cursor()
            query = f"SELECT titulo FROM encuestas WHERE id_encuesta = {id}"
            cursor.execute(query)
            nombre_encuesta = cursor.fetchone()
            if nombre_encuesta != None:
                pasar = nombre_encuesta[0]
                return pasar
            else:
                return False
            
        except Exception as ex:
            raise Exception(ex)
    
    @classmethod #Obtiene el ID más alto de la tabla 'encuestas' en la base de datos.
    def lastID(self, db):
            #Returns:
            #int: El ID más alto (último ID) de la tabla 'encuestas', o 0 si no hay registros.
        try:
            cursor = db.connection.cursor()
            query = "SELECT MAX(id_encuesta) FROM encuestas"
            cursor.execute(query)
            last_id = cursor.fetchone()
            return last_id[0] if last_id else 0
            
        except Exception as ex:
            raise Exception(ex)

    @classmethod
    def editForm(cls, db, id, encuesta):
        try:
            cursor = db.connection.cursor()

            # Ejecuta cada UPDATE por separado
            query_encuesta = """
                UPDATE encuestas
                SET titulo = %s, descripcion = %s, status = %s
                WHERE id_encuesta = %s
            """
            cursor.execute(query_encuesta, (encuesta.titulo, encuesta.descripcion, encuesta.status, id))

            query_asignaciones = """
                UPDATE asignaciones
                SET status = %s
                WHERE id_encuesta = %s
            """
            cursor.execute(query_asignaciones, (encuesta.status, id))

            db.connection.commit()

            # Confirmar que se hizo el cambio
            confirmar = """
                SELECT * FROM encuestas
                WHERE titulo = %s AND descripcion = %s AND id_encuesta = %s
            """
            cursor.execute(confirmar, (encuesta.titulo, encuesta.descripcion, id))
            resultado_cambio = cursor.fetchone()
            return True if resultado_cambio else None

        except Exception as ex:
            raise Exception(ex)

    @classmethod
    def filterForms(cls, db, titulo, fecha_inicio, fecha_fin, page, per_page):
        try:
            cursor = db.connection.cursor()
            offset = (page - 1) * per_page
            query = "SELECT * FROM encuestas WHERE 1=1"
            params = []

            if titulo:
                query += " AND titulo LIKE %s"
                params.append(f"%{titulo}%")

            if fecha_inicio:
                query += " AND fecha_creacion >= %s"
                params.append(fecha_inicio)

            if fecha_fin:
                query += " AND fecha_creacion <= %s"
                params.append(fecha_fin)

            query += " ORDER BY fecha_creacion DESC LIMIT %s OFFSET %s"
            params.extend([per_page, offset])

            cursor.execute(query, tuple(params))
            encuestas = cursor.fetchall()
            return encuestas

        except Exception as ex:
            raise Exception(ex)
    @classmethod
    def countFilteredForms(cls, db, titulo, fecha_inicio, fecha_fin):
        try:
            cursor = db.connection.cursor()
            query = "SELECT COUNT(*) FROM encuestas WHERE 1=1"
            params = []

            if titulo:
                query += " AND titulo LIKE %s"
                params.append(f"%{titulo}%")

            if fecha_inicio:
                query += " AND fecha_creacion >= %s"
                params.append(fecha_inicio)

            if fecha_fin:
                query += " AND fecha_creacion <= %s"
                params.append(fecha_fin)

            cursor.execute(query, tuple(params))
            total = cursor.fetchone()[0]
            return total

        except Exception as ex:
            raise Exception(ex)


    @classmethod
    def delete_form(cls, db, id):
        try:
            cursor = db.connection.cursor()
            sql = "DELETE FROM encuestas WHERE id_encuesta = %s"
            cursor.execute(sql, (id,))
            db.connection.commit()
        except Exception as ex:
            raise Exception(ex)
