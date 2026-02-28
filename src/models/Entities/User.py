from werkzeug.security import check_password_hash, generate_password_hash
from flask_login import UserMixin

# # # Contraseña de ejemplo
# password = 'admin'
#
# # # Generar hash de la contraseña
# hashed_password = generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)
#
# # hash_puro = hashed_password.split('$')[-1]
#
#
# # print(f"Contraseña pura hasheada: {hash_puro}")
# print(f"Contraseña hasheada: {hashed_password}")

class User(UserMixin):
    def __init__ (self, id_user, user_type, username, password, name="", inef="", inet="", birthday="") -> None:
        self.id_user = id_user
        self.username = username
        self.password = password
        self.name = name
        self.user_type = user_type
        self.inef = inef
        self.inet = inet
        self.birthday = birthday
    
    @classmethod    
    def checkPassword(self, hashed_password, password):
        return check_password_hash(hashed_password, password)
    
    def get_id(self):
        return str(self.id_user)