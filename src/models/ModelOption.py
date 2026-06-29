from .Entities.Option import Option

class ModelOption():
    @classmethod #Agrega una nueva opción de respuesta a la tabla 'opciones' en la base de datos.
    def addOption(self, db, opcion):
        
        # Args:
            # db (objeto): Objeto de conexión a la base de datos.
            # opcion (objeto): Objeto de opción que contiene los datos de la opción a agregar.
            # Exception: Si ocurre algún error durante la ejecución de la consulta.
        try:
            cursor = db.connection.cursor()
            query = f"INSERT INTO opciones (id_pregunta, text_opcion, imagen) VALUES ({opcion.id_pregunta},'{opcion.text_opcion}','{opcion.imagen}')"
            cursor.execute(query)
            db.connection.commit()
            
        except Exception as ex:
            raise Exception(ex)

    @classmethod  # Agrega una nueva opción de respuesta a la tabla 'opciones' en la base de datos.
    def addSubOption(self, db, subOption):

        try:
            cursor = db.connection.cursor()
            query = f"INSERT INTO subopciones (id_pregunta, text_subopcion) VALUES ({subOption.id_pregunta}, '{subOption.text_subOpcion}')"
            cursor.execute(query)
            db.connection.commit()

        except Exception as ex:
            raise Exception(ex)
    
    @classmethod
    def showOptions(self, db):
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM opciones"
            cursor.execute(query)
            resultado=cursor.fetchall()
            return resultado if resultado else False
        except Exception as ex:
            raise Exception(ex)

    @classmethod
    def showSubOptions(self, db):
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM subopciones"
            cursor.execute(query)
            resultado = cursor.fetchall()
            return resultado if resultado else False
        except Exception as ex:
            raise Exception(ex)
    
    @classmethod
    def showOptionsByForm(self, db, idForm):
        try:
            cursor = db.connection.cursor()
            query = f"""SELECT ROW_NUMBER() OVER () AS num_temporal, opciones.* FROM 
                        opciones INNER JOIN preguntas ON opciones.id_pregunta = preguntas.id_pregunta
                        WHERE preguntas.id_encuesta = '{idForm}';"""
            cursor.execute(query)
            resultado=cursor.fetchall()
            return resultado if resultado else False
        except Exception as ex:
            raise Exception(ex)
    
    @classmethod
    def showOptionsByQuestion(self, db, id_pregunta):
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM opciones WHERE id_pregunta = {id_pregunta}"
            cursor.execute(query)
            resultado=cursor.fetchall()
            return resultado if resultado else []
        except Exception as ex:
            raise Exception(ex)

    @classmethod
    def showSubOptionsByQuestion(self, db, id_pregunta):
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM subopciones WHERE id_pregunta = {id_pregunta}"
            cursor.execute(query)
            resultado = cursor.fetchall()
            return resultado if resultado else []
        except Exception as ex:
            raise Exception(ex)


    @classmethod
    def deleteOption(self,db,id):
        try:
            cursor = db.connection.cursor()
            delete = f"""DELETE FROM opciones WHERE id_opcion = {id}"""
            cursor.execute(delete)
            db.connection.commit()
            
        except Exception as ex:
            raise Exception(ex)

    @classmethod
    def deleteSubOptionsByQuestion(cls, db, id_pregunta):
        try:
            cursor = db.connection.cursor()
            delete = """DELETE FROM subopciones WHERE id_pregunta = %s"""
            cursor.execute(delete, (id_pregunta,))
            db.connection.commit()
        except Exception as ex:
            raise Exception(ex)


