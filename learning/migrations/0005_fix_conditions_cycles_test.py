from django.db import migrations


QUESTIONS = [
    (
        'Что такое условие в Scratch?',
        [
            ('Проверка, выполняется ли правило', True),
            ('Название спрайта', False),
            ('Фон сцены', False),
            ('Кнопка сохранения проекта', False),
        ],
    ),
    (
        'Какой блок используют для повторения команд несколько раз?',
        [
            ('Повторить', True),
            ('Сказать', False),
            ('Сменить костюм', False),
            ('Остановить все', False),
        ],
    ),
    (
        'Что произойдет в блоке «если ... то», если условие ложное?',
        [
            ('Команды внутри блока не выполнятся', True),
            ('Проект удалится', False),
            ('Спрайт всегда исчезнет', False),
            ('Сцена сменится автоматически', False),
        ],
    ),
    (
        'Зачем нужен цикл «всегда»?',
        [
            ('Чтобы команды повторялись постоянно', True),
            ('Чтобы создать нового пользователя', False),
            ('Чтобы удалить все блоки', False),
            ('Чтобы открыть учебник', False),
        ],
    ),
    (
        'Как можно остановить повторение действий в программе?',
        [
            ('Добавить условие выхода или остановить скрипт', True),
            ('Переименовать спрайт', False),
            ('Выбрать другой фон', False),
            ('Увеличить размер сцены', False),
        ],
    ),
]


def fix_conditions_cycles_test(apps, schema_editor):
    Test = apps.get_model('learning', 'Test')
    Question = apps.get_model('learning', 'Question')
    Answer = apps.get_model('learning', 'Answer')

    test = Test.objects.filter(title='Тест: Условия и циклы').first()
    if test is None:
        return

    test.questions.all().delete()

    for question_text, answers in QUESTIONS:
        question = Question.objects.create(
            test=test,
            question_text=question_text,
            difficulty_level=3,
            question_type='single',
            points=1,
        )
        for answer_text, is_correct in answers:
            Answer.objects.create(
                question=question,
                answer_text=answer_text,
                is_correct=is_correct,
            )


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('learning', '0004_adaptive_demo_content'),
    ]

    operations = [
        migrations.RunPython(fix_conditions_cycles_test, noop_reverse),
    ]
