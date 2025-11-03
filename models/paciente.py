from peewee import *
from models.persona import Persona
from database import db

class Paciente(Persona):
    peso = FloatField(null=True)
    altura = FloatField(null=True)
    objetivos = TextField(null=True)

    class Meta:
        database = db
        table_name = "pacientes"

    def solicitar_contacto(self, profesional):
        print(f"El paciente {self.nombre} ha solicitado contacto con {profesional.nombre}.")

    def agregar_turno(self, turno):
        if not hasattr(self, 'historial_turnos'):
            self.historial_turnos = []
        self.historial_turnos.append(turno)
        print(f"Turno agregado al paciente {self.nombre}.")

    def __str__(self):
        return f"{self.nombre} {self.apellido} | Peso: {self.peso or '-'} kg | Altura: {self.altura or '-'} m"
