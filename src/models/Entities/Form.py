
class Form():
    def __init__ (self, id_encuesta, titulo, descripcion, fecha_creacion, hora_creacion, ubicacion, status) -> None:
        self.id_encuesta = id_encuesta
        self.titulo = titulo
        self.descripcion = descripcion
        self.fecha_creacion = fecha_creacion
        self.hora_creacion = hora_creacion
        self.ubicacion = ubicacion
        self.status = status
        
    def get_id(self):
        return str(self.id_encuesta)