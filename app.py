from flask import Flask, render_template, request, redirect, url_for, session, flash
from models.paciente import Paciente
from models.profesional import Profesional
from models.especialidad import Especialidad
from models.profesionalespecialidad import ProfesionalEspecialidad
from database import db
from main import cargar_especialidades_base  # Importamos la función desde main.py

app = Flask(__name__)
app.secret_key = "clave_secreta_para_sesiones"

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
    return render_template("nutricionistas.html", usuario=usuario, tipo=tipo)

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
# Registro de Profesional (múltiples especialidades + nueva)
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
# Login unificado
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
    else:
        especialidades = []
        especialidad_actual_nombre = None
    return render_template("modificar_datos.html", usuario=usuario, tipo=tipo, especialidades=especialidades, especialidad_actual_nombre=especialidad_actual_nombre)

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
        # Actualizar especialidades
        especialidades_seleccionadas = request.form.getlist('especialidades')
        nueva_esp = request.form.get('nueva_especialidad')
        if nueva_esp:
            especialidades_seleccionadas.append(nueva_esp)

        # Limpiar las anteriores
        ProfesionalEspecialidad.delete().where(ProfesionalEspecialidad.profesional == usuario).execute()

        # Guardar nuevas
        for esp_nombre in especialidades_seleccionadas:
            especialidad, _ = Especialidad.get_or_create(nombre=esp_nombre)
            ProfesionalEspecialidad.get_or_create(profesional=usuario, especialidad=especialidad)

    usuario.save()
    flash("✅ Datos actualizados correctamente.", "success")
    return redirect(url_for('home'))

# -------------------
# Logout
# -------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('home'))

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