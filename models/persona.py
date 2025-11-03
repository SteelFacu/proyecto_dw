from peewee import *
from database import db

class Persona(Model):
    nombre = CharField(max_length=100)
    apellido = CharField(max_length=100)
    documento = CharField(max_length=20, unique=True)
    domicilio = CharField(max_length=200)
    email = CharField(max_length=100, null=True, unique=False)
    contrasena = CharField(max_length=100, null=True)

    class Meta:
        database = db
        abstract = True

    def __str__(self):
        return f"{self.nombre} {self.apellido} - DNI: {self.documento}"

    def mostrar_datos(self):
        return {
            "Nombre": self.nombre,
            "Apellido": self.apellido,
            "Documento": self.documento,
            "Domicilio": self.domicilio,
            "Email": self.email
        }

    # NOTA: estos métodos manipulan el objeto en memoria; si quieres persistir, llamá a .save()
    def registrar(self):
        print(f"{self.nombre} {self.apellido} registrado con email {self.email}")

    def iniciar_sesion(self, email, contrasena):
        if self.email == email and self.contrasena == contrasena:
            self.sesion_iniciada = True
            print(f"Inicio de sesión exitoso para {self.nombre}")
            return True
        else:
            print("Error: Email o contraseña incorrectos")
            return False

    def cerrar_sesion(self):
        if getattr(self, 'sesion_iniciada', False):
            self.sesion_iniciada = False
            print(f"{self.nombre} cerró sesión.")
        else:
            print("No hay sesión iniciada")

    def modificar_datos(self, nombre=None, apellido=None, email=None, domicilio=None):
        if nombre: self.nombre = nombre
        if apellido: self.apellido = apellido
        if email: self.email = email
        if domicilio: self.domicilio = domicilio
        self.save()
        print("Datos modificados correctamente")

    def eliminar_cuenta(self):
        # si querés eliminación física:
        # self.delete_instance()
        # por ahora dejamos mensaje
        print(f"La cuenta de {self.nombre} {self.apellido} ha sido eliminada.")

