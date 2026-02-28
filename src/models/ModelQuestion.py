from .Entities.Question import Question

class ModelQuestion(): 
    @classmethod#Agrega una nueva pregunta a la tabla 'preguntas' en la base de datos.
    def addQuestion(self, db, pregunta):
        #Returns:
            # int: El ID de la pregunta recién insertada.
        try:
            cursor = db.connection.cursor()
            query = f"INSERT INTO preguntas (id_encuesta, txt_pregunta, id_tipo_pregunta) VALUES ({pregunta.id_encuesta},'{pregunta.txt_pregunta}',{pregunta.id_tipo_pregunta})"
            cursor.execute(query)
            db.connection.commit()
            last_insert_id = cursor.lastrowid
            return last_insert_id
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod
    def returnCantQuestions(self, db):
        
        try:
            cursor = db.connection.cursor()
            query = "SELECT MAX(id_pregunta) FROM preguntas"
            cursor.execute(query)
            last_id = cursor.fetchone()
            return last_id[0] if last_id else 0
        
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod
    def showQuestionsByForm(self, db, id):
        
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM preguntas WHERE id_encuesta = {id}"
            cursor.execute(query)
            preguntas = cursor.fetchall()
            return preguntas if preguntas else False
        
        except Exception as ex:
            raise Exception(ex)
    
    @classmethod
    def deleteQuestion(self,db,id):
        try:
            cursor = db.connection.cursor()
            delete = f"""DELETE FROM preguntas WHERE id_pregunta = {id}"""
            cursor.execute(delete)
            db.connection.commit()
            
        except Exception as ex:
            raise Exception(ex)