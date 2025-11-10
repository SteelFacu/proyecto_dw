import os
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from models.paciente import Paciente
from models.profesional import Profesional
from models.especialidad import Especialidad
from models.profesionalespecialidad import ProfesionalEspecialidad
from models.perfilprofesional import PerfilProfesional
from models.solicitudcontacto import SolicitudContacto
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from peewee import JOIN
from database import db
from main import cargar_especialidades_base  # Importamos la función desde main.py

app = Flask(__name__)
app.secret_key = "clave_secreta_para_sesiones"

UPLOAD_FOLDER = os.path.join("static", "imagenes")
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    """Verifica si el archivo tiene una extensión válida"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# -------------------
# Páginas principales
# -------------------
@app.route("/")
def home():
    usuario = None
    tipo = None
    if 'usuario_id' in session:
        tipo = session.get('tipo')
        if tipo == 'paciente':
            usuario = Paciente.get_by_id(session['usuario_id'])
        elif tipo == 'profesional':
            usuario = Profesional.get_by_id(session['usuario_id'])
    return render_template("home.html", usuario=usuario, tipo=tipo)

@app.route("/registrarse")
def registrarse():
    especialidades = Especialidad.select()
    return render_template("registrarse.html", especialidades=especialidades)

@app.route("/login")
def login():
    return render_template("login.html")

# -------------------
# Nutricionistas
# -------------------

@app.route("/nutricionistas")
def nutricionistas():
    usuario = None
    tipo = None
    if 'usuario_id' in session:
        tipo = session.get('tipo')
        if tipo == 'paciente':
            usuario = Paciente.get_by_id(session['usuario_id'])
        elif tipo == 'profesional':
            usuario = Profesional.get_by_id(session['usuario_id'])

    # Traer los profesionales junto con su perfil
    profesionales = (
        Profesional
        .select(Profesional, PerfilProfesional)
        .join(PerfilProfesional, JOIN.LEFT_OUTER, on=(Profesional.perfil_profesional == PerfilProfesional.id))
    )

    # Traer todas las especialidades
    especialidades = Especialidad.select()

    # Pre-armar relación de profesional -> especialidades
    relaciones = (
        ProfesionalEspecialidad
        .select(ProfesionalEspecialidad, Especialidad)
        .join(Especialidad)
    )

    mapa_especialidades = {}
    for rel in relaciones:
        mapa_especialidades.setdefault(rel.profesional.id, []).append(rel.especialidad.nombre)

    # Enriquecer los datos de cada profesional
    for prof in profesionales:
        perfil = prof.perfil_profesional

        prof.especialidades_nombres = ", ".join(mapa_especialidades.get(prof.id, ["No especificada"]))
        prof.descripcion = perfil.descripcion if perfil and perfil.descripcion else "Sin descripción"
        prof.experiencia = perfil.experiencia if perfil and perfil.experiencia else "Sin experiencia"
        prof.imagen_perfil = perfil.imagen_perfil if perfil and perfil.imagen_perfil else None

    return render_template(
        "nutricionistas.html",
        usuario=usuario,
        tipo=tipo,
        profesionales=profesionales,
        especialidades=especialidades
    )

# -------------------
# Solicitud
# -------------------

@app.route("/solicitar_contacto/<int:id_profesional>", methods=["POST"])
def solicitar_contacto(id_profesional):
    if 'usuario_id' not in session or session.get('tipo') != 'paciente':
        flash("Solo los pacientes pueden enviar solicitudes de contacto.", "error")
        return redirect(url_for('login'))
    
    paciente = Paciente.get_by_id(session['usuario_id'])
    profesional = Profesional.get_or_none(Profesional.id == id_profesional)
    
    if not profesional:
        flash("El profesional no existe.", "error")
        return redirect(url_for('nutricionistas'))
    
    # Verificar si ya existe una solicitud pendiente
    existe = SolicitudContacto.select().where(
        (SolicitudContacto.usuario == paciente) & 
        (SolicitudContacto.profesional == profesional) &
        (SolicitudContacto.estado == "pendiente")
    ).first()
    
    if existe:
        flash("Ya enviaste una solicitud pendiente a este profesional.", "info")
        return redirect(url_for('nutricionistas'))
    
    solicitud = SolicitudContacto.create(usuario=paciente, profesional=profesional)
    solicitud.enviar_solicitud()
    flash("✅ Solicitud enviada correctamente.", "success")
    return redirect(url_for('nutricionistas'))

@app.route("/solicitudes")
def solicitudes():
    if 'usuario_id' not in session:
        flash("Acceso no autorizado.", "error")
        return redirect(url_for('login'))
    
    tipo = session.get('tipo')

    if tipo == 'profesional':
        usuario = Profesional.get_by_id(session['usuario_id'])
        solicitudes = SolicitudContacto.select().where(SolicitudContacto.profesional == usuario)
    else:
        usuario = Paciente.get_by_id(session['usuario_id'])
        solicitudes = SolicitudContacto.select().where(SolicitudContacto.usuario == usuario)

    return render_template("solicitudes.html", solicitudes=solicitudes, tipo=tipo, usuario=usuario)

@app.route("/actualizar_solicitud/<int:idsolicitud>/<accion>", methods=["POST"])
def actualizar_solicitud(idsolicitud, accion):
    if 'usuario_id' not in session or session.get('tipo') != 'profesional':
        flash("Acceso no autorizado.", "error")
        return redirect(url_for('login'))
    
    solicitud = SolicitudContacto.get_or_none(SolicitudContacto.idsolicitud == idsolicitud)
    if not solicitud:
        flash("Solicitud no encontrada.", "error")
        return redirect(url_for('solicitudes'))
    
    if accion not in ["aceptar", "rechazar"]:
        flash("Acción inválida.", "error")
        return redirect(url_for('solicitudes'))
    
    nuevo_estado = "aceptada" if accion == "aceptar" else "rechazada"
    solicitud.actualizar_estado(nuevo_estado)
    
    flash(f"Solicitud {nuevo_estado}.", "success")
    return redirect(url_for('solicitudes'))

# -------------------
# Registro de Paciente
# -------------------
@app.route("/registrar_usuario", methods=["POST"])
def registrar_usuario():
    nombre = request.form['nombre']
    apellido = request.form['apellido']
    email = request.form['email']
    contrasena = request.form['contrasena']
    repetir_contrasena = request.form['repetir_contrasena']
    documento = request.form['documento']
    domicilio = request.form['domicilio']
    peso = request.form.get('peso')
    altura = request.form.get('altura')
    objetivos = request.form.get('objetivos')

    if Paciente.select().where(Paciente.email == email).exists() or Profesional.select().where(Profesional.email == email).exists():
        flash("❌ El email ya está registrado.", "error")
        return redirect(url_for('registrarse'))


    if contrasena != repetir_contrasena:
        flash("❌ Las contraseñas no coinciden.", "error")
        return redirect(url_for('registrarse'))

    Paciente.create(
        nombre=nombre,
        apellido=apellido,
        email=email,
        contrasena=contrasena,
        documento=documento,
        domicilio=domicilio,
        peso=float(peso) if peso else None,
        altura=float(altura) if altura else None,
        objetivos=objetivos
    )
    flash("✅ Paciente registrado correctamente.", "success")
    return redirect(url_for('home'))

# -------------------
# Registro de Profesional
# -------------------
@app.route("/registrar_profesional", methods=["POST"])
def registrar_profesional():
    nombre = request.form['nombre']
    apellido = request.form['apellido']
    documento = request.form['documento']
    email = request.form['email']
    domicilio = request.form['domicilio']
    contrasena = request.form['contrasena']
    repetir_contrasena = request.form['repetir_contrasena']
    matricula = request.form['matricula']

    if Profesional.select().where(Profesional.email == email).exists() or Paciente.select().where(Paciente.email == email).exists():
        flash("❌ El email ya está registrado.", "error")
        return redirect(url_for('registrarse'))

    if contrasena != repetir_contrasena:
        flash("❌ Las contraseñas no coinciden.", "error")
        return redirect(url_for('registrarse'))

    profesional = Profesional.create(
        nombre=nombre,
        apellido=apellido,
        documento=documento,
        email=email,
        domicilio=domicilio,
        contrasena=contrasena,
        matricula=matricula
    )

    # Obtener especialidades seleccionadas y nueva especialidad
    especialidades_seleccionadas = request.form.getlist('especialidades')
    nueva_esp = request.form.get('nueva_especialidad')

    if nueva_esp:
        especialidades_seleccionadas.append(nueva_esp)

    # Asociar todas las especialidades al profesional
    for esp_nombre in especialidades_seleccionadas:
        especialidad, _ = Especialidad.get_or_create(nombre=esp_nombre)
        ProfesionalEspecialidad.get_or_create(profesional=profesional, especialidad=especialidad)

    flash("✅ Profesional registrado correctamente.", "success")
    return redirect(url_for('home'))

# -------------------
# Inicio de sesion
# -------------------
@app.route("/login_usuario", methods=["POST"])
def login_usuario():
    email = request.form['email']
    contrasena = request.form['contrasena']

    usuario = Paciente.get_or_none(Paciente.email == email, Paciente.contrasena == contrasena)
    tipo = 'paciente'

    if usuario:
        session['usuario_id'] = usuario.id
    else:
        usuario = Profesional.get_or_none(Profesional.email == email, Profesional.contrasena == contrasena)
        tipo = 'profesional'
        if usuario:
            session['usuario_id'] = usuario.id

    if usuario:
        session['tipo'] = tipo
        session['nombre'] = usuario.nombre
        session['apellido'] = usuario.apellido
        return redirect(url_for('home'))
    else:
        return "Email o contraseña incorrectos", 401

# -------------------
# Modificar datos
# -------------------
@app.route("/modificar_datos")
def modificar_datos():
    if 'usuario_id' not in session:
        return redirect(url_for('login'))
    
    tipo = session.get('tipo')
    usuario = Paciente.get_by_id(session['usuario_id']) if tipo == 'paciente' else Profesional.get_by_id(session['usuario_id'])

    perfil = None
    
    if tipo == 'profesional':
        especialidades = Especialidad.select()
        # Obtener las especialidades que el profesional ya tiene
        especialidad_actual = (
            ProfesionalEspecialidad
            .select()
            .where(ProfesionalEspecialidad.profesional == usuario)
            .first()
        )
        especialidad_actual_nombre = especialidad_actual.especialidad.nombre if especialidad_actual else None
        perfil, _ = PerfilProfesional.get_or_create(
            id=usuario.perfil_profesional.id if usuario.perfil_profesional else None
        )
    else:
        especialidades = []
        especialidad_actual_nombre = None
    return render_template("modificar_datos.html", usuario=usuario, tipo=tipo, especialidades=especialidades, especialidad_actual_nombre=especialidad_actual_nombre, perfil=perfil)

@app.route("/actualizar_datos", methods=["POST"])
def actualizar_datos():
    if 'usuario_id' not in session:
        return redirect(url_for('login'))

    tipo = session.get('tipo')
    usuario = Paciente.get_by_id(session['usuario_id']) if tipo == 'paciente' else Profesional.get_by_id(session['usuario_id'])

    usuario.nombre = request.form['nombre']
    usuario.apellido = request.form['apellido']
    usuario.email = request.form['email']

    if tipo == 'paciente':
        usuario.documento = request.form['documento']
        usuario.domicilio = request.form['domicilio']
        usuario.peso = float(request.form['peso']) if request.form.get('peso') else None
        usuario.altura = float(request.form['altura']) if request.form.get('altura') else None
        usuario.objetivos = request.form.get('objetivos')
    else:
        usuario.matricula = request.form['matricula']

        # === Actualizar especialidades ===
        especialidades_seleccionadas = request.form.getlist('especialidades')
        nueva_esp = request.form.get('nueva_especialidad')
        if nueva_esp:
            especialidades_seleccionadas.append(nueva_esp)

        ProfesionalEspecialidad.delete().where(ProfesionalEspecialidad.profesional == usuario).execute()

        for esp_nombre in especialidades_seleccionadas:
            especialidad, _ = Especialidad.get_or_create(nombre=esp_nombre)
            ProfesionalEspecialidad.get_or_create(profesional=usuario, especialidad=especialidad)

        # === Actualizar perfil profesional ===
        perfil, _ = PerfilProfesional.get_or_create(
            id=usuario.perfil_profesional.id if usuario.perfil_profesional else None
        )
        perfil.descripcion = request.form.get('descripcion')
        perfil.experiencia = request.form.get('experiencia')
        perfil.redes_sociales = request.form.get('redes_sociales')
        perfil.disponibilidad_horaria = request.form.get('disponibilidad_horaria')

        # Subida de imagen
        if 'imagen_perfil' in request.files:
            file = request.files['imagen_perfil']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)

                # Crear o actualizar perfil profesional
                perfil = usuario.perfil_profesional
                if perfil:
                    perfil.imagen_perfil = filename
                    perfil.save()
                else:
                    perfil = PerfilProfesional.create(imagen_perfil=filename)
                    usuario.perfil_profesional = perfil
                    usuario.save()

        perfil.save()
        usuario.perfil_profesional = perfil

    usuario.save()
    flash("✅ Datos actualizados correctamente.", "success")
    return redirect(url_for('home'))
# -------------------
# Cerrar sesion
# -------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('home'))

# -------------------
# Eliminar cuenta
# -------------------

@app.route("/eliminar_cuenta", methods=["POST"])
def eliminar_cuenta():
    if 'usuario_id' not in session:
        return jsonify({"success": False, "error": "No hay sesión activa."})

    data = request.get_json()
    contrasena = data.get('contrasena')
    tipo = session.get('tipo')

    usuario = (
        Paciente.get_by_id(session['usuario_id'])
        if tipo == 'paciente'
        else Profesional.get_by_id(session['usuario_id'])
    )

    # Validar contraseña
    if usuario.contrasena != contrasena:
        return jsonify({"success": False, "error": "Contraseña incorrecta."})

    # Eliminar cuenta
    usuario.delete_instance(recursive=True)
    session.clear()

    return jsonify({"success": True})

# -------------------
# Inicialización DB
# -------------------
if __name__ == "__main__":
    db.connect()
    # Crear tablas en el orden correcto
    db.create_tables([Paciente, Profesional, Especialidad, ProfesionalEspecialidad], safe=True)
    # Cargar especialidades base
    cargar_especialidades_base()
    app.run(debug=True)

