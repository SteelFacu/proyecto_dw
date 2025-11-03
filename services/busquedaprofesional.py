from peewee import fn
from models.profesional import Profesional
from models.especialidad import Especialidad
from models.profesionalespecialidad import ProfesionalEspecialidad

class BusquedaProfesional:
    @staticmethod
    def buscar_por_nombre(nombre: str):
        query = Profesional.select().where(
            (fn.LOWER(Profesional.nombre).contains(nombre.lower())) |
            (fn.LOWER(Profesional.apellido).contains(nombre.lower()))
        )
        return list(query)

    @staticmethod
    def buscar_por_especialidad(nombre_especialidad: str):
        query = (Profesional
                 .select()
                 .join(ProfesionalEspecialidad, on=(ProfesionalEspecialidad.profesional == Profesional.id_profesional))
                 .join(Especialidad, on=(ProfesionalEspecialidad.especialidad == Especialidad.idespecialidad))
                 .where(fn.LOWER(Especialidad.nombre).contains(nombre_especialidad.lower()))
                 )
        return list(query)
