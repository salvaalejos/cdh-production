class Encuestado():
    def __init__ (self, id_encuestado, id_encuestador, id_encuesta, edad, genero, escolaridad, latitud, longitud, imagen, audio) -> None:
        self.id_encuestado = id_encuestado
        self.id_encuesta = id_encuesta
        self.id_encuestador = id_encuestador
        self.edad = edad
        self.genero = genero
        self.escolaridad = escolaridad
        self.latitud = latitud
        self.longitud = longitud
        self.imagen = imagen
        self.audio = audio
