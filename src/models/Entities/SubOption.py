class SubOption():
    def __init__(self, id_subOpcion, id_pregunta, text_subOpcion) -> None:
        self.id_pregunta = id_pregunta
        self.id_subOpcion = id_subOpcion
        self.text_subOpcion = text_subOpcion

    def get_id(self):
        return str(self.id_pregunta)