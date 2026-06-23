from django.db import migrations


LEVELS = {
    1: {
        'label': 'начальный',
        'module': 'Адаптивная практика Scratch: старт',
        'lesson': 'Стартовый уровень Scratch',
        'lesson_content': 'Повторение базовых действий: запуск проекта, выбор спрайта, сцена и простые команды.',
        'tasks': [
            ('Запусти проект и добавь спрайт', 'Открой Scratch, добавь нового спрайта и запусти проект зеленым флагом.'),
            ('Смени фон сцены', 'Выбери новый фон сцены и сохрани проект.'),
            ('Переименуй спрайт', 'Переименуй главный спрайт и проверь, что он отображается на сцене.'),
        ],
        'questions': [
            ('Что запускает проект в Scratch?', [('Зеленый флаг', True), ('Красный круг', False), ('Корзина', False), ('Клавиша Esc', False)]),
            ('Что такое спрайт?', [('Объект или персонаж проекта', True), ('Пароль пользователя', False), ('Название папки', False), ('Фон рабочего стола', False)]),
            ('Для чего нужна сцена?', [('Для размещения фона и спрайтов', True), ('Для удаления файлов', False), ('Для входа в аккаунт', False), ('Для печати текста', False)]),
        ],
    },
    2: {
        'label': 'средний',
        'module': 'Адаптивная практика Scratch: действия',
        'lesson': 'Средний уровень Scratch',
        'lesson_content': 'Закрепление событий, движения, условий и простых циклов.',
        'tasks': [
            ('Добавь управление клавишами', 'Сделай так, чтобы спрайт двигался вправо и влево по нажатию клавиш.'),
            ('Создай условие касания края', 'Добавь условие: если спрайт касается края, он меняет направление.'),
            ('Добавь повторение движения', 'Используй цикл, чтобы спрайт повторял движение несколько раз.'),
        ],
        'questions': [
            ('Какой блок помогает повторять действия?', [('Повторять', True), ('Сказать', False), ('Сменить костюм', False), ('Ждать 1 секунду', False)]),
            ('Что проверяет условие в программе?', [('Выполнено ли заданное правило', True), ('Цвет фона рабочего стола', False), ('Название файла', False), ('Пароль ученика', False)]),
            ('Как запустить действие по нажатию клавиши?', [('Использовать событие клавиатуры', True), ('Удалить спрайт', False), ('Сменить язык браузера', False), ('Закрыть проект', False)]),
        ],
    },
    3: {
        'label': 'повышенный',
        'module': 'Адаптивная практика Scratch: проект',
        'lesson': 'Повышенный уровень Scratch',
        'lesson_content': 'Создание мини-проекта с очками, уровнями сложности и проверкой результата.',
        'tasks': [
            ('Добавь счетчик очков', 'Создай переменную Очки и увеличивай ее при выполнении действия.'),
            ('Сделай переход уровня', 'Добавь условие: если очков больше 10, появляется сообщение о новом уровне.'),
            ('Усложни мини-игру', 'Добавь препятствие и опиши, как оно влияет на результат игрока.'),
        ],
        'questions': [
            ('Для чего нужна переменная в Scratch?', [('Для хранения значения, например очков', True), ('Для удаления сцены', False), ('Для входа в систему', False), ('Для смены браузера', False)]),
            ('Как можно повысить сложность игры?', [('Добавить новые условия и препятствия', True), ('Удалить все команды', False), ('Оставить один фон', False), ('Скрыть зеленый флаг', False)]),
            ('Что лучше сделать перед завершением проекта?', [('Проверить работу и исправить ошибки', True), ('Удалить спрайты', False), ('Закрыть проект без сохранения', False), ('Сменить пароль', False)]),
        ],
    },
}


def create_adaptive_content(apps, schema_editor):
    Course = apps.get_model('learning', 'Course')
    Module = apps.get_model('learning', 'Module')
    Lesson = apps.get_model('learning', 'Lesson')
    Task = apps.get_model('learning', 'Task')
    Test = apps.get_model('learning', 'Test')
    Question = apps.get_model('learning', 'Question')
    Answer = apps.get_model('learning', 'Answer')

    course = Course.objects.filter(title__icontains='Scratch').first()
    if course is None:
        course = Course.objects.create(
            title='Основы программирования в Scratch',
            description='Курс с адаптивными заданиями и тестами по Scratch.',
            age_min=6,
            age_max=15,
            is_active=True,
        )

    for level, data in LEVELS.items():
        module, _ = Module.objects.get_or_create(
            course=course,
            title=data['module'],
            defaults={
                'description': f'Адаптивный модуль: {data["label"]} уровень.',
                'order_number': 80 + level,
                'difficulty_level': level,
            },
        )
        module.difficulty_level = level
        module.save(update_fields=['difficulty_level'])

        lesson, _ = Lesson.objects.get_or_create(
            module=module,
            title=data['lesson'],
            defaults={
                'content': data['lesson_content'],
                'lesson_type': 'adaptive',
                'order_number': 1,
            },
        )

        for task_index, (title, description) in enumerate(data['tasks'], start=1):
            Task.objects.get_or_create(
                lesson=lesson,
                title=title,
                defaults={
                    'description': description,
                    'difficulty_level': level,
                    'expected_answer': 'готово',
                    'points': 10 + level * 5,
                    'recommended_time': 300 + level * 120,
                },
            )

        test, _ = Test.objects.get_or_create(
            module=module,
            title=f'Адаптивный тест Scratch: {data["label"]} уровень',
            defaults={
                'description': f'Вопросы подобраны для уровня: {data["label"]}.',
                'adaptive_enabled': True,
            },
        )
        test.adaptive_enabled = True
        test.save(update_fields=['adaptive_enabled'])

        for question_text, answers in data['questions']:
            question, _ = Question.objects.get_or_create(
                test=test,
                question_text=question_text,
                defaults={
                    'difficulty_level': level,
                    'question_type': 'single',
                    'points': 1,
                },
            )
            question.difficulty_level = level
            question.save(update_fields=['difficulty_level'])

            for answer_text, is_correct in answers:
                answer, _ = Answer.objects.get_or_create(
                    question=question,
                    answer_text=answer_text,
                    defaults={'is_correct': is_correct},
                )
                if answer.is_correct != is_correct:
                    answer.is_correct = is_correct
                    answer.save(update_fields=['is_correct'])


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('learning', '0003_assignedtask'),
    ]

    operations = [
        migrations.RunPython(create_adaptive_content, noop_reverse),
    ]
