class Question():
    def __init__ (self, id_pregunta, id_encuesta, txt_pregunta, id_tipo_pregunta) -> None:
        self.id_pregunta = id_pregunta
        self.id_encuesta = id_encuesta
        self.txt_pregunta = txt_pregunta
        self.id_tipo_pregunta = id_tipo_pregunta
    
    def get_id(self):
        return str(self.id_pregunta)