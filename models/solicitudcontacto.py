from peewee import *
from datetime import date
from database import db
from models.paciente import Paciente
from models.profesional import Profesional
from models.notificacion import Notificacion

class SolicitudContacto(Model):
    idsolicitud = AutoField()
    usuario = ForeignKeyField(Paciente, backref='solicitudes')
    profesional = ForeignKeyField(Profesional, backref='solicitudes')
    estado = CharField(default="pendiente")
    fecha_solicitud = DateField(default=date.today)

    class Meta:
        database = db
        table_name = "solicitudes_contacto"

    def enviar_solicitud(self):
        self.save()
        # crear notificaciones separadas
        from models.notificacion import Notificacion
        Notificacion.create(
            mensaje=f"Tu solicitud al profesional {self.profesional.nombre} fue enviada.",
            destinatario_usuario=self.usuario
        )
        Notificacion.create(
            mensaje=f"El paciente {self.usuario.nombre} te envió una solicitud.",
            destinatario_profesional=self.profesional
        )
        print(f"📨 Solicitud enviada a {self.profesional.nombre} {self.profesional.apellido}")

    def actualizar_estado(self, nuevo_estado: str):
        self.estado = nuevo_estado
        self.save()
        from models.notificacion import Notificacion
        Notificacion.create(
            mensaje=f"Tu solicitud al profesional {self.profesional.nombre} fue '{self.estado}'.",
            destinatario_usuario=self.usuario
        )
        print(f"🔄 Estado actualizado a: {self.estado}")