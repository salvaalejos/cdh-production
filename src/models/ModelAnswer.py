
class ModelAnswer(): 
        
    @classmethod
    def showAnswers(self, db, id):
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM respuestas WHERE id_encuestado = {id}"
            cursor.execute(query)
            respuestas = cursor.fetchall()
            return respuestas if respuestas else False
        
        except Exception as ex:
            raise Exception(ex)
    
    @classmethod
    def showAllAnswers(self, db):
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM respuestas"
            cursor.execute(query)
            respuestas = cursor.fetchall()
            return respuestas if respuestas else False
        
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod
    def deleteAnswer(self,db,id):
        try:
            cursor = db.connection.cursor()
            delete = f"""DELETE FROM respuestas WHERE id_respuesta = '{id}'"""
            cursor.execute(delete)
            db.connection.commit()
            
        except Exception as ex:
            raise Exception(ex)