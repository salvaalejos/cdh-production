class Option():
    def __init__ (self, id_opcion, id_pregunta, text_opcion, imagen) -> None:
        self.id_pregunta = id_pregunta
        self.id_opcion = id_opcion
        self.text_opcion = text_opcion
        self.imagen = imagen
    
    def get_id(self):
        return str(self.id_pregunta)