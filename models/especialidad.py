from peewee import *
from database import db

class Especialidad(Model):
    idespecialidad = AutoField()
    nombre = CharField(max_length=100)
    descripcion = TextField(null=True)

    class Meta:
        database = db
        table_name = "especialidades"

    def __str__(self):
        return f"{self.nombre} - {self.descripcion or '-'}"

    def ver_detalle(self):
        print("=== Detalle de Especialidad ===")
        print(f"ID: {self.idespecialidad}")
        print(f"Nombre: {self.nombre}")
        print(f"Descripción: {self.descripcion}")

    def modificar_especialidad(self, nombre: str, descripcion: str):
        self.nombre = nombre
        self.descripcion = descripcion
        self.save()
        print("✅ Especialidad modificada correctamente.")

    def ver_profesionales(self):
        profesionales = list(self.profesionales)  # backref desde ProfesionalEspecialidad via join
        if not profesionales:
            print(f"Por ahora no hay profesionales registrados en {self.nombre}.")
            return []
        print(f"=== Profesionales en {self.nombre} ===")
        for prof in profesionales:
            print(f"- {prof.nombre} {prof.apellido}")
        return profesionales
