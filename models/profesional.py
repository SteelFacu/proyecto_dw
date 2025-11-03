from peewee import *
from typing import List
from models.persona import Persona
from models.perfilprofesional import PerfilProfesional  # importar la clase directamente
from models.especialidad import Especialidad
from database import db

class Profesional(Persona):
    matricula = CharField(max_length=50)
    perfil_profesional = ForeignKeyField(PerfilProfesional, null=True, backref='profesionales')  # usar la clase, no string

    class Meta:
        database = db
        table_name = "profesionales"

    def __str__(self):
        return f"{self.nombre} {self.apellido} | Matrícula: {self.matricula}"

    def agregar_especialidad(self, especialidad):
        from models.profesionalespecialidad import ProfesionalEspecialidad
        ProfesionalEspecialidad.get_or_create(profesional=self, especialidad=especialidad)
        print(f"✅ {self.nombre} agregado a la especialidad {especialidad.nombre}")

    def listar_especialidades(self):
        from models.profesionalespecialidad import ProfesionalEspecialidad
        return [rel.especialidad for rel in ProfesionalEspecialidad.select().where(ProfesionalEspecialidad.profesional == self)]

    def actualizar_perfil(self, descripcion, experiencia, redes_sociales, imagen_perfil="", disponibilidad_horaria=""):
        if not self.perfil_profesional:
            # Crear un perfil nuevo si no existe
            perfil = PerfilProfesional.create(
                descripcion=descripcion,
                experiencia=experiencia,
                redes_sociales=redes_sociales,
                imagen_perfil=imagen_perfil,
                disponibilidad_horaria=disponibilidad_horaria
            )
            self.perfil_profesional = perfil
            self.save()
        else:
            self.perfil_profesional.personalizar_perfil(
                descripcion, experiencia, redes_sociales, imagen_perfil, disponibilidad_horaria
            )

    def ver_perfil(self):
        if self.perfil_profesional:
            self.perfil_profesional.ver_perfil()
        else:
            print("No tiene perfil profesional definido.")
