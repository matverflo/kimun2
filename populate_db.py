import os
import django
from datetime import timedelta
from django.utils import timezone

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "kimun.settings")
django.setup()

from django.contrib.auth import get_user_model
from usuarios.models import AreaCargo
from cursos.models import Curso, Categoria, InscripcionCurso, Clase
from pacientes.models import Paciente, HitoClinico
from reportes.models import RegistroSesionArt33
from calendario.models import EventoCalendario, TipoEvento

Usuario = get_user_model()

def run():
    print("Limpiando DB...")
    EventoCalendario.objects.all().delete()
    RegistroSesionArt33.objects.all().delete()
    HitoClinico.objects.all().delete()
    Paciente.objects.all().delete()
    InscripcionCurso.objects.all().delete()
    Clase.objects.all().delete()
    Curso.objects.all().delete()
    Categoria.objects.all().delete()
    Usuario.objects.all().delete()
    AreaCargo.objects.all().delete()

    print("Creando Roles y Cargos...")
    cargo_admin = AreaCargo.objects.create(nombre="Administración", limite_pacientes=0)
    cargo_tens = AreaCargo.objects.create(nombre="TENS", limite_pacientes=5)
    cargo_enfermero = AreaCargo.objects.create(nombre="Enfermero/a", limite_pacientes=10)
    cargo_cuidador = AreaCargo.objects.create(nombre="Cuidador/a", limite_pacientes=4)

    print("Creando Usuarios...")
    admin = Usuario.objects.create_superuser('admin', 'admin@kimun.cl', 'admin123', rut='11111111-1', rol='admin', cargo=cargo_admin, first_name='Admin', last_name='Principal')
    
    colab1 = Usuario.objects.create_user('jlopez', 'jlopez@kimun.cl', 'colab123', rut='22222222-2', rol='colaborador', cargo=cargo_tens, first_name='Juan', last_name='López', especialidades_externas='Diplomado en Geriatría')
    colab2 = Usuario.objects.create_user('mrojas', 'mrojas@kimun.cl', 'colab123', rut='33333333-3', rol='colaborador', cargo=cargo_enfermero, first_name='María', last_name='Rojas', especialidades_externas='Manejo avanzado de heridas')
    colab3 = Usuario.objects.create_user('ptorres', 'ptorres@kimun.cl', 'colab123', rut='44444444-4', rol='colaborador', cargo=cargo_cuidador, first_name='Pedro', last_name='Torres', especialidades_externas='')

    print("Creando Pacientes y asignando colaboradores...")
    p1 = Paciente.objects.create(rut='55555555-5', nombre_completo='Carmen Silva', edad=82, nivel_dependencia='severa', patologias='Alzheimer, Hipertensión', requerimientos_especiales='Asistencia total para alimentación')
    p1.colaboradores.add(colab1, colab2)

    p2 = Paciente.objects.create(rut='66666666-6', nombre_completo='Luis Gómez', edad=75, nivel_dependencia='leve', patologias='Diabetes Mellitus Tipo 2', requerimientos_especiales='Control de insulina diario')
    p2.colaboradores.add(colab3)

    p3 = Paciente.objects.create(rut='77777777-7', nombre_completo='Rosa Paredes', edad=88, nivel_dependencia='postrado', patologias='Artrosis severa, Demencia Senil', requerimientos_especiales='Prevención de escaras')
    p3.colaboradores.add(colab1, colab3)

    print("Creando Hitos Clínicos...")
    now = timezone.now()
    HitoClinico.objects.create(paciente=p1, responsable=colab1, descripcion='Paciente presenta episodio de desorientación. Se aplican protocolos de calma y validación emocional. Se administra quetiapina 25mg SOS.', fecha=now - timedelta(days=2))
    HitoClinico.objects.create(paciente=p2, responsable=colab3, descripcion='HGT 110 mg/dL prepandrial. Paciente de buen ánimo y colaborador.', fecha=now - timedelta(days=1))
    HitoClinico.objects.create(paciente=p3, responsable=colab2, descripcion='Se realiza curación de úlcera por presión grado 2 en zona sacra. Tejido de granulación presente.', fecha=now - timedelta(hours=5))

    print("Creando Cursos Reales (Cortos)...")
    cat_clinica = Categoria.objects.create(nombre="Atención Clínica Integral", descripcion="Cursos sobre manejo de patologías frecuentes en ELEAM")
    cat_seguridad = Categoria.objects.create(nombre="Seguridad y Prevención", descripcion="Cursos orientados a la bioseguridad y prevención de riesgos")

    curso1 = Curso.objects.create(
        titulo="Manejo Avanzado de Trastornos Conductuales en Demencia", 
        descripcion="<p>Este curso proporciona herramientas prácticas para TENS y Cuidadores en el manejo de episodios de agitación y delirium en pacientes con demencia severa. Basado en el protocolo internacional de atención libre de sujeciones.</p>", 
        categoria=cat_clinica, docente_creador=admin, duracion_horas=20, estado='publicado'
    )
    Clase.objects.create(curso=curso1, titulo="Unidad 1: Diferenciación entre Delirium y Demencia", contenido="Contenido simulado sobre delirium...", orden=1)
    Clase.objects.create(curso=curso1, titulo="Unidad 2: Técnicas de Desescalada Verbal", contenido="Cómo hablarle al paciente...", orden=2)

    curso2 = Curso.objects.create(
        titulo="Prevención de Caídas e Insumos Ortopédicos", 
        descripcion="<p>En este curso corto aprenderás a evaluar el riesgo de caídas usando la escala de Downton y a configurar correctamente andadores y sillas de ruedas en los pasillos de la residencia.</p>", 
        categoria=cat_seguridad, docente_creador=admin, duracion_horas=10, estado='publicado'
    )
    Clase.objects.create(curso=curso2, titulo="Unidad 1: Escala de Downton aplicada", contenido="Variables y puntajes...", orden=1)

    curso3 = Curso.objects.create(
        titulo="Actualización en Reanimación Cardiopulmonar (RCP) Básico", 
        descripcion="<p>Curso obligatorio anual para todo el personal clínico de ELEAM Hualpén. Reanimación solo con las manos y uso de DEA.</p>", 
        categoria=cat_clinica, docente_creador=admin, duracion_horas=5, estado='publicado'
    )
    Clase.objects.create(curso=curso3, titulo="Unidad Única: Secuencia CAB y DEA", contenido="Compresiones a 100 lpm...", orden=1)

    print("Creando Inscripciones...")
    # Completed (colab1 hizo el curso de demencia)
    InscripcionCurso.objects.create(
        usuario=colab1, curso=curso1, estado='completado', 
        fecha_asignacion=now - timedelta(days=60),
        fecha_inicio_real=now - timedelta(days=18),
        fecha_termino=now - timedelta(days=5),
        fecha_limite=now - timedelta(days=2)
    )
    # In progress (colab1 esta haciendo prevencion de caidas)
    InscripcionCurso.objects.create(
        usuario=colab1, curso=curso2, estado='en_progreso', 
        fecha_asignacion=now - timedelta(days=10),
        fecha_inicio_real=now - timedelta(days=5),
        fecha_limite=now + timedelta(days=20)
    )
    # Assigned (Not started) (RCP obligatorio recien asignado a todos)
    InscripcionCurso.objects.create(usuario=colab1, curso=curso3, estado='asignado', fecha_limite=now + timedelta(days=14))
    InscripcionCurso.objects.create(usuario=colab2, curso=curso3, estado='asignado', fecha_limite=now + timedelta(days=14))
    InscripcionCurso.objects.create(usuario=colab3, curso=curso3, estado='en_progreso', fecha_inicio_real=now - timedelta(hours=2), fecha_limite=now + timedelta(days=14))

    # FORZAR FECHAS DE ASIGNACIÓN IGNORANDO AUTO_NOW_ADD
    InscripcionCurso.objects.filter(estado='completado').update(
        fecha_asignacion=now - timedelta(days=20)
    )
    InscripcionCurso.objects.filter(estado='en_progreso').update(
        fecha_asignacion=now - timedelta(days=10)
    )
    InscripcionCurso.objects.filter(estado='asignado').update(
        fecha_asignacion=now - timedelta(days=1)
    )

    print("Creando Eventos de Calendario...")
    EventoCalendario.objects.create(
        titulo=f"Inicio Curso: {curso3.titulo}",
        descripcion="Inicio oficial de la actualización obligatoria de RCP.",
        tipo=TipoEvento.CURSO_START,
        fecha_inicio=now, fecha_fin=now + timedelta(hours=1),
        curso=curso3, creado_por=admin, color="#10b981"
    )
    EventoCalendario.objects.create(
        titulo=f"Cierre Curso: {curso2.titulo}",
        descripcion="Último día para entregar las evaluaciones del curso de caídas.",
        tipo=TipoEvento.CURSO_END,
        fecha_inicio=now + timedelta(days=20), fecha_fin=now + timedelta(days=20, hours=23),
        curso=curso2, creado_por=admin, color="#ef4444"
    )
    EventoCalendario.objects.create(
        titulo="Simulacro de Evacuación",
        descripcion="Simulacro general para todo el personal de ELEAM Hualpén. Asistencia obligatoria.",
        tipo=TipoEvento.EVENTO_GENERAL,
        fecha_inicio=now + timedelta(days=5, hours=10), fecha_fin=now + timedelta(days=5, hours=11),
        creado_por=admin, color="#f59e0b"
    )
    
    print("Creando Registros de Auditoría Art. 33...")
    RegistroSesionArt33.objects.create(usuario=colab1, modulo_visitado=curso1.titulo, fecha_entrada=now - timedelta(hours=2), fecha_salida=now - timedelta(hours=1, minutes=30), direccion_ip='192.168.1.5')
    RegistroSesionArt33.objects.create(usuario=colab2, modulo_visitado=curso3.titulo, fecha_entrada=now - timedelta(hours=5), fecha_salida=now - timedelta(hours=3), direccion_ip='192.168.1.10')

    print("¡Datos de prueba enriquecidos creados exitosamente!")

if __name__ == '__main__':
    run()
