from .Entities.Asignacion import Asignacion
class ModelAsignacion():
    
    @classmethod
    def nuevaAsignacion(cls, db, asignacion):
        try:
            # Cursor para la inserción y actualización
            cursor = db.connection.cursor()

            query_insert = """
                INSERT INTO asignaciones (id_encuesta, id_user, cant_mujeres, cant_hombres, status) VALUES
                (%s, %s, %s, %s, 1)
            """
            query_update = """
                UPDATE asignaciones SET status = 0 WHERE id_user = %s AND id_encuesta != %s
            """

            cursor.execute(query_insert, (asignacion.id_encuesta, asignacion.id_user, asignacion.cant_mujeres, asignacion.cant_hombres))
            cursor.execute(query_update, (asignacion.id_user, asignacion.id_encuesta))
            db.connection.commit()
            cursor.close()  # Cerramos el primer cursor

            # Nuevo cursor para la confirmación
            cursor_confirmar = db.connection.cursor()
            query_confirmar = """
                SELECT * FROM asignaciones WHERE id_encuesta = %s AND id_user = %s AND status = 1
            """
            cursor_confirmar.execute(query_confirmar, (asignacion.id_encuesta, asignacion.id_user))
            resultado_confirmar = cursor_confirmar.fetchone()
            cursor_confirmar.close()  # Cerramos el segundo cursor

            return resultado_confirmar is not None

        except Exception as ex:
            db.connection.rollback()  # Revierte cambios en caso de error
            raise Exception(ex)

        
    @classmethod #Obtiene todas las asignaciones de un usuario específico desde la base de datos.
    def showAsignaciones(self, db, id):
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM asignaciones WHERE id_user = '{id}'"
            cursor.execute(query)
            encuestas = cursor.fetchall()
            return encuestas
            
        except Exception as ex:
            raise Exception(ex)
    #Returns:
            #list: Lista de asignaciones del usuario específico.
            
    @classmethod
    def showAsignacionActual(self, db, id):
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM asignaciones WHERE id_user = '{id}' AND status = 1"
            cursor.execute(query)
            encuestas = cursor.fetchone()
            return encuestas
            
        except Exception as ex:
            raise Exception(ex)
    #Returns:
            #Asignacion: Asignación actual del usuario específico.
            
    @classmethod #Obtiene todas las asignaciones de la base de datos.
    def showAllAsignaciones(self, db):
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM asignaciones"
            cursor.execute(query)
            encuestas = cursor.fetchall()
            return encuestas
            
        except Exception as ex:
            raise Exception(ex)
    #Returns:
            #list: Lista de asignaciones.
    
    @classmethod #Elimina una asignación específica de la base de datos.
    def delete_asignation(self,db,id):
        try:
            cursor = db.connection.cursor()
            delete = f"""DELETE FROM asignaciones WHERE id_asignacion = '{id}'"""
            cursor.execute(delete)
            db.connection.commit()
            
        except Exception as ex:
            raise Exception(ex)
    
    @classmethod #Obtiene una asignación específica por su ID desde la base de datos.
        #Returns:
            #dict or bool: Un diccionario con la asignación si se encuentra, False si no se encuentra.

    def getByID(self,db,id): 
        try:
            cursor = db.connection.cursor()
            query = f"""SELECT * FROM asignaciones WHERE id_asignacion = '{id}'"""
            cursor.execute(query)
            asignacion= cursor.fetchone()
            if asignacion != None:
                return asignacion
            else:
                return False
            
        except Exception as ex:
            raise Exception(ex)
    
    @classmethod #Obtiene una asignación específica por su ID desde la base de datos.
        #Returns:
            #dict or bool: Un diccionario con la asignación si se encuentra, False si no se encuentra.

    def getByForm(self,db,id): 
        try:
            cursor = db.connection.cursor()
            query = f"""SELECT * FROM asignaciones WHERE id_encuesta = '{id}'"""
            cursor.execute(query)
            asignacion= cursor.fetchall()
            if asignacion != None:
                return asignacion
            else:
                return False
            
        except Exception as ex:
            raise Exception(ex)
    
    @classmethod #Obtiene una asignación específica por su ID desde la base de datos.
        #Returns:
            #dict or bool: Un diccionario con la asignación si se encuentra, False si no se encuentra.

    def getByUser(self,db,id): 
        try:
            cursor = db.connection.cursor()
            query = f"""SELECT * FROM asignaciones WHERE id_user = '{id}'"""
            cursor.execute(query)
            asignacion= cursor.fetchall()
            if asignacion != None:
                return asignacion
            else:
                return False
            
        except Exception as ex:
            raise Exception(ex)

    @staticmethod
    def getFilteredAsignaciones(db, id_user, by_form, by_status, page, per_page):
        cursor = db.connection.cursor()

        query = """
            SELECT A.id_asignacion, F.id_encuesta, F.titulo, F.descripcion, F.status
            FROM asignaciones A
            JOIN encuestas F ON A.id_encuesta = F.id_encuesta
            WHERE A.id_user = %s
        """
        params = [id_user]

        if by_form:
            query += " AND F.titulo LIKE %s"
            params.append(f"%{by_form}%")
        if by_status is not None:
            query += " AND F.status = %s"
            params.append(by_status)

        offset = (page - 1) * per_page
        query += " LIMIT %s OFFSET %s"
        params.extend([per_page, offset])

        cursor.execute(query, tuple(params))
        return cursor.fetchall()

    @staticmethod
    def countFilteredAsignaciones(db, id_user, by_form, by_status):
        cursor = db.connection.cursor()

        query = """
            SELECT COUNT(*)
            FROM asignaciones A
            JOIN encuestas F ON A.id_encuesta = F.id_encuesta
            WHERE A.id_user = %s
        """
        params = [id_user]

        if by_form:
            query += " AND F.titulo LIKE %s"
            params.append(f"%{by_form}%")
        if by_status is not None:
            query += " AND F.status = %s"
            params.append(by_status)

        cursor.execute(query, tuple(params))
        result = cursor.fetchone()
        return result[0] if result else 0

