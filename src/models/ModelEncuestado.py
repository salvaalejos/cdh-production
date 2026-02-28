from .Entities.Encuestado import Encuestado

class ModelEncuestado(): 
    @classmethod
    def byForm(self, db, id_encuesta):
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM encuestados WHERE id_encuesta = '{id_encuesta}'"
            cursor.execute(query)
            resultado = cursor.fetchall()
            if resultado:
                return resultado
            else:
                return False
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod
    def byFormPerPage(cls, db, id_encuesta, page, per_page):
        try:
            offset = (page - 1) * per_page
            cursor = db.connection.cursor()
            query = "SELECT * FROM encuestados WHERE id_encuesta = %s LIMIT %s OFFSET %s"
            cursor.execute(query, (id_encuesta, per_page, offset))
            encuestas = cursor.fetchall()
            return encuestas
        except Exception as ex:
            raise Exception(ex)

    @classmethod
    def countByForm(cls, db, id_encuesta):
        try:
            cursor = db.connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM encuestados WHERE id_encuesta = %s", (id_encuesta,))
            total = cursor.fetchone()[0]
            return total
        except Exception as ex:
            raise Exception(ex)

    
    @classmethod
    def byID(self, db, id):
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM encuestados WHERE id_encuestado = '{id}'"
            cursor.execute(query)
            resultado = cursor.fetchone()
            if resultado != None:
                return resultado
            else:
                return False
        except Exception as ex:
            raise Exception(ex)
    
    @classmethod
    def byUser(self, db, id):
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM encuestados WHERE id_encuestador = '{id}'"
            cursor.execute(query)
            resultado = cursor.fetchall()
            if resultado != None:
                return resultado
            else:
                return False
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod
    def byAsignation(self, db, id):
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM encuestados WHERE id_asignacion = '{id}'"
            cursor.execute(query)
            resultado = cursor.fetchall()
            if resultado != None:
                return resultado
            else:
                return False
        except Exception as ex:
            raise Exception(ex)
    
    @classmethod #Elimina una asignación específica de la base de datos.
    def delete_encuestado(self,db,id):
        try:
            cursor = db.connection.cursor()
            delete = f"""DELETE FROM encuestados WHERE id_encuestado = '{id}'"""
            cursor.execute(delete)
            db.connection.commit()
            
        except Exception as ex:
            raise Exception(ex)

    @staticmethod
    def byFormFiltered(db, form_id, by_name, by_age, by_gender, by_schooling, page, per_page):
        cursor = db.connection.cursor()

        # Hacemos que SQL nos regrese exactamente la estructura que tu tabla necesita
        query = """
            SELECT U.name, E.id_encuestado, E.id_encuesta, E.id_encuestador, E.edad, E.genero, E.escolaridad
            FROM encuestados E
            JOIN users U ON E.id_encuestador = U.id_user
            WHERE E.id_encuesta = %s
        """
        params = [form_id]

        if by_name:
            query += " AND U.name LIKE %s"
            params.append(f"%{by_name}%")
        if by_age:
            query += " AND E.edad = %s"
            params.append(by_age)
        if by_gender:
            query += " AND E.genero = %s"
            params.append(by_gender)
        if by_schooling:
            query += " AND E.escolaridad LIKE %s"
            params.append(f"%{by_schooling}%")

        offset = max(0, (page - 1) * per_page)
        query += f" LIMIT {per_page} OFFSET {offset}"

        cursor.execute(query, tuple(params))
        resultados = cursor.fetchall()
        
        cursor.close()  # <-- CLAVE: Liberamos la memoria del driver inmediatamente
        return resultados

    @staticmethod
    def countByFormFiltered(db, form_id, by_name, by_age, by_gender, by_schooling):
        cursor = db.connection.cursor()

        query = """
            SELECT COUNT(*) 
            FROM encuestados E
            JOIN users U ON E.id_encuestador = U.id_user
            WHERE E.id_encuesta = %s
        """
        params = [form_id]

        if by_name:
            query += " AND U.name LIKE %s"
            params.append(f"%{by_name}%")
        if by_age:
            query += " AND E.edad = %s"
            params.append(by_age)
        if by_gender:
            query += " AND E.genero = %s"
            params.append(by_gender)
        if by_schooling:
            query += " AND E.escolaridad LIKE %s"
            params.append(f"%{by_schooling}%")

        cursor.execute(query, tuple(params))
        result = cursor.fetchone()
        return result[0] if result else 0



    @classmethod
    def getCoordenadas(cls, db, id_encuesta):
        cursor = db.connection.cursor()
        # Solo traemos las dos columnas (asumiendo que son latitud y longitud)
        # Cambia los nombres de las columnas por los reales que tengas en tu BD si no son estos
        cursor.execute("SELECT latitud, longitud FROM encuestados WHERE id_encuesta = %s", (id_encuesta,))
        resultado = cursor.fetchall()
        cursor.close()
        return resultado
