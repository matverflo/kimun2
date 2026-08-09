import os
import django
from django.utils import timezone
from datetime import timedelta

# Configurar django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kimun.settings')
django.setup()

from usuarios.models import Usuario
from cursos.models import Curso, Categoria, Clase, Material
from tareas.models import Tarea
from evaluaciones.models import Evaluacion, BancoPreguntas, Pregunta, Alternativa

def run():
    print("Iniciando creación de curso de prueba...")
    
    # 1. Obtener docente
    docente = Usuario.objects.filter(rol__in=['docente', 'admin']).first()
    if not docente:
        docente = Usuario.objects.create_user(
            username='docenteprueba',
            email='docente@test.com',
            password='password123',
            rol='docente',
            first_name='Juan',
            last_name='Docente'
        )
        print("Creado usuario docente de prueba.")

    # 2. Categoría
    cat, _ = Categoria.objects.get_or_create(
        nombre="Salud Geriátrica",
        defaults={'color': '#10b981', 'descripcion': 'Cursos de salud para el adulto mayor'}
    )

    # 3. Curso
    curso, created = Curso.objects.get_or_create(
        titulo="Atención Geriátrica Integral",
        defaults={
            'descripcion': '<p>Este es un <strong>curso completo</strong> de demostración para ver cómo quedan todos los elementos integrados en la plataforma.</p><p>Aprenderás sobre el manejo del adulto mayor, técnicas de cuidado y evaluación de casos clínicos complejos.</p>',
            'categoria': cat,
            'docente_creador': docente,
            'estado': 'publicado',
            'duracion_horas': 40,
            'fecha_limite': timezone.now() + timedelta(days=30)
        }
    )

    if not created:
        print("El curso ya existe. Actualizando datos...")
        curso.estado = 'publicado'
        curso.save()
        curso.clases.all().delete()
        curso.materiales.all().delete()
        curso.tareas.all().delete()
        curso.evaluaciones.all().delete()
        curso.bancos_preguntas.all().delete()
    else:
        print("Curso creado.")

    # 4. Clases
    Clase.objects.create(
        curso=curso,
        titulo="Módulo 1: Introducción a la Geriatría",
        contenido="<h3>Bienvenido al Módulo 1</h3><p>En este módulo aprenderemos los conceptos básicos sobre el envejecimiento y las necesidades principales de los adultos mayores.</p><ul><li>Definición de geriatría</li><li>Cambios fisiológicos</li></ul>",
        orden=1
    )
    Clase.objects.create(
        curso=curso,
        titulo="Módulo 2: Manejo de Patologías Crónicas",
        contenido="<h3>Manejo de Patologías Crónicas</h3><p>Estudiaremos cómo tratar y cuidar a residentes con hipertensión, diabetes y demencia.</p>",
        orden=2
    )
    Clase.objects.create(
        curso=curso,
        titulo="Módulo 3: Cuidados Paliativos y Apoyo Emocional",
        contenido="<h3>Cuidados Paliativos</h3><p>Técnicas de acompañamiento emocional y manejo del dolor en etapas avanzadas.</p>",
        orden=3
    )
    print("Clases creadas.")

    # 5. Materiales
    Material.objects.create(
        curso=curso,
        titulo="Manual de Cuidados Geriátricos",
        tipo="pdf",
        url="https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"
    )
    Material.objects.create(
        curso=curso,
        titulo="Video Explicativo: Movilización de pacientes",
        tipo="video",
        url="https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    )
    print("Materiales creados.")

    # 6. Tareas
    Tarea.objects.create(
        curso=curso,
        titulo="Análisis de Caso Clínico",
        descripcion="Lea el caso adjunto y elabore un plan de cuidados para un paciente de 82 años con diabetes tipo II y movilidad reducida.",
        fecha_limite=timezone.now() + timedelta(days=15),
        puntaje_maximo=100,
        creado_por=docente
    )
    print("Tarea creada.")

    # 7. Evaluaciones
    evaluacion = Evaluacion.objects.create(
        curso=curso,
        titulo="Prueba Final: Atención Geriátrica",
        porcentaje_aprobacion=75,
        max_intentos=3,
        duracion_minutos=45
    )
    
    banco = BancoPreguntas.objects.create(
        nombre="Banco Atención Geriátrica",
        curso=curso,
        creado_por=docente
    )

    # 8. Preguntas
    p1 = Pregunta.objects.create(evaluacion=evaluacion, banco=banco, texto="¿Cuál de los siguientes no es un cambio fisiológico normal del envejecimiento?")
    Alternativa.objects.create(pregunta=p1, texto="Disminución de la masa muscular", es_correcta=False)
    Alternativa.objects.create(pregunta=p1, texto="Pérdida de la memoria severa", es_correcta=True)
    Alternativa.objects.create(pregunta=p1, texto="Disminución de la agudeza visual", es_correcta=False)
    Alternativa.objects.create(pregunta=p1, texto="Menor elasticidad de la piel", es_correcta=False)

    p2 = Pregunta.objects.create(evaluacion=evaluacion, banco=banco, texto="En pacientes postrados, la complicación más frecuente es:")
    Alternativa.objects.create(pregunta=p2, texto="Úlceras por presión", es_correcta=True)
    Alternativa.objects.create(pregunta=p2, texto="Artritis", es_correcta=False)
    Alternativa.objects.create(pregunta=p2, texto="Sordera", es_correcta=False)
    Alternativa.objects.create(pregunta=p2, texto="Ninguna de las anteriores", es_correcta=False)

    p3 = Pregunta.objects.create(evaluacion=evaluacion, banco=banco, texto="¿Qué escala se utiliza comúnmente para medir el riesgo de caídas?")
    Alternativa.objects.create(pregunta=p3, texto="Escala de Glasgow", es_correcta=False)
    Alternativa.objects.create(pregunta=p3, texto="Escala de Braden", es_correcta=False)
    Alternativa.objects.create(pregunta=p3, texto="Escala de Downton", es_correcta=True)

    print("Evaluación y preguntas creadas.")
    print("¡Curso de prueba generado exitosamente!")

if __name__ == '__main__':
    run()
