from peewee import *
from database import db

class PerfilProfesional(Model):
    descripcion = TextField(null=True)
    experiencia = TextField(null=True)
    redes_sociales = TextField(null=True)
    imagen_perfil = CharField(max_length=255, null=True)
    disponibilidad_horaria = CharField(max_length=100, null=True)

    class Meta:
        database = db
        table_name = "perfiles_profesionales"

    def personalizar_perfil(self, descripcion, experiencia, redes_sociales, imagen_perfil=None, disponibilidad_horaria=None):
        self.descripcion = descripcion
        self.experiencia = experiencia
        self.redes_sociales = redes_sociales
        if imagen_perfil:
            self.imagen_perfil = imagen_perfil
        if disponibilidad_horaria:
            self.disponibilidad_horaria = disponibilidad_horaria
        self.save()
        print("✅ Perfil actualizado correctamente.")

    def ver_perfil(self):
        print("=== Perfil Profesional ===")
        print(f"Descripción: {self.descripcion or '-'}")
        print(f"Experiencia: {self.experiencia or '-'}")
        print(f"Redes Sociales: {self.redes_sociales or '-'}")
        print(f"Imagen de Perfil: {self.imagen_perfil or '-'}")
        print(f"Disponibilidad Horaria: {self.disponibilidad_horaria or '-'}")

