import os
import django
from django.utils import timezone
from datetime import timedelta
import random

# Configurar django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kimun.settings')
django.setup()

from usuarios.models import Usuario
from cursos.models import Curso, Categoria, Clase, Material, InscripcionCurso
from tareas.models import Tarea
from evaluaciones.models import Evaluacion, BancoPreguntas, Pregunta, Alternativa

def run():
    print("Iniciando creación de curso profesional...")
    
    # 1. Obtener docente
    docente = Usuario.objects.filter(rol__in=['docente', 'admin']).first()
    if not docente:
        docente = Usuario.objects.create_user(
            username='docentepro',
            email='profesor@kimun.cl',
            password='password123',
            rol='docente',
            first_name='Dra. María',
            last_name='Fernández'
        )

    # 2. Categoría
    cat, _ = Categoria.objects.get_or_create(
        nombre="Especialización Geriátrica",
        defaults={'color': '#8b5cf6', 'descripcion': 'Formación avanzada en cuidados de personas mayores.'}
    )

    # 3. Curso
    curso_titulo = "Atención Especializada en Alzheimer y Demencias"
    curso, created = Curso.objects.get_or_create(
        titulo=curso_titulo,
        defaults={
            'descripcion': '''
            <h3>Presentación del Curso</h3>
            <p>El aumento de la esperanza de vida ha traído consigo un incremento en la prevalencia de enfermedades neurodegenerativas. Este curso integral proporciona a los profesionales y cuidadores las herramientas necesarias para enfrentar los desafíos diarios que supone el cuidado de un paciente con Alzheimer u otras formas de demencia.</p>
            <p><strong>Objetivos Principales:</strong></p>
            <ul>
                <li>Comprender la neurobiología básica del Alzheimer y su progresión clínica.</li>
                <li>Desarrollar estrategias de comunicación efectiva con pacientes que presentan deterioro cognitivo.</li>
                <li>Implementar técnicas de manejo no farmacológico para trastornos conductuales.</li>
                <li>Aplicar protocolos de seguridad y prevención de accidentes en el entorno del residente.</li>
            </ul>
            <p>A través de módulos teóricos y casos clínicos prácticos, el participante adquirirá competencias fundamentales para mejorar significativamente la calidad de vida de los residentes, respetando su dignidad y fomentando su autonomía en las etapas tempranas, y proporcionando cuidados paliativos de excelencia en las etapas avanzadas.</p>
            ''',
            'categoria': cat,
            'docente_creador': docente,
            'estado': 'publicado',
            'duracion_horas': 60,
            'fecha_limite': timezone.now() + timedelta(days=90)
        }
    )

    # Limpiar datos antiguos si el curso ya existía para regenerarlos
    if not created:
        curso.clases.all().delete()
        curso.materiales.all().delete()
        curso.tareas.all().delete()
        curso.evaluaciones.all().delete()
        curso.bancos_preguntas.all().delete()
    
    # Inscribir a TODOS los usuarios existentes para que puedan hacer las evaluaciones y tareas
    for usuario in Usuario.objects.all():
        InscripcionCurso.objects.get_or_create(
            usuario=usuario,
            curso=curso,
            defaults={'estado': 'asignado'}
        )
    print("Usuarios inscritos correctamente.")

    # 4. Clases (Módulos detallados)
    clases_data = [
        {
            "titulo": "Módulo 1: Fundamentos Neurológicos de las Demencias",
            "contenido": """
            <h3>1.1 Introducción a las Enfermedades Neurodegenerativas</h3>
            <p>La demencia no es una enfermedad específica, sino un término general que describe una amplia gama de síntomas asociados con el deterioro de la memoria u otras habilidades de pensamiento.</p>
            <h4>Tipos más comunes:</h4>
            <ul>
                <li><strong>Enfermedad de Alzheimer:</strong> Representa del 60% al 80% de los casos.</li>
                <li><strong>Demencia Vascular:</strong> Ocurre después de un accidente cerebrovascular.</li>
                <li><strong>Demencia con Cuerpos de Lewy:</strong> Caracterizada por fluctuaciones cognitivas y alucinaciones.</li>
                <li><strong>Demencia Frontotemporal:</strong> Afecta principalmente la personalidad y el lenguaje.</li>
            </ul>
            <p>Comprender la diferencia fisiológica entre el envejecimiento normal y el patológico es el primer paso para brindar un cuidado adecuado.</p>
            """
        },
        {
            "titulo": "Módulo 2: Técnicas de Comunicación Efectiva",
            "contenido": """
            <h3>2.1 Barreras de Comunicación</h3>
            <p>A medida que la enfermedad avanza, los pacientes pierden la capacidad de articular palabras y comprender discursos complejos. Es vital adaptar nuestra forma de interactuar.</p>
            <h4>Estrategias clave:</h4>
            <ul>
                <li><strong>Contacto visual y postura:</strong> Manténgase al nivel de los ojos del paciente.</li>
                <li><strong>Tono de voz:</strong> Use un tono calmado, amigable y reconfortante. Evite hablar como si fuera un niño.</li>
                <li><strong>Instrucciones simples:</strong> Dé instrucciones de un solo paso ("Por favor, toma la cuchara").</li>
                <li><strong>Validación emocional:</strong> Si el paciente está buscando a su madre fallecida, no discuta los hechos. Valide su sentimiento de añoranza y desvíe suavemente la atención.</li>
            </ul>
            """
        },
        {
            "titulo": "Módulo 3: Manejo de Trastornos Conductuales",
            "contenido": """
            <h3>3.1 El Enfoque ABC (Antecedente, Comportamiento, Consecuencia)</h3>
            <p>Todo comportamiento tiene un significado. La agitación, la agresión o el vagabundeo suelen ser formas de comunicar una necesidad no satisfecha (dolor, hambre, aburrimiento, miedo).</p>
            <p><strong>Pasos para la intervención:</strong></p>
            <ol>
                <li><strong>A (Antecedente):</strong> ¿Qué ocurrió justo antes del comportamiento? ¿Había mucho ruido? ¿Era la hora del baño?</li>
                <li><strong>B (Behavior/Comportamiento):</strong> Describa el comportamiento de forma objetiva.</li>
                <li><strong>C (Consecuencia):</strong> ¿Qué pasó después? ¿Cómo reaccionó el entorno?</li>
            </ol>
            <p>Modificando los antecedentes, podemos prevenir la mayoría de los episodios de agitación sin recurrir a fármacos.</p>
            """
        },
        {
            "titulo": "Módulo 4: Nutrición e Hidratación",
            "contenido": """
            <h3>4.1 Desafíos Alimentarios en Etapas Avanzadas</h3>
            <p>La pérdida de peso y la deshidratación son riesgos graves en etapas medias y avanzadas.</p>
            <h4>Adaptaciones del Entorno:</h4>
            <ul>
                <li>Usar vajilla de colores contrastantes (ej. plato rojo sobre mantel blanco) para ayudar con la agudeza visual y percepción de profundidad.</li>
                <li>Ofrecer alimentos tipo "finger food" (que se comen con la mano) cuando el uso de cubiertos se vuelve difícil.</li>
                <li>Mantener una rutina estricta de hidratación programada.</li>
            </ul>
            """
        },
        {
            "titulo": "Módulo 5: Cuidado del Cuidador (Prevención del Síndrome de Burnout)",
            "contenido": """
            <h3>5.1 El Desgaste Profesional</h3>
            <p>El cuidado continuo de pacientes con demencia es física y emocionalmente agotador. El síndrome del cuidador quemado (Burnout) afecta gravemente la calidad del cuidado y la salud del profesional.</p>
            <h4>Signos de alarma:</h4>
            <ul>
                <li>Agotamiento físico extremo y problemas de sueño.</li>
                <li>Irritabilidad y pérdida de empatía hacia los residentes.</li>
                <li>Aislamiento social y síntomas depresivos.</li>
            </ul>
            <p><strong>Autocuidado:</strong> Es fundamental establecer límites claros, utilizar redes de apoyo y aplicar técnicas de manejo de estrés diario.</p>
            """
        }
    ]

    for idx, c_data in enumerate(clases_data, 1):
        Clase.objects.create(
            curso=curso,
            titulo=c_data['titulo'],
            contenido=c_data['contenido'],
            orden=idx
        )
    print("Clases creadas.")

    # 5. Materiales
    Material.objects.create(
        curso=curso,
        titulo="Guía Clínica MINSAL: Manejo de Demencias",
        tipo="pdf",
        url="https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"
    )
    Material.objects.create(
        curso=curso,
        titulo="Protocolo de Prevención de Caídas",
        tipo="pdf",
        url="https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"
    )
    Material.objects.create(
        curso=curso,
        titulo="Charla TED: Entendiendo el mundo del Alzheimer",
        tipo="video",
        url="https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    )
    print("Materiales creados.")

    # 6. Tareas
    Tarea.objects.create(
        curso=curso,
        titulo="Trabajo Práctico 1: Plan de Comunicación",
        descripcion="""
        <strong>Instrucciones:</strong><br>
        Seleccione a un paciente/residente que se encuentre en etapa moderada de demencia.<br>
        1. Describa brevemente sus principales dificultades de comunicación (lenguaje expresivo vs comprensivo).<br>
        2. Elabore un plan de 5 estrategias específicas que implementará la próxima semana para facilitar su rutina de aseo matutino.<br>
        3. Suba su documento en formato PDF o Word.
        """,
        fecha_limite=timezone.now() + timedelta(days=10),
        puntaje_maximo=100,
        creado_por=docente
    )

    Tarea.objects.create(
        curso=curso,
        titulo="Análisis de Caso Clínico: Síntomas Psicológicos y Conductuales",
        descripcion="""
        <strong>Caso de Estudio: Don Arturo</strong><br>
        Don Arturo (78 años, Alzheimer etapa moderada) se muestra muy agitado todos los días alrededor de las 17:00 hrs. Exige que lo dejen salir porque "tiene que ir a buscar a sus hijos al colegio" (sus hijos tienen más de 40 años). Cuando el personal le explica que sus hijos son adultos, se frustra y se vuelve agresivo verbalmente.<br><br>
        <strong>Pregunta:</strong> Aplicando la técnica de Terapia de Validación, ¿cómo redactaría usted el diálogo ideal para manejar esta situación y desescalar la agresividad de Don Arturo?<br>
        <em>Extensión máxima: 500 palabras.</em>
        """,
        fecha_limite=timezone.now() + timedelta(days=20),
        puntaje_maximo=100,
        creado_por=docente
    )
    print("Tareas creadas.")

    # 7. Evaluaciones
    banco = BancoPreguntas.objects.create(
        nombre="Banco Demencias y Alzheimer",
        curso=curso,
        creado_por=docente
    )

    eval_intermedia = Evaluacion.objects.create(
        curso=curso,
        titulo="Prueba Intermedia: Módulos 1 y 2",
        porcentaje_aprobacion=70,
        max_intentos=3,
        duracion_minutos=30
    )

    eval_final = Evaluacion.objects.create(
        curso=curso,
        titulo="Evaluación Final Integradora",
        porcentaje_aprobacion=80,
        max_intentos=0, # Sin límite
        duracion_minutos=60
    )

    # 8. Preguntas - Intermedia
    p1 = Pregunta.objects.create(evaluacion=eval_intermedia, banco=banco, texto="El Alzheimer se clasifica como una demencia de tipo:")
    Alternativa.objects.create(pregunta=p1, texto="Vascular", es_correcta=False)
    Alternativa.objects.create(pregunta=p1, texto="Secundaria a traumatismo", es_correcta=False)
    Alternativa.objects.create(pregunta=p1, texto="Neurodegenerativa primaria", es_correcta=True)
    Alternativa.objects.create(pregunta=p1, texto="Infecciosa", es_correcta=False)

    p2 = Pregunta.objects.create(evaluacion=eval_intermedia, banco=banco, texto="¿Qué porcentaje aproximado de las demencias corresponde a la Enfermedad de Alzheimer?")
    Alternativa.objects.create(pregunta=p2, texto="10% al 20%", es_correcta=False)
    Alternativa.objects.create(pregunta=p2, texto="30% al 40%", es_correcta=False)
    Alternativa.objects.create(pregunta=p2, texto="60% al 80%", es_correcta=True)
    Alternativa.objects.create(pregunta=p2, texto="Más del 95%", es_correcta=False)

    p3 = Pregunta.objects.create(evaluacion=eval_intermedia, banco=banco, texto="Si un residente pregunta por un familiar fallecido creyendo que está vivo, la acción recomendada es:")
    Alternativa.objects.create(pregunta=p3, texto="Recordarle amablemente que su familiar falleció para orientarlo a la realidad.", es_correcta=False)
    Alternativa.objects.create(pregunta=p3, texto="Validar la emoción subyacente y distraer la atención hacia un tema positivo.", es_correcta=True)
    Alternativa.objects.create(pregunta=p3, texto="Ignorar la pregunta y salir de la habitación.", es_correcta=False)
    Alternativa.objects.create(pregunta=p3, texto="Administrar sedantes de inmediato.", es_correcta=False)

    p4 = Pregunta.objects.create(evaluacion=eval_intermedia, banco=banco, texto="Al hablar con un paciente con demencia moderada, el cuidador debe:")
    Alternativa.objects.create(pregunta=p4, texto="Usar oraciones largas para explicar el contexto.", es_correcta=False)
    Alternativa.objects.create(pregunta=p4, texto="Elevar el volumen de voz como si le estuviera gritando.", es_correcta=False)
    Alternativa.objects.create(pregunta=p4, texto="Aproximarse por la espalda para no asustarlo.", es_correcta=False)
    Alternativa.objects.create(pregunta=p4, texto="Hacer contacto visual, usar un tono calmado y oraciones cortas.", es_correcta=True)

    # Preguntas - Final
    p5 = Pregunta.objects.create(evaluacion=eval_final, banco=banco, texto="En el modelo ABC para manejo de conducta, la 'A' representa:")
    Alternativa.objects.create(pregunta=p5, texto="Alzheimer", es_correcta=False)
    Alternativa.objects.create(pregunta=p5, texto="Antecedente (lo que ocurre antes de la conducta)", es_correcta=True)
    Alternativa.objects.create(pregunta=p5, texto="Agitación", es_correcta=False)
    Alternativa.objects.create(pregunta=p5, texto="Amnesia", es_correcta=False)

    p6 = Pregunta.objects.create(evaluacion=eval_final, banco=banco, texto="¿Cuál de las siguientes intervenciones NO es adecuada para el momento de la alimentación en etapa avanzada?")
    Alternativa.objects.create(pregunta=p6, texto="Usar platos de colores contrastantes con la mesa.", es_correcta=False)
    Alternativa.objects.create(pregunta=p6, texto="Presentar múltiples platos al mismo tiempo para que el paciente elija.", es_correcta=True)
    Alternativa.objects.create(pregunta=p6, texto="Ofrecer alimentos que puedan comerse con los dedos si no pueden usar cubiertos.", es_correcta=False)
    Alternativa.objects.create(pregunta=p6, texto="Mantener un ambiente tranquilo, sin ruidos estridentes o televisión.", es_correcta=False)

    p7 = Pregunta.objects.create(evaluacion=eval_final, banco=banco, texto="El 'Síndrome de Burnout' o desgaste del cuidador se caracteriza por:")
    Alternativa.objects.create(pregunta=p7, texto="Agotamiento extremo, despersonalización y baja realización personal.", es_correcta=True)
    Alternativa.objects.create(pregunta=p7, texto="Un exceso de empatía que lleva al cuidador a llorar todo el día.", es_correcta=False)
    Alternativa.objects.create(pregunta=p7, texto="Mejora en la capacidad de memoria del cuidador.", es_correcta=False)
    Alternativa.objects.create(pregunta=p7, texto="Curación espontánea sin necesidad de intervención psicológica.", es_correcta=False)

    p8 = Pregunta.objects.create(evaluacion=eval_final, banco=banco, texto="¿Cómo debe reaccionar si el paciente se niega rotundamente a bañarse?")
    Alternativa.objects.create(pregunta=p8, texto="Obligarlo usando la fuerza, la higiene es primero.", es_correcta=False)
    Alternativa.objects.create(pregunta=p8, texto="No volver a intentar bañarlo por el resto de la semana.", es_correcta=False)
    Alternativa.objects.create(pregunta=p8, texto="Investigar si el baño está frío o le da miedo resbalar, e intentar más tarde con una aproximación suave.", es_correcta=True)
    Alternativa.objects.create(pregunta=p8, texto="Regañarlo por su comportamiento infantil.", es_correcta=False)

    print("Evaluaciones y banco de preguntas creados.")
    print("¡Curso profesional generado exitosamente y todos los usuarios fueron inscritos!")

if __name__ == '__main__':
    run()
