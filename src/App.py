import pandas as pd #Se usa para devolver las consultas en terminal de manera legíble
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt #Se puede usar para gráficos y estadistica
import datetime
import io
import os
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, redirect, url_for, g, flash, make_response, jsonify
from flask_mysqldb import MySQL
from flask_wtf.csrf import CSRFProtect
from flask_login import LoginManager, login_user, logout_user, login_required
from src.config import config
from src.models.Entities.User import User
from src.models.ModelUser import ModelUser
from src.models.Entities.Form import Form
from src.models.ModelForm import ModelForm
from src.models.Entities.Question import Question
from src.models.ModelQuestion import ModelQuestion
from src.models.ModelOption import ModelOption
from src.models.Entities.Option import Option
from src.models.ModelAsignacion import ModelAsignacion
from src.models.Entities.Asignacion import Asignacion
from src.models.ModelEncuestado import ModelEncuestado
from src.models.ModelAnswer import ModelAnswer
from jinja2.ext import loopcontrols
import sys
import json

from src.models.Entities.QuestionJSON import QuestionJSON
from src.models.Entities.SubOption import SubOption
from src.models.ModelExcel import ModelExcel

#########################################################

print(sys.executable)

app = Flask(__name__)
app.jinja_env.add_extension(loopcontrols)
app.config.from_object(config['development'])  # Cambia 'development' a 'production' para producción
csrf = CSRFProtect()
csrf.init_app(app)
db = MySQL(app)
login_manager_app = LoginManager(app)


################## Conexión base de datos ##########################


fecha = datetime.date.today() #Fecha de hoy
hora = datetime.datetime.now().strftime("%H:%M:%S") #Devuelve hora con minutos y segundos


@login_manager_app.user_loader # Función para cargar un usuario dado su ID.
def load_user(id_user):
    return ModelUser.getById(db, id_user)


@app.route('/') #Ruta principal de la aplicación, redirige al usuario a la página de inicio de sesión.
def index():
    return redirect(url_for('login'))

@app.route('/aux')
def aux():
    active_page = 'account'
    return render_template('admin/account.html', active_page=active_page)

@app.route('/account', methods=['GET','POST']) #Ruta para gestionar la cuenta del usuario.
@login_required
def account():
    active_page = 'account'
    if request.method=='POST':
        id = request.form['current_id']
        name = request.form['name']
        username = request.form['username']
        current_password = request.form['current_password']
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']
        old_user = User(id,0,username,current_password)
        correct_password = ModelUser.check_passwordByID(db,old_user)
        imagen = request.files['profile_image']

        if imagen:
            upload_path = os.path.join(app.root_path,'static','img','avatars', '1.png')
            imagen.save(upload_path)
            flash('Imagen actualizada con éxito')

        if not new_password and correct_password:
            # Si no se cambia la contraseña, se actualiza solo el nombre y el usuario
            updated_user = User(id, 1, username, current_password, name,0,0, fecha)
            if ModelUser.uptdateUser(db, updated_user, id):
                flash('Usuario actualizado con éxito')
                return redirect(url_for('aux'))
            else:
                flash('Algo ha ocurrido, intente de nuevo')
                return render_template('admin/account.html', active_page=active_page)

        if correct_password:
            if new_password == confirm_password:

                updated_user = User(id,1,username,new_password,name, 0, 0, fecha)
                if ModelUser.uptdateUser(db,updated_user, id):
                    flash('Usuario actualizado con éxito')
                    return redirect(url_for('aux'))
                else:
                    flash('Algo ha ocurrido, intente de nuevo')
                    return render_template('admin/account.html', active_page = active_page)
            else:
                flash('Las contraseñas no coinciden')
                return render_template('admin/account.html', active_page = active_page)
        else:
            flash('La contraseña es incorrecta')
            return render_template('admin/account.html', active_page = active_page)

    else:
        return render_template('admin/account.html', active_page = active_page)

@app.route('/answer_form/<string:id>')#Muestra la página de encuestas disponibles.
@login_required
def answer_form(id):
    active_page = 'forms'
    encuestado = ModelEncuestado.byID(db, id)
    opciones = ModelOption.showOptions(db)
    subopciones = ModelOption.showSubOptions(db)
    id_encuesta = encuestado[2]
    encuesta = ModelForm.showFormByID(db, id_encuesta)
    preguntas = ModelQuestion.showQuestionsByForm(db, id_encuesta)
    respuestas = ModelAnswer.showAnswers(db, id)
    return render_template('admin/answer_form.html',opciones=opciones, subopciones=subopciones, respuestas=respuestas, preguntas=preguntas, encuesta=encuesta, encuestado=encuestado, active_page = active_page)


@app.route('/excel/<string:id>')
@login_required
def excel(id):
    response = ModelExcel.byForm(db, id)
    if response is None:
        flash('No se encontraron datos para generar el archivo Excel.')
        return redirect(url_for('forms'))
    return response


@app.route('/especific_forms/<string:id>', methods=['GET', 'POST'])
@login_required
def especific_forms(id):
    active_page = 'forms'
    page = request.args.get('page', 1, type=int)
    per_page = 10

    # Obtener filtros desde la URL
    by_name = request.args.get('byName', '', type=str)
    by_age = request.args.get('byAge', default=None, type=str)
    by_gender = request.args.get('byGender', default=None, type=str)
    by_schooling = request.args.get('bySchooling', default=None, type=str)

    # Obtener encuestas filtradas con paginación
    encuestas_recibidas = ModelEncuestado.byFormFiltered(
        db, id, by_name, by_age, by_gender, by_schooling, page, per_page
    )

    # Obtener el total para paginación
    total = ModelEncuestado.countByFormFiltered(
        db, id, by_name, by_age, by_gender, by_schooling
    )

    # Obtener coordenadas de todas las encuestas sin paginar
    # Obtener SOLO las coordenadas (gasta 90% menos memoria)
    coordenadas_db = ModelEncuestado.getCoordenadas(db, id)
    coordenadas = []
    if coordenadas_db:
        for coord in coordenadas_db:
            coordenadas.append([coord[0], coord[1]])

    # Obtener los datos del encuestado (nombre u otros campos)
#    encuestas = []
 #   if encuestas_recibidas:
  #      for encuesta_recibida in encuestas_recibidas:
   #         encuestado = ModelUser.getName(db, encuesta_recibida)
    #        if encuestado:
     #           encuestas.append(encuestado)
    encuestas = []
    if encuestas_recibidas:
        for encuesta_recibida in encuestas_recibidas:
            encuestas.append(list(encuesta_recibida))

    # Obtener nombre de la encuesta
    nombre_encuesta = ModelForm.showByID(db, id)

    return render_template('admin/especific_forms.html',
                           id_encuesta=id,
                           nombre_encuesta=nombre_encuesta,
                           encuestas=encuestas,
                           active_page=active_page,
                           page=page,
                           per_page=per_page,
                           coordenadas=coordenadas,
                           total=total,
                           by_name=by_name,
                           by_age=by_age,
                           by_gender=by_gender,
                           by_schooling=by_schooling)


@app.route('/help')
@login_required
def help():
    # Variables de contexto:
        # - active_page: La página activa en la navegación.
    # Retorna:
        # - La plantilla 'admin/help.html'.
    active_page = 'help'
    return render_template('admin/help.html', active_page = active_page)



@app.route('/forms')
@login_required
def forms():
    page = request.args.get('page', 1, type=int)
    per_page = 10

    # 👇 Capturar los filtros
    by_title = request.args.get('byTitle', '', type=str)
    by_start = request.args.get('byDateStart', '', type=str)
    by_end = request.args.get('byDateEnd', '', type=str)

    # 👇 Filtrar dependiendo si hay algún filtro activo
    if by_title or by_start or by_end:
        encuestas = ModelForm.filterForms(db, by_title, by_start, by_end, page, per_page)
        total = ModelForm.countFilteredForms(db, by_title, by_start, by_end)
    else:
        encuestas = ModelForm.showFormsByPage(db, page, per_page)
        total = ModelForm.countForms(db)

    today = datetime.date.today()

    return render_template('admin/forms.html',
                           encuestas=encuestas,
                           active_page='forms',
                           page=page,
                           per_page=per_page,
                           today=today,
                           total=total,
                           by_title=by_title,
                           by_start=by_start,
                           by_end=by_end)



@app.route('/create_form', methods=['GET', 'POST']) #  Muestra y procesa el formulario para crear una nueva encuesta.
@login_required
def create_form():
    #Variables de contexto:
    #    - active_page: La página activa en la navegación.
    #   - next_id: El próximo ID disponible para una nueva encuesta.

    #Manejo de métodos:
    #   - GET: Muestra el formulario de creación de encuestas.
    #  - POST: Procesa los datos del formulario y crea una nueva encuesta en la base de datos.

    #Retorna:
    #   - La plantilla 'admin/create_form.html' con el formulario de creación de encuestas.
    #   - Redirige a la página de encuestas en caso de éxito.
    
    active_page = 'forms'
    cant_preguntas = ModelQuestion.returnCantQuestions(db)
    if request.method == 'POST':
        try:
            if request.is_json:
                data = request.get_json()
            else:
                data = json.loads(request.form['jsonEncuesta'])
            titulo = data.get('titulo')
            descripcion = data.get('descripcion')
            comunidad = data.get('comunidad')
            status = data.get('status')
            preguntas = data.get('preguntas')

            encuesta = Form(0, titulo, descripcion, fecha, hora, comunidad, status)
            if ModelForm.createForm(db, encuesta):
                id_encuesta = ModelForm.returnID(db, encuesta)

                for q in preguntas:
                    qjson = QuestionJSON(q['_id'], q['_question'], q['_type'], q['_options'], q.get('_subOptions', []))
                    tipo = qjson.type
                    tipo_map = {
                        'abierta': 1, 'unica': 2, 'multiple': 3,
                        'matriz_unica': 4, 'matriz_multiple': 5
                    }
                    pregunta = Question(0, id_encuesta, qjson.question, tipo_map.get(tipo, 1))
                    preguntaId = ModelQuestion.addQuestion(db, pregunta)

                    for option in qjson.options:
                        imagenb64 = option.get('imagen', 0) or 0  # Si no existe 'imagen' o es falsy, usa 0

                        if imagenb64 and isinstance(imagenb64, str):
                            if imagenb64.startswith('data:image'):
                                try:
                                    pure_base64 = imagenb64.split(',', 1)[1]
                                    imagenb64 = pure_base64 if pure_base64 else 0
                                except IndexError:
                                    imagenb64 = 0  # Si el split falla, asignamos 0
                            # Si no tiene prefijo pero es un string, lo dejamos tal cual
                        else:
                            imagenb64 = 0

                        opcion = Option(0, preguntaId, option['text_opcion'], imagenb64)
                        ModelOption.addOption(db, opcion)

                    for suboption in qjson.sub_options:
                        subopcion = SubOption(0, preguntaId, suboption['text_opcion'])
                        ModelOption.addSubOption(db, subopcion)

                flash('Encuesta creada con éxito')
                return jsonify({"redirect": url_for('create_form')}), 200
            else:
                flash('Algo ha ocurrido, intente de nuevo')
                return jsonify({"error": "Algo ha ocurrido, intente de nuevo"}), 500
        except Exception as e:
            print(e)
            return jsonify({"error": "Error en el procesamiento de datos"}), 500
    else:
        return render_template('admin/create_form.html',cant_preguntas=cant_preguntas, active_page = active_page)

@app.route('/register_user', methods=['GET','POST']) # Muestra el formulario de registro de usuario y procesa los datos del formulario para registrar un nuevo usuario.
@login_required
def register_user():
    #Variables de contexto:
        #- active_page: La página activa en la navegación.

    #Manejo de métodos:
        #- GET: Muestra el formulario de registro de usuario.
        #- POST: Procesa los datos del formulario y registra un nuevo usuario en la base de datos.

    #Retorna:
        #- La plantilla 'admin/register_user.html' con el formulario de registro de usuario.
        #- Redirige a la página de registro de usuario en caso de éxito.
    active_page = 'register_user'
    if request.method=='POST':
        ineF = request.files['ineF']
        ineT = request.files['ineT']
        name = request.form['name']
        birthday_nf = request.form['birthday']
        birthday_f = datetime.datetime.strptime(birthday_nf, "%Y-%m-%d")
        birthday_str = birthday_f.strftime("%Y-%m-%d")
        username = request.form['username']
        password1 = request.form['password1']
        password2 = request.form['password2']
        user_type = request.form['user_type']
        if name == '' or username == '' or password1 == '' or password2 == '' or user_type == '':
            flash('Ingrese todos los datos')
        elif password1 != password2:
            flash('Las contraseñas no coinciden')
        else:
            password = password1
            if ineF and ineT:
                filenameF = secure_filename(ineF.filename)
                filenameT = secure_filename(ineT.filename)
                extensionF = os.path.splitext(filenameF)[1]
                extensionT = os.path.splitext(filenameT)[1]
                new_nameF = f'frente_{username}_{birthday_str}{extensionF}'
                new_nameT = f'trasero_{username}_{birthday_str}{extensionT}'
                upload_pathF = os.path.join(app.root_path,'static','img','ines', new_nameF)
                upload_pathT = os.path.join(app.root_path,'static','img','ines', new_nameT)
                ineF.save(upload_pathF)
                ineT.save(upload_pathT)
                user = User(0, user_type, username, password, name, new_nameF, new_nameT, birthday_f)
                creado = ModelUser.registerUser(db, user)
                if creado == user.username:
                    flash('El nombre de usuario ya existe, ingrese otro..')
                elif creado!=None:
                    flash('Usuario creado con éxito')
                else:
                    flash('Hubo un error, intente de nuevo')
            elif ineF: #Si solo se sube el frente del ine
                flash('Debe subir ambos lados del INE o ninguno')
            elif ineT: #Si solo se sube el reverso del ine
                flash('Debe subir ambos lados del INE o ninguno')
                
            else:
                user = User(0, user_type, username, password, name, 0, 0, birthday_f)
                creado = ModelUser.registerUser(db, user)
                if creado == user.username:
                    flash('El nombre de usuario ya existe, ingrese otro..')
                elif creado!=None:
                    flash('Usuario creado con éxito')
                    
                else:
                    flash('Hubo un error, intente de nuevo')
        return render_template('admin/register_user.html', active_page = active_page)
    else:
        return render_template('admin/register_user.html', active_page = active_page)

@app.route('/modify_user', methods=['GET', 'POST'])
@login_required
def modify_user():
    active_page = 'modify_user'
    per_page = 10
    page = request.args.get('page', 1, type=int)

    # Filtros
    by_name = request.args.get('byName', '').strip()
    by_username = request.args.get('byUsername', '').strip()
    by_type = request.args.get('byType', '').strip()

    usuarios = ModelUser.showUsersFiltered(db, by_name, by_username, by_type, page, per_page)
    total = ModelUser.countUsersFiltered(db, by_name, by_username, by_type)

    return render_template('admin/modify_user.html',
                           usuarios=usuarios,
                           active_page=active_page,
                           by_name=by_name,
                           by_username=by_username,
                           by_type=by_type,
                           page=page,
                           per_page=per_page,
                           total=total)


@app.route('/modify_user/<string:id>', methods=['GET','POST']) 
@login_required
def update_user(id):
    active_page = 'modify_user'
    usuario = ModelUser.getAllById(db,id)

    if request.method == 'POST':
        name = request.form['name']
        username = request.form['username']
        password1 = request.form['password1']
        password2 = request.form['password2']
        user_type = request.form['user_type']
        birthday_nf = request.form['birthday']
        birthday_f = datetime.datetime.strptime(birthday_nf, "%Y-%m-%d")
        birthday_str = birthday_f.strftime("%Y-%m-%d")
        ineF = request.files['ineF']
        ineT = request.files['ineT']
        if password1 == '' and password2 == '':
            password1 = 0
            password2 = 0
        if password1 == password2:
            if ineF.filename and ineT.filename: #Se hace si se cambian las dos imagenes
                filenameF = secure_filename(ineF.filename)
                filenameT = secure_filename(ineT.filename)
                extensionF = os.path.splitext(filenameF)[1]
                extensionT = os.path.splitext(filenameT)[1]
                new_nameF = f'frente_{username}_{birthday_str}{extensionF}'
                new_nameT = f'trasero_{username}_{birthday_str}{extensionT}'
                upload_pathF = os.path.join(app.root_path,'static','img','ines', new_nameF)
                upload_pathT = os.path.join(app.root_path,'static','img','ines', new_nameT)
                ineF.save(upload_pathF)
                ineT.save(upload_pathT)
                user = User(id,user_type,username,password1,name,new_nameF,new_nameT,birthday_f)
                update = ModelUser.uptdateUser(db,user,id)
            elif ineF.filename: #Si se actualiza el frente del ine
                filenameF = secure_filename(ineF.filename)
                extensionF = os.path.splitext(filenameF)[1]
                new_nameF = f'frente_{username}_{birthday_str}{extensionF}'
                upload_pathF = os.path.join(app.root_path,'static','img','ines', new_nameF)
                ineF.save(upload_pathF)
                user = User(id,user_type,username,password1,name,new_nameF,0,birthday_f)
                update = ModelUser.uptdateUser(db,user,id)
            elif ineT.filename: #Si se actualiza el reverso del ine
                filenameT = secure_filename(ineT.filename)
                extensionT = os.path.splitext(filenameT)[1]
                new_nameT = f'trasero_{username}_{birthday_str}{extensionT}'
                upload_pathT = os.path.join(app.root_path,'static','img','ines', new_nameT)
                ineF.save(upload_pathT)
                user = User(id,user_type,username,password1,name,0,new_nameT,birthday_f)
                update = ModelUser.uptdateUser(db,user,id)
            else: #Si no se cambia el ine
                user = User(id,user_type,username,password1,name,0,0,birthday_f)
                update = ModelUser.uptdateUser(db,user,id)
                
            if update != username:
                if update:
                    flash('Usuario actualizado con éxito!')
                    return redirect(url_for('update_user', id=id))
                if update == None:
                    flash('Hubo un error')
            else:
                flash('Usuario ya existente!')
        else:
            flash('Contraseñas no coinciden')
                
        
    return render_template('admin/update_user.html', usuario=usuario, active_page = active_page)


@app.route('/encuestadores', methods=['GET'])
@login_required
def encuestadores():
    active_page = 'encuestadores'

    # Parámetros de filtro
    by_name = request.args.get('byName', '', type=str)
    by_user = request.args.get('byUser', '', type=str)
    page = request.args.get('page', 1, type=int)
    per_page = 10

    # Obtener encuestadores con o sin filtro
    if by_name or by_user:
        usuarios_completos = ModelUser.filterEncuestadores(db, by_name, by_user)
    else:
        usuarios_completos = ModelUser.showEncuestadores(db)

    total = len(usuarios_completos)

    # Slicing para paginar
    start = (page - 1) * per_page
    end = start + per_page
    usuarios = usuarios_completos[start:end]

    asignaciones_creadas = ModelAsignacion.showAllAsignaciones(db)
    encuestas = ModelForm.showFormsActives(db)

    return render_template('admin/encuestadores.html',
                           asignaciones_creadas=asignaciones_creadas,
                           encuestas=encuestas,
                           usuarios=usuarios,
                           active_page=active_page,
                           page=page,
                           per_page=per_page,
                           total=total,
                           by_name=by_name,
                           by_user=by_user)



@app.route('/asignacion/<string:id>', methods=['GET','POST']) # Muestra la página de asignación de encuestas a usuarios y procesa los datos del formulario para asignar encuestas.
@login_required
def asignacion(id):
    #Variables de contexto:
        # - active_page: La página activa en la navegación.
        # - usuarios: Lista de usuarios obtenida desde la base de datos.
        # - encuestas: Lista de encuestas activas obtenida desde la base de datos.
        # - encuestas_seleccionadas: Lista de encuestas seleccionadas en el formulario.
        # - hombres: Cantidad de hombres asignados a la encuesta.
        # - mujeres: Cantidad de mujeres asignadas a la encuesta.

    #Retorna:
        #- Redirige a la página de encuestadores con un mensaje de éxito o error.
    
        active_page = 'encuestadores'
        usuarios = ModelUser.showUsers(db)
        encuestas = ModelForm.showFormsActives(db)
        encuesta_seleccionada = request.form['selected_form']
        hombres = request.form['cant_hombres']
        mujeres = request.form['cant_mujeres']
        asignacion = Asignacion(0, encuesta_seleccionada, id, mujeres, hombres)
        confirmar = ModelAsignacion.nuevaAsignacion(db, asignacion)
        if confirmar:
            flash('Asignación hecha correctamente')
            return redirect(url_for('encuestadores'))
        else:
            flash('Algo salió mal')
            return redirect(url_for('encuestadores'))
    
@app.route('/asignaciones/<string:id>', methods=['GET'])
@login_required
def asignaciones(id):
    active_page = 'encuestadores'
    usuarios = ModelUser.getUser(db, id)
    nombre_usuario = usuarios[3]

    # Filtros
    by_form = request.args.get('byForm', '', type=str)
    by_status = request.args.get('byStatus', type=int)
    page = request.args.get('page', 1, type=int)
    per_page = 10

    # Obtener encuestas filtradas y paginadas
    encuestas = ModelAsignacion.getFilteredAsignaciones(
        db, id, by_form, by_status, page, per_page
    )

    total = ModelAsignacion.countFilteredAsignaciones(
        db, id, by_form, by_status
    )

    return render_template('admin/asignaciones.html',
                           encuestas=encuestas,
                           nombre_usuario=nombre_usuario,
                           id=id,
                           active_page=active_page,
                           by_form=by_form,
                           by_status=by_status,
                           page=page,
                           per_page=per_page,
                           total=total)


@app.route('/delete_asignation/<string:id>') #Elimina una asignación específica basada en su ID y redirige a la página de encuestadores.
@login_required
def delete_asignation(id):
    # Argumentos:
        # - id: El ID de la asignación a eliminar.
    # Retorna:
        #- Redirige a la página de encuestadores con un mensaje de éxito o error.
    asignacion = ModelAsignacion.getByID(db, id)
    id_asignacion = asignacion[0]
    id_usuario = asignacion[2]
    encuestas_realizadas = ModelEncuestado.byAsignation(db, id_asignacion)
    for encuestado in encuestas_realizadas:
        id_encuestado = encuestado[0]
        respuestas = ModelAnswer.showAnswers(db, id_encuestado)
        if respuestas:
            for respuesta in respuestas:
                id_respuesta = respuesta[0]
                ModelAnswer.deleteAnswer(db,id_respuesta)
        ModelEncuestado.delete_encuestado(db, id_encuestado)
    
    ModelAsignacion.delete_asignation(db, id)
    return redirect(url_for('asignaciones', id=id_usuario))

@app.route('/login', methods=['GET','POST']) # Maneja la autenticación de usuarios.
def login():
    #Si el método de la solicitud es POST, procesa el formulario de inicio de sesión.
    #Si las credenciales son correctas, inicia sesión y redirige al usuario a la página correspondiente según su tipo de usuario.
    #Si el método es GET, simplemente muestra el formulario de inicio de sesión.

    #Variables de contexto:
        #- username: El nombre de usuario ingresado en el formulario.
        #- password: La contraseña ingresada en el formulario.
        #- user: Una instancia de la clase User.
        #- logged_user: El usuario autenticado desde la base de datos.

    #Retorna:
        #- Redirige a la página de administración si el usuario es un administrador.
        #- Redirige a la página de inicio si el usuario no es un administrador.
        #- Renderiza el formulario de inicio de sesión con un mensaje flash si las credenciales son incorrectas.
    if request.method=='POST':       
        username = request.form['username']
        password = request.form['password']
        user = User(0,0,username,password)
        logged_user = ModelUser.login(db,user)
        if logged_user != None:
            if logged_user.password:
                login_user(logged_user)
                if logged_user.user_type == 1:
                    return redirect(url_for('admin'))
                elif logged_user.user_type == 2:
                    return redirect(url_for('admin'))
                else:
                    return redirect(url_for('home'))
            else:
                flash('Contraseña incorrecta')
                return render_template('auth/login.html')
        else:
            flash('Usuario no existe')
            return render_template('auth/login.html')
    else:
        return render_template('auth/login.html')

@app.route('/delete/<string:id>')  #Elimina un usuario de la base de datos.
@login_required
def delete(id):
    #Retorna:
    # Response: Redirige a la página de modificación de usuario después de la eliminación.
    
    usuario = ModelUser.getUser(db,id)
    tipo_usuario = usuario[1]
    if tipo_usuario == 3:
        asignaciones_asociadas = ModelAsignacion.getByUser(db, id)
        encuestas_realizadas = ModelEncuestado.byUser(db,id)
        if encuestas_realizadas:
            for encuesta in encuestas_realizadas:
                id_encuestado = int(encuesta[0])
                respuestas = ModelAnswer.showAnswers(db, id_encuestado)
                if respuestas:
                    for respuesta in respuestas:
                        id_respuesta = respuesta[0]
                        ModelAnswer.deleteAnswer(db,id_respuesta)
                ModelEncuestado.delete_encuestado(db,id_encuestado)
        if asignaciones_asociadas:
            for asignacion in asignaciones_asociadas:
                id_asignacion = int(asignacion[0])
                ModelAsignacion.delete_asignation(db,id_asignacion)
            
    ModelUser.delete_user(db, id)
    flash('Usuario eliminado con éxito')
    return redirect(url_for('modify_user'))

@app.route('/edit/<string:id>', methods = ['POST']) # Edita un usuario existente en la base de datos.
@login_required
def edit(id):
    #Retorna:
    # Redirige a la página de modificación de usuario después de la edición.
    name = request.form['name']
    username = request.form['username']
    password1 = request.form['password1']
    password2 = request.form['password2']
    user_type = request.form['user_type']
    if (password1 == '' and password2 == '') or (password1 != '' and password2 !=''):
        
        if name == '' or username == '' or user_type == '':
            flash('Ingrese todos los datos')
        elif password1 != password2:
            flash('Las contraseñas no coinciden')
        else:
            if password1 == '' and password2 =='':
                user = User(0, user_type, username, 0, name)
            else:
                password = password1
                user = User(0, user_type, username, password, name)
            creado = ModelUser.uptdateUser(db,user,id)
            if creado == user.username:
                flash('El nombre de usuario ya existe, ingrese otro..')
            elif creado!=None:
                flash('Usuario modificado con éxito')
            else:
                flash('Hubo un error, intente de nuevo')
    else:
        flash('Ingrese todos los datos')
    
    return redirect(url_for('modify_user'))

@app.route('/edit_form/<string:id>', methods = ['POST']) #Edita una encuesta existente en la base de datos.
@login_required
def edit_form(id):
    #Retorna:
        # Response: Redirige a la página de encuestas después de la edición.
    titulo = request.form['titulo']
    descripcion = request.form['descripcion']
    status = request.form['status']
    
    if titulo == '' or descripcion == '' or status == '':
        flash('Ingrese todos los datos')
    else:
        encuesta = Form(id,titulo,descripcion,0,0,0,status)
        creado = ModelForm.editForm(db,id,encuesta)
        if creado!=None:
            flash('Encuesta modificada con éxito')
        else:
            flash('Hubo un error, intente de nuevo')
    return redirect(url_for('forms'))

@app.route('/delete_form/<string:id>')#Elimina una encuesta existente de la base de datos.
@login_required
def delete_form(id):
    #Retorna:
        #Response: Redirige a la página de encuestas después de la eliminación.
    asignaciones_asociadas = ModelAsignacion.getByForm(db, id)
    encuestas_realizadas = ModelEncuestado.byForm(db,id)
    preguntas_asociadas = ModelQuestion.showQuestionsByForm(db, id)
    if preguntas_asociadas: #Borra las preguntas de la encuesta, junto sus opciones y subopciones
        for pregunta in preguntas_asociadas:
            id_pregunta = pregunta[0]
            opciones_pregunta= ModelOption.showOptionsByQuestion(db,id_pregunta)
            if opciones_pregunta:
                for opcion in opciones_pregunta:
                    id_opcion = opcion[0]
                    ModelOption.deleteOption(db,id_opcion)
            ModelOption.deleteSubOptionsByQuestion(db, id_pregunta)
            ModelQuestion.deleteQuestion(db,id_pregunta)
    
    if encuestas_realizadas: #Borra las encuestas realizadas y sus respuestas
        for encuesta in encuestas_realizadas:
            id_encuestado = int(encuesta[0])
            respuestas = ModelAnswer.showAnswers(db, id_encuestado)
            if respuestas:
                for respuesta in respuestas:
                    id_respuesta = respuesta[0]
                    ModelAnswer.deleteAnswer(db,id_respuesta)
            ModelEncuestado.delete_encuestado(db,id_encuestado)
    if asignaciones_asociadas:
        for asignacion in asignaciones_asociadas:
            id_asignacion = int(asignacion[0])
            ModelAsignacion.delete_asignation(db,id_asignacion)
    
    ModelForm.delete_form(db, id)
    flash('Encuesta eliminada con exito')
    
    return redirect(url_for('forms'))

@app.route('/preview_form/<string:id>')
@login_required
def preview_form(id):
    active_page = 'forms'
    encuesta = ModelForm.showFormByID(db, id)
    if not encuesta:
        flash('Encuesta no encontrada')
        return redirect(url_for('forms'))
    preguntas = ModelQuestion.showQuestionsByForm(db, id)
    opciones = ModelOption.showOptions(db)
    subopciones = ModelOption.showSubOptions(db)
    return render_template('admin/preview_form.html',
                           encuesta=encuesta,
                           preguntas=preguntas,
                           opciones=opciones,
                           subopciones=subopciones,
                           active_page=active_page)


@app.route('/preview_form_pdf/<string:id>')
@login_required
def preview_form_pdf(id):
    encuesta = ModelForm.showFormByID(db, id)
    if not encuesta:
        flash('Encuesta no encontrada')
        return redirect(url_for('forms'))
    preguntas = ModelQuestion.showQuestionsByForm(db, id)

    try:
        from fpdf import FPDF
        from io import BytesIO
        import base64
        from PIL import Image

        tipo_map = {1: 'Abierta', 2: 'Opción Única', 3: 'Opción Múltiple', 4: 'Matriz Única', 5: 'Matriz Múltiple'}

        class EncuestaPDF(FPDF):
            def header(self):
                # 1. Espacio reservado para el logo horizontal
                # Descomenta la siguiente línea y ajusta la ruta/dimensiones cuando tengas el archivo de tu logo listo:
                self.image('static/img/favicon/HORIZONTAL.png', x=10, y=10, w=60)

                # Bajamos el cursor para dejar libre el espacio del logo superior
                self.set_y(35)

                # 2. Nombre de la encuesta
                self.set_font('Helvetica', 'B', 18)
                self.set_text_color(75, 85, 99)  # Gris oscuro
                self.cell(0, 8, encuesta[1], ln=True, align='C')

                # 3. Descripción de la encuesta
                self.set_font('Helvetica', '', 10)
                self.set_text_color(107, 114, 128)  # Gris medio
                self.cell(0, 6, str(encuesta[2] or ''), ln=True, align='C')

                # 4. Margen amplio entre el header y el resto del contenido
                self.ln(15)

            def footer(self):
                self.set_y(-15)
                self.set_font('Helvetica', 'I', 7)
                self.set_text_color(150, 150, 150)
                self.cell(0, 10, f'Caballo de Hierro - Encuesta: {encuesta[1]} | Pag. {self.page_no()}/{{nb}}',
                          align='C')

        pdf = EncuestaPDF()
        pdf.alias_nb_pages()
        pdf.set_auto_page_break(auto=True, margin=20)
        pdf.add_page()

        # --- Info general ---
        pdf.set_fill_color(249, 250, 251)  # Gris muy claro
        pdf.set_draw_color(209, 213, 219)  # Borde gris
        y_start = pdf.get_y()
        pdf.rect(10, y_start, 190, 28, 'FD')

        pdf.set_xy(15, y_start + 3)
        pdf.set_font('Helvetica', 'B', 7)
        pdf.set_text_color(107, 114, 128)
        pdf.cell(90, 4, 'COMUNIDAD', ln=False)
        pdf.cell(90, 4, 'FECHA DE CREACIÓN', ln=True)
        pdf.set_x(15)
        pdf.set_font('Helvetica', '', 11)
        pdf.set_text_color(75, 85, 99)  # Gris oscuro
        pdf.cell(90, 5, str(encuesta[5] or ''), ln=False)
        pdf.cell(90, 5, str(encuesta[3] or ''), ln=True)

        pdf.set_x(15)
        pdf.set_font('Helvetica', 'B', 7)
        pdf.set_text_color(107, 114, 128)
        pdf.cell(90, 4, 'ESTADO', ln=True)
        pdf.set_x(15)
        pdf.set_font('Helvetica', 'B', 10)
        if int(encuesta[6]) == 1:
            pdf.set_text_color(5, 150, 105)  # Verde activo
            pdf.cell(30, 5, 'Activa', ln=True)
        else:
            pdf.set_text_color(220, 38, 38)  # Rojo desactivada
            pdf.cell(30, 5, 'Desactivada', ln=True)

        pdf.set_y(y_start + 35)  # Un poco más de espacio antes de las preguntas

        # --- Preguntas ---
        if preguntas:
            for idx, pregunta in enumerate(preguntas):
                id_pregunta = pregunta[0]
                tipo_num = int(pregunta[3])
                tipo_text = tipo_map.get(tipo_num, 'Desconocido')

                # Obtener opciones y subopciones por pregunta
                opciones_p = ModelOption.showOptionsByQuestion(db, id_pregunta)
                subopciones_p = ModelOption.showSubOptionsByQuestion(db, id_pregunta)

                # Verificar espacio suficiente
                needed = 30 + len(opciones_p) * 8
                if pdf.get_y() + needed > 270:
                    pdf.add_page()

                # Fondo de cabecera de pregunta (Azul claro de la paleta)
                y_q = pdf.get_y()
                pdf.set_fill_color(240, 249, 255)  # Azul claro
                pdf.set_draw_color(186, 230, 253)  # Borde azul claro
                pdf.rect(10, y_q, 190, 10, 'FD')

                # Número de pregunta (Acento Naranja)
                pdf.set_xy(13, y_q + 1.5)
                pdf.set_fill_color(249, 115, 22)  # Naranja
                pdf.set_text_color(255, 255, 255)  # Texto blanco
                pdf.set_font('Helvetica', 'B', 8)
                pdf.cell(7, 7, str(idx + 1), align='C', fill=True)

                # Texto de pregunta
                pdf.set_xy(23, y_q + 2)
                pdf.set_font('Helvetica', 'B', 11)
                pdf.set_text_color(55, 65, 81)  # Gris oscuro para legibilidad
                max_w = 145
                pregunta_text = str(pregunta[2] or '')
                pdf.cell(max_w, 6, pregunta_text[:80] + ('...' if len(pregunta_text) > 80 else ''), ln=False)

                # Badge de tipo
                pdf.set_xy(170, y_q + 2.5)
                pdf.set_font('Helvetica', '', 7)
                pdf.set_text_color(156, 163, 175)  # Gris neutro
                pdf.cell(28, 5, tipo_text, align='R')

                pdf.set_y(y_q + 12)

                # --- Cuerpo por tipo ---
                if tipo_num == 1:
                    # Abierta
                    pdf.set_x(15)
                    pdf.set_fill_color(249, 250, 251)
                    pdf.set_draw_color(209, 213, 219)
                    pdf.set_font('Helvetica', 'I', 9)
                    pdf.set_text_color(156, 163, 175)
                    pdf.cell(180, 10, 'Respuesta abierta del encuestado...', border=1, ln=True, fill=True)

                elif tipo_num in (2, 3):
                    # Opciones (radio o checkbox)
                    for op in opciones_p:
                        pdf.set_x(15)
                        pdf.set_font('Helvetica', '', 10)
                        pdf.set_text_color(75, 85, 99)

                        # Indicador visual
                        y_opt = pdf.get_y()
                        pdf.set_draw_color(156, 163, 175)  # Borde gris
                        if tipo_num == 2:
                            pdf.ellipse(16, y_opt + 1, 4, 4)  # Circulo para radio
                        else:
                            pdf.rect(16, y_opt + 1, 4, 4)  # Cuadrado para checkbox
                        pdf.set_x(23)
                        pdf.cell(170, 6, str(op[2] or ''), ln=True)

                        # Imagen de opción (con límite de tamaño)
                        imagen_val = op[3]
                        if imagen_val and imagen_val != '0' and imagen_val != 0:
                            try:
                                if isinstance(imagen_val, bytes):
                                    img_data = imagen_val
                                else:
                                    clean_b64 = str(imagen_val)
                                    if clean_b64.startswith('data:'):
                                        clean_b64 = clean_b64.split(',', 1)[1]
                                    img_data = base64.b64decode(clean_b64)

                                img_buffer = BytesIO(img_data)
                                pil_img = Image.open(img_buffer)

                                # Limitar tamaño: max 50mm ancho, max 35mm alto
                                img_w_px, img_h_px = pil_img.size
                                max_w_mm = 50
                                max_h_mm = 35
                                ratio = min(max_w_mm / (img_w_px * 0.264583), max_h_mm / (img_h_px * 0.264583))
                                w_mm = img_w_px * 0.264583 * min(ratio, 1)
                                h_mm = img_h_px * 0.264583 * min(ratio, 1)

                                if pdf.get_y() + h_mm + 5 > 270:
                                    pdf.add_page()

                                img_buffer.seek(0)
                                pdf.set_x(25)
                                pdf.image(img_buffer, x=25, w=w_mm, h=h_mm)
                                pdf.ln(2)
                            except Exception as img_err:
                                print(f"Error procesando imagen: {img_err}")

                elif tipo_num in (4, 5):
                    # Matriz
                    if opciones_p and subopciones_p:
                        n_cols = len(subopciones_p)
                        col_w = min(25, 160 / (n_cols + 1))
                        row_h_w = 190 - (n_cols * col_w)

                        # Header de la tabla
                        pdf.set_font('Helvetica', 'B', 8)
                        pdf.set_fill_color(240, 249, 255)  # Azul claro
                        pdf.set_text_color(75, 85, 99)  # Gris oscuro
                        pdf.set_x(10)
                        pdf.cell(row_h_w, 7, '', border=1, fill=True)
                        for sub in subopciones_p:
                            sub_text = str(sub[2] or '')
                            pdf.cell(col_w, 7, sub_text[:12], border=1, align='C', fill=True)
                        pdf.ln()

                        # Filas
                        pdf.set_font('Helvetica', '', 9)
                        pdf.set_text_color(75, 85, 99)
                        for op in opciones_p:
                            if pdf.get_y() + 7 > 270:
                                pdf.add_page()
                            pdf.set_x(10)
                            pdf.set_fill_color(249, 250, 251)
                            op_text = str(op[2] or '')
                            pdf.cell(row_h_w, 7, op_text[:30], border=1, fill=True)
                            pdf.set_fill_color(255, 255, 255)
                            for _ in subopciones_p:
                                x_c = pdf.get_x()
                                y_c = pdf.get_y()
                                pdf.cell(col_w, 7, '', border=1, fill=True)
                                # Dibujar indicador centrado
                                pdf.set_draw_color(156, 163, 175)
                                cx = x_c + col_w / 2 - 1.5
                                cy = y_c + 2
                                if tipo_num == 4:
                                    pdf.ellipse(cx, cy, 3, 3)
                                else:
                                    pdf.rect(cx, cy, 3, 3)
                            pdf.ln()

                pdf.ln(6)  # Mayor espacio entre preguntas
        else:
            pdf.set_font('Helvetica', 'I', 10)
            pdf.set_text_color(107, 114, 128)
            pdf.cell(0, 10, 'Esta encuesta no tiene preguntas.', ln=True, align='C')

        # Generar respuesta
        pdf_output = bytes(pdf.output())
        response = make_response(pdf_output)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'inline; filename=encuesta_{encuesta[1]}.pdf'
        return response
    except Exception as e:
        print(f"Error generando PDF: {e}")
        import traceback
        traceback.print_exc()
        flash('Error al generar el PDF.')
        return redirect(url_for('preview_form', id=id))



@app.route('/edit_survey/<string:id>')
@login_required
def edit_survey(id):
    active_page = 'forms'
    cant_preguntas = ModelQuestion.returnCantQuestions(db)
    encuesta = ModelForm.showFormByID(db, id)
    if not encuesta:
        flash('Encuesta no encontrada')
        return redirect(url_for('forms'))
    
    preguntas = ModelQuestion.showQuestionsByForm(db, id)
    
    # Construir estructura JSON para pre-cargar en el formulario
    tipo_map_inv = {1: 'abierta', 2: 'unica', 3: 'multiple', 4: 'matriz_unica', 5: 'matriz_multiple'}
    preguntas_json = []
    if preguntas:
        for pregunta in preguntas:
            id_pregunta = pregunta[0]
            tipo = tipo_map_inv.get(int(pregunta[3]), 'abierta')
            
            # Obtener opciones de esta pregunta (query directa, sin filtrado manual)
            opciones_pregunta = []
            opciones_db = ModelOption.showOptionsByQuestion(db, id_pregunta)
            for op in opciones_db:
                # Manejar imagen: puede ser bytes (BLOB), string, o 0
                imagen_val = op[3]
                if imagen_val and imagen_val != '0' and imagen_val != 0:
                    if isinstance(imagen_val, bytes):
                        imagen_val = imagen_val.decode('utf-8', errors='ignore')
                    opciones_pregunta.append({
                        'text_opcion': op[2],
                        'imagen': imagen_val
                    })
                else:
                    opciones_pregunta.append({
                        'text_opcion': op[2],
                        'imagen': 0
                    })
            
            # Obtener subopciones de esta pregunta
            subopciones_pregunta = []
            subopciones_db = ModelOption.showSubOptionsByQuestion(db, id_pregunta)
            for sub in subopciones_db:
                subopciones_pregunta.append({
                    'text_opcion': sub[2]
                })
            
            preguntas_json.append({
                '_id': f'pregunta_{id_pregunta}',
                '_question': pregunta[2],
                '_type': tipo,
                '_options': opciones_pregunta,
                '_subOptions': subopciones_pregunta
            })
    
    encuesta_data = {
        'titulo': encuesta[1],
        'descripcion': encuesta[2],
        'comunidad': encuesta[5],
        'status': str(encuesta[6]),
        'preguntas': preguntas_json
    }
    
    return render_template('admin/create_form.html',
                           cant_preguntas=cant_preguntas,
                           active_page=active_page,
                           encuesta_data=json.dumps(encuesta_data, ensure_ascii=False))


@app.route('/logout') #  Cierra la sesión del usuario actual.
def logout():
    #Returns:
        #Response: Redirige a la página de inicio de sesión después de cerrar la sesión.
    logout_user()
    return redirect(url_for('login'))

@app.route('/home') #Renderiza la página de inicio después de verificar la autenticación del usuario.
@login_required
def home():
    #Returns:
        #Template: Renderiza el template 'home/home.html'.
    return render_template('home/home.html')

@app.route('/admin') # Renderiza la página de administración después de verificar la autenticación del usuario.
@login_required
def admin():
    #Returns:
        #Template: Renderiza el template 'admin/admin.html' con la página activa marcada.
    active_page = 'admin'
    return render_template('admin/admin.html', active_page = active_page)

@app.route('/protected')
@login_required
def protected():#Renderiza una vista protegida que requiere autenticación del usuario.
    #Returns:
        # str: Un mensaje HTML que indica que esta vista está reservada para ciertos usuarios.
    return "<h1>Esta es una vista para ciertos usuarios</h1>"

def status_401(error):# Redirige a la página de inicio de sesión cuando se produce un error de autenticación (401).
    #Retorna 
    #Response: Redirige a la página de inicio de sesión.
    return redirect(url_for('login'))

def status_404(error):# Maneja las solicitudes a URLs no encontradas (404).
    #Returns:
        #Tuple[str, int]: Retorna un mensaje HTML indicando que la página no se encontró con el código de estado 404.
    return "<h1>404 - Página no encontrada</h1>", 404




app.register_error_handler(401, status_401)
app.register_error_handler(404, status_404)

if __name__ == '__main__':
    app.run()


######################################################
