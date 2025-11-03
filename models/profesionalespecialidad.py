from peewee import *
from database import db
from models.profesional import Profesional
from models.especialidad import Especialidad

class ProfesionalEspecialidad(Model):
    profesional = ForeignKeyField(Profesional, backref='profesional_especialidades')
    especialidad = ForeignKeyField(Especialidad, backref='especialidad_profesionales')

    class Meta:
        database = db
        table_name = "profesional_especialidad"
        primary_key = CompositeKey('profesional', 'especialidad')
