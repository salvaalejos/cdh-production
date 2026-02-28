from .Entities.User import User
from werkzeug.security import generate_password_hash

class ModelUser():
    
    @classmethod #Verifica las credenciales de inicio de sesión de un usuario en la base de datos.
    def login(self, db, user):
        #Returns:
            # User or None: Retorna un objeto User si las credenciales son válidas, None si no se encontró el usuario.

        try:
            cursor = db.connection.cursor()
            query = f"SELECT id_user, user_type, username, password, name  FROM users WHERE username = '{user.username}'"
            cursor.execute(query)
            row = cursor.fetchone()
            if row:
                user = User(row[0],row[1],row[2],User.checkPassword(row[3],user.password),row[4])
                return user
            else:
                return None
            
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod #Obtiene los datos de un usuario específico por su ID desde la base de datos.
    def getById(self, db, id_user):
        #Returns:
            #User or None: Retorna un objeto User si se encontró el usuario, None si no se encontró.   
        try:
            cursor = db.connection.cursor()
            query = f"SELECT id_user, user_type, username, name  FROM users WHERE id_user = '{id_user}'"
            cursor.execute(query)
            row = cursor.fetchone()
            if row != None:
                return User(row[0],row[1],row[2],0,row[3])
            else:
                return None
            
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod
    def getAllById(self, db, id_user):
        
        try:
            cursor = db.connection.cursor()
            query = f"SELECT * FROM users WHERE id_user = '{id_user}'"
            cursor.execute(query)
            row = cursor.fetchone()
            if row != None:
                return row
            else:
                return None
            
        except Exception as ex:
            raise Exception(ex)
    
    
    
    @classmethod 
    def getName(self, db, encuestado):
        
        try:
            if encuestado:
                cursor = db.connection.cursor()
                query = f"SELECT id_user, user_type, username, name  FROM users WHERE id_user = '{encuestado[1]}'"
                cursor.execute(query)
                row = cursor.fetchone()
                if row != None:
                    nombre = row[3]
                    pasar = [nombre, encuestado[0], encuestado[1], encuestado[2], encuestado[3],encuestado[4],encuestado[5]]
                    return pasar
                else:
                    return False
            else:
                return False
            
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod #Obtiene los datos de un usuario específico por su ID desde la base de datos.
    def getUser(self, db, id_user):
    #Returns:
            # tuple or None: Retorna una tupla con los datos del usuario si se encontró, None si no se encontró.

        try:
            cursor = db.connection.cursor()
            query = f"SELECT id_user, user_type, username, name  FROM users WHERE id_user = '{id_user}'"
            cursor.execute(query)
            row = cursor.fetchone()
            if row != None:
                return row
            else:
                return None
            
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod #Registra un nuevo usuario en la base de datos.
    def registerUser(self, db, user):
        #Returns:
            #str or bool or None: Retorna el nombre de usuario si ya existe, True si el usuario se registró correctamente, None si hubo algún error.
        try:
            hashed_password = generate_password_hash(user.password, method="pbkdf2:sha256", salt_length=16)
            cursor = db.connection.cursor()
            existe = f"SELECT * FROM users WHERE username = '{user.username}'"
            cursor.execute(existe)
            resultado_existe = cursor.fetchone()
            if resultado_existe:
                return user.username
            else:
                if user.inef != "" and user.inet != "": #Detecta si se subio fotos o no (ya que es opcional)
                    query = f"INSERT INTO users (username, password, name, user_type, inef, inet, fecha_nacimiento) VALUES ('{user.username}', '{hashed_password}', '{user.name}', '{user.user_type}', '{user.inef}', '{user.inet}','{user.birthday}')"
                    cursor.execute(query)
                    db.connection.commit()
                    confirmar = f"SELECT * FROM users WHERE username = '{user.username}'"
                    cursor.execute(confirmar)
                    resultado_confirmar = cursor.fetchone()
                    if resultado_confirmar:
                        return True
                    else:
                        return None
                else:
                    query = f"""INSERT INTO users (id_user, username, password, name, user_type, fecha_nacimiento) 
                                VALUES (NULL, '{user.username}', '{hashed_password}', '{user.name}', '{user.user_type}','{user.birthday}');"""
                    cursor.execute(query)
                    db.connection.commit()
                    confirmar = f"SELECT * FROM users WHERE username = '{user.username}'"
                    cursor.execute(confirmar)
                    resultado_confirmar = cursor.fetchone()
                    if resultado_confirmar:
                        return True
                    else:
                        return None
            
        except Exception as ex:
            raise Exception(ex)
    
    
    @classmethod#   Actualiza los datos de un usuario en la base de datos.
    def uptdateUser(self, db, user, id):
        #Returns:
            #str or bool or None: Retorna el nombre de usuario si ya existe, True si los datos del usuario se actualizaron correctamente, None si hubo algún error.
        try:
            cursor = db.connection.cursor()
            
            existe = f"SELECT * FROM users WHERE username = '{user.username}' AND id_user != {id}"
            cursor.execute(existe)
            resultado_existe = cursor.fetchone()
            if resultado_existe:
                return user.username
            else:
                query_old_user = f"SELECT * FROM users WHERE id_user = '{id}'"
                cursor.execute(query_old_user)
                old_user = cursor.fetchone()
                old_inef = old_user[5]
                old_inet = old_user[6]
                new_birthday = user.birthday.strftime("%Y-%m-%d")
                print(f'Cumpleaños antiguo: {old_user[7]} Cumpleaños nuevo: {new_birthday}')
                new_inef = old_inef.replace(f'{old_user[1]}_{old_user[7]}',f'{user.username}_{new_birthday}') if old_inef else None
                new_inet = old_inet.replace(f'{old_user[1]}_{old_user[7]}',f'{user.username}_{new_birthday}') if old_inet else None


                if user.inef == 0 and user.inet == 0: #Si no se cambiaron los ines
                    if user.password == 0:
                        query = f"""UPDATE users SET name = '{user.name}', username = '{user.username}', user_type = '{user.user_type}', fecha_nacimiento = '{user.birthday}' """
                        if new_inef:
                            query += f", inef = '{new_inef}'"
                        if new_inet:
                            query += f", inet = '{new_inet}'"
                        query += f" WHERE id_user = '{id}'"

                    else:
                        hashed_password = generate_password_hash(user.password, method="pbkdf2:sha256", salt_length=16)
                        query = f"""UPDATE users SET name = '{user.name}',  password = '{hashed_password}', username = '{user.username}', user_type = '{user.user_type}', fecha_nacimiento = '{user.birthday}' """
                        if new_inef:
                            query += f", inef = '{new_inef}'"
                        if new_inet:
                            query += f", inet = '{new_inet}'"
                        query += f" WHERE id_user = '{id}'"
                    cursor.execute(query)
                    db.connection.commit()
                    
                if user.inef != 0 and user.inet != 0: #Si se cambiaron ambos ines
                    if user.password == 0:
                        query = f"""UPDATE users SET name = '{user.name}', username = '{user.username}', user_type = '{user.user_type}', inef = '{user.inef}', inet = '{user.inet}', fecha_nacimiento = '{user.birthday}' WHERE id_user = '{id}'  """
                    else:
                        hashed_password = generate_password_hash(user.password, method="pbkdf2:sha256", salt_length=16)
                        query = f"""UPDATE users SET name = '{user.name}',  password = '{hashed_password}', username = '{user.username}', user_type = '{user.user_type}', inef = '{user.inef}', inet = '{user.inet}', fecha_nacimiento = '{user.birthday}' WHERE id_user = '{id}'  """
                    cursor.execute(query)
                    db.connection.commit()
                    
                if user.inef != 0 and user.inet == 0: #Si se cambio el frente del ine
                    if user.password == 0:
                        query = f"""UPDATE users SET name = '{user.name}', username = '{user.username}', user_type = '{user.user_type}', inef = '{user.inef}', fecha_nacimiento = '{user.birthday}' """
                        if new_inet:
                            query += f", inet = '{new_inet}'"
                        query += f" WHERE id_user = '{id}'"
                    else:
                        hashed_password = generate_password_hash(user.password, method="pbkdf2:sha256", salt_length=16)
                        query = f"""UPDATE users SET name = '{user.name}',  password = '{hashed_password}', username = '{user.username}', user_type = '{user.user_type}', inef = '{user.inef}', fecha_nacimiento = '{user.birthday}' """
                        if new_inet:
                            query += f", inet = '{new_inet}'"
                        query += f" WHERE id_user = '{id}'"
                    cursor.execute(query)
                    db.connection.commit()
                    
                if user.inef == 0 and user.inet != 0: #Si se cambio el reverso del ine
                    if user.password == 0:
                        query = f"""UPDATE users SET name = '{user.name}', username = '{user.username}', user_type = '{user.user_type}', inet = '{user.inet}', fecha_nacimiento = '{user.birthday}' """
                        if new_inef:
                            query += f", inet = '{new_inet}'"
                        query += f" WHERE id_user = '{id}'"
                    else:
                        hashed_password = generate_password_hash(user.password, method="pbkdf2:sha256", salt_length=16)
                        query = f"""UPDATE users SET name = '{user.name}',  password = '{hashed_password}', username = '{user.username}', user_type = '{user.user_type}', inet = '{user.inet}', fecha_nacimiento = '{user.birthday}' WHERE id_user = '{id}'  """
                        if new_inef:
                            query += f", inet = '{new_inet}'"
                        query += f" WHERE id_user = '{id}'"
                    cursor.execute(query)
                    db.connection.commit()
                
                
                
                confirmar = f""" SELECT * FROM users WHERE username = '{user.username}' AND name = '{user.name}' """
                cursor.execute(confirmar)
                resultado_cambio = cursor.fetchone()
                if resultado_cambio:
                    return True
                else:
                    return None
            
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod #Verifica la contraseña del usuario en la base de datos.
    def check_password(self,db,user):
        #Returns:
            #Usuario (objeto): Retorna el objeto Usuario si las credenciales son válidas, None si no se encuentra el usuario o las credenciales son inválidas.
        try:
            cursor = db.connection.cursor()
            usuario = f""" SELECT id_user, user_type, username, password, name FROM users WHERE username = '{user.username}' """
            cursor.execute(usuario)
            row = cursor.fetchone()
            if row != None:
                usuario = User(row[0], row[1], row[2], row[3], row[4])
                return usuario.checkPassword(usuario.password, user.password)
            else:
                return None
        
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod #Verifica la contraseña del usuario en la base de datos.
    def check_passwordByID(self,db,user):
        #Returns:
            #Usuario (objeto): Retorna el objeto Usuario si las credenciales son válidas, None si no se encuentra el usuario o las credenciales son inválidas.
        try:
            cursor = db.connection.cursor()
            usuario = f""" SELECT id_user, user_type, username, password, name FROM users WHERE id_user = '{user.id_user}' """
            cursor.execute(usuario)
            row = cursor.fetchone()
            if row != None:
                usuario = User(row[0], row[1], row[2], row[3], row[4])
                return usuario.checkPassword(usuario.password, user.password)
            else:
                return None
        
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod #Verifica la existencia de un usuario en la base de datos.
    def check_user(self,db,user):
        try:
            #Returns:
            #bool: True si el usuario existe en la base de datos, None si no se encuentra.
            cursor = db.connection.cursor()
            usuario = f""" SELECT id_user, user_type, username, password, name FROM users WHERE username = '{user.username}' """
            cursor.execute(usuario)
            row = cursor.fetchone()
            if row != None:
                
                return True
            else:
                return None
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod # Recupera todos los usuarios de la base de datos que no sean administradores.
    def showUsers(self, db):
        #Returns:
            #lista: Lista de usuarios recuperados de la base de datos.
        try:
            cursor = db.connection.cursor()
            query = "SELECT * FROM users WHERE user_type != 1"
            cursor.execute(query)
            usuarios = cursor.fetchall()
            return usuarios
            
        except Exception as ex:
            raise Exception(ex)
        
    @classmethod #Recupera todos los encuestadores de la base de datos.
    def showEncuestadores(self, db):
        #Returns:
            #lista: Lista de encuestadores recuperados de la base de datos.
        try:
            cursor = db.connection.cursor()
            query = "SELECT * FROM users WHERE user_type = 3"
            cursor.execute(query)
            usuarios = cursor.fetchall()
            return usuarios
            
        except Exception as ex:
            raise Exception(ex)
    
    @classmethod # Elimina un usuario de la base de datos según su ID.
    def delete_user(self,db,id):
        #Args:
            # db (objeto): Objeto de conexión o acceso a la base de datos.
            # id (str or int): ID del usuario que se desea eliminar.
        try:
            cursor = db.connection.cursor()
            delete = f"""DELETE FROM users WHERE id_user = '{id}'"""
            cursor.execute(delete)
            db.connection.commit()
            
        except Exception as ex:
            raise Exception(ex)

    # En ModelUser
    @staticmethod
    def filterEncuestadores(db, name_filter, user_filter):
        cursor = db.connection.cursor()

        query = """
            SELECT * FROM users 
            WHERE user_type = 3
        """
        params = []

        if name_filter:
            query += " AND name LIKE %s"
            params.append(f"%{name_filter}%")

        if user_filter:
            query += " AND username LIKE %s"
            params.append(f"%{user_filter}%")

        cursor.execute(query, tuple(params))
        return cursor.fetchall()

    @staticmethod
    def showUsersFiltered(db, name, username, user_type, page, per_page):
        cursor = db.connection.cursor()
        query = "SELECT * FROM users WHERE user_type!=1"
        params = []

        if name:
            query += " AND name LIKE %s"
            params.append(f"%{name}%")
        if username:
            query += " AND username LIKE %s"
            params.append(f"%{username}%")
        if user_type:
            query += " AND user_type = %s"
            params.append(user_type)

        query += " ORDER BY id_user DESC LIMIT %s OFFSET %s"
        params.extend([per_page, (page - 1) * per_page])

        cursor.execute(query, params)
        return cursor.fetchall()

    @staticmethod
    def countUsersFiltered(db, name, username, user_type):
        cursor = db.connection.cursor()
        query = "SELECT COUNT(*) FROM users WHERE 1=1"
        params = []

        if name:
            query += " AND name LIKE %s"
            params.append(f"%{name}%")
        if username:
            query += " AND username LIKE %s"
            params.append(f"%{username}%")
        if user_type:
            query += " AND user_type = %s"
            params.append(user_type)

        cursor.execute(query, params)
        return cursor.fetchone()[0]
