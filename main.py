from database import db
from models.persona import Persona
from models.profesional import Profesional
from models.paciente import Paciente
from models.perfilprofesional import PerfilProfesional
from models.especialidad import Especialidad
from models.profesionalespecialidad import ProfesionalEspecialidad
from models.comentario import Comentario
from models.notificacion import Notificacion
from models.solicitudcontacto import SolicitudContacto

def cargar_especialidades_base():
    especialidades_base = [
        {"nombre": "Nutrición Deportiva", "descripcion": "Enfocada en el rendimiento físico y deportivo."},
        {"nombre": "Nutrición Clínica", "descripcion": "Tratamiento nutricional de enfermedades crónicas."},
        {"nombre": "Nutrición Infantil", "descripcion": "Atención especializada en niños y adolescentes."},
        {"nombre": "Nutrición Vegetariana", "descripcion": "Planificación de dietas basadas en plantas."}
    ]
    for esp in especialidades_base:
        Especialidad.get_or_create(nombre=esp["nombre"], defaults={"descripcion": esp["descripcion"]})


# Crear todas las tablas necesarias en el orden correcto
with db:
    db.create_tables([
        Persona,                 # si existe como clase base
        Paciente,
        Profesional,
        PerfilProfesional,
        Especialidad,
        ProfesionalEspecialidad,  # la tabla intermedia va después
        Comentario,
        Notificacion,
        SolicitudContacto
    ])

print("✅ Todas las tablas se han creado correctamente.")