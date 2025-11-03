from peewee import *
from datetime import date
from database import db
from models.paciente import Paciente
from models.profesional import Profesional

class Notificacion(Model):
    idnotificacion = AutoField()
    mensaje = TextField()
    fecha_envio = DateField(default=date.today)
    leida = BooleanField(default=False)
    destinatario_usuario = ForeignKeyField(Paciente, null=True, backref='notificaciones')
    destinatario_profesional = ForeignKeyField(Profesional, null=True, backref='notificaciones')

    class Meta:
        database = db
        table_name = "notificaciones"

    def enviar(self):
        self.save()
        destinatario = self.destinatario_usuario or self.destinatario_profesional
        if destinatario:
            print(f"✅ Notificación enviada a {destinatario.nombre} {destinatario.apellido}: '{self.mensaje}'")
        else:
            print("✅ Notificación guardada (sin destinatario).")

    def marcar_leida(self):
        if not self.leida:
            self.leida = True
            self.save()
            print(f"✔️ Notificación #{self.idnotificacion} marcada como leída.")
        else:
            print("📘 La notificación ya estaba leída.")

