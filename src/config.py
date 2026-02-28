class Config():# Maneja la conexion a la base de datos
    SECRET_KEY = 'KlsJmNOF+aS%qFM^^3'

class DevelopmentConfig(Config):
    DEBUG = True
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = '123456'
    MYSQL_DB = 'basecdh'
    # DEBUG = True
    # MYSQL_HOST = 'metro.proxy.rlwy.net'
    # MYSQL_USER = 'root'
    # MYSQL_PASSWORD = 'JgdsPmcINSaKxXOJTFeCyjdIBplAzZTC'
    # MYSQL_DB = 'railway'
    # MYSQL_PORT = 34628
    

class ProductionConfig(Config):
    DEBUG = False
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'appweb'
    MYSQL_PASSWORD = '6q3IJFn8HJCT#%'
    MYSQL_DB = 'basecdh'
    #MYSQL_PORT = 3306



config ={

    'development' : DevelopmentConfig,
    'production': ProductionConfig
}