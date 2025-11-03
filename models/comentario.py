from peewee import *
from datetime import date
from database import db
from models.paciente import Paciente
from models.profesional import Profesional

class Comentario(Model):
    idcomentario = AutoField()
    texto = TextField()
    valoracion = IntegerField()
    fecha = DateField(default=date.today)

    # Usamos las clases directamente, no strings
    usuario = ForeignKeyField(Paciente, backref='comentarios')
    profesional = ForeignKeyField(Profesional, backref='comentarios')

    class Meta:
        database = db
        table_name = "comentarios"

    # --- Métodos ---
    def publicar_comentario(self):
        """Guarda el comentario en la base de datos."""
        self.save()
        print(f"✅ Comentario publicado por {self.usuario.nombre} {self.usuario.apellido} "
              f"sobre {self.profesional.nombre} {self.profesional.apellido}.")

    def editar_comentario(self, nuevo_texto: str = None, nueva_valoracion: int = None):
        """Permite modificar el texto o la valoración del comentario."""
        if nuevo_texto:
            self.texto = nuevo_texto
        if nueva_valoracion is not None:
            if 1 <= nueva_valoracion <= 10:
                self.valoracion = nueva_valoracion
            else:
                print("⚠️ La valoración debe estar entre 1 y 10.")
        self.save()
        print("✏️ Comentario editado correctamente.")

    def eliminar_comentario(self):
        """Eliminación lógica del comentario."""
        self.texto = "[Comentario eliminado]"
        self.valoracion = 0
        self.save()
        print(f"🗑️ Comentario eliminado de {self.usuario.nombre} sobre {self.profesional.nombre}.")

    def __str__(self):
        return f"[{self.fecha}] {self.usuario.nombre} ({self.valoracion}/10): {self.texto}"
