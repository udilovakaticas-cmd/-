from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from learning.models import (
    Answer,
    Course,
    Lesson,
    Module,
    Question,
    Recommendation,
    StudentProfile,
    StudentProgress,
    Task,
    TaskResult,
    Test,
    TestResult,
    TutorProfile,
)


AVATARS = ['avatar-1', 'avatar-2', 'avatar-3', 'avatar-4', 'avatar-5', 'avatar-6']
FIRST_NAMES = ['Анна', 'Дима', 'Саша', 'Миша', 'Игорь', 'Кристина', 'Мария', 'Артем', 'Полина', 'Кирилл', 'Ева', 'Максим', 'София', 'Никита', 'Алиса', 'Егор']
LAST_NAMES = ['Петрова', 'Иванов', 'Кузнецов', 'Соколов', 'Санников', 'Сергеева', 'Орлова', 'Морозов', 'Смирнова', 'Васильев', 'Федорова', 'Алексеев']

COURSE_DATA = [
    {
        'title': 'Основы программирования в Scratch',
        'description': 'Курс знакомит детей с визуальным программированием, спрайтами, сценой, событиями, циклами и простыми интерактивными проектами.',
        'age': (6, 9),
        'modules': [
            ('Знакомство со Scratch', 'Сцена, спрайты и запуск проекта', ['Открой Scratch и добавь нового спрайта на сцену.', 'Измени фон сцены на любой городской пейзаж.', 'Переименуй спрайт в Герой и сохрани проект.', 'Запусти проект с помощью зеленого флага.']),
            ('Спрайты и сцена', 'Движение персонажа и работа с координатами', ['Сделай так, чтобы спрайт переместился на 10 шагов.', 'Добавь команду поворота персонажа вправо.', 'Настрой начальное положение спрайта в центре сцены.', 'Создай короткую анимацию движения персонажа.']),
            ('Условия и циклы', 'Повторение команд и проверка условий', ['Добавь цикл повторения для движения спрайта.', 'Создай условие касания края сцены.', 'Сделай так, чтобы персонаж менял направление у края.']),
            ('Мини-проект', 'Создание простой интерактивной игры', ['Создай игру, где герой собирает предмет.', 'Добавь счет очков при касании предмета.', 'Добавь сообщение о завершении игры.']),
        ],
    },
    {
        'title': 'Python для начинающих',
        'description': 'Курс помогает освоить алгоритмы, переменные, ввод и вывод данных, условия, циклы и простые программы на Python.',
        'age': (10, 15),
        'modules': [
            ('Алгоритмы', 'Последовательность действий и структура программы', ['Запиши алгоритм запуска программы в правильном порядке.', 'Определи первый шаг в задаче вычисления суммы.', 'Разбей задачу покупки билета на отдельные действия.', 'Составь алгоритм проверки домашнего задания.']),
            ('Переменные', 'Хранение данных и присваивание значений', ['Создай переменную age со значением 10.', 'Создай переменную name со значением Anna.', 'Запиши команду вывода значения переменной score.', 'Измени значение переменной level на 2.']),
            ('Условия', 'Оператор if и выбор действия', ['Запиши условие: если age больше 10.', 'Добавь ветку else для случая неправильного ответа.', 'Составь условие проверки количества баллов.']),
            ('Циклы', 'Повторение действий в программе', ['Напиши цикл for для чисел от 1 до 5.', 'Создай цикл while для повторения попыток.', 'Объясни, когда цикл должен завершиться.']),
        ],
    },
    {
        'title': 'Создание игр',
        'description': 'Курс посвящен игровым правилам, персонажам, очкам, уровням, событиям и логике простых игровых проектов.',
        'age': (9, 15),
        'modules': [
            ('Игровая идея', 'Цель игры, правила и победа', ['Опиши цель игры одним предложением.', 'Придумай условие победы для игрока.', 'Определи, что будет считаться проигрышем.', 'Запиши три основных правила игры.']),
            ('Персонажи', 'Герой, препятствия и предметы', ['Создай главного героя игры.', 'Добавь препятствие для персонажа.', 'Опиши предмет, который дает очки.', 'Придумай действие при столкновении с врагом.']),
            ('Очки и уровни', 'Счет, сложность и переходы', ['Добавь счетчик очков.', 'Опиши условие перехода на следующий уровень.', 'Увеличь сложность после набора очков.']),
            ('Финальный проект', 'Сборка игры из готовых механик', ['Собери экран начала игры.', 'Добавь экран победы.', 'Проверь игру и исправь одну ошибку.']),
        ],
    },
    {
        'title': 'Веб-разработка',
        'description': 'Курс знакомит с HTML, CSS, структурой страницы, блоками, ссылками, изображениями и простыми веб-интерфейсами.',
        'age': (11, 15),
        'modules': [
            ('HTML-структура', 'Заголовки, абзацы и списки', ['Создай заголовок h1 для страницы.', 'Добавь абзац с описанием проекта.', 'Создай маркированный список из трех пунктов.', 'Добавь ссылку на главную страницу.']),
            ('CSS-оформление', 'Цвет, отступы, шрифты и блоки', ['Задай цвет фона для блока.', 'Добавь внутренний отступ карточке.', 'Сделай кнопку с рамкой.', 'Укажи размер шрифта для заголовка.']),
            ('Макет страницы', 'Шапка, основной блок и карточки', ['Размести логотип в шапке.', 'Создай три карточки преимуществ.', 'Добавь навигационное меню.']),
            ('Мини-сайт', 'Сборка простой страницы', ['Создай страницу о курсе.', 'Добавь блок контактов.', 'Проверь отображение страницы в браузере.']),
        ],
    },
    {
        'title': 'Робототехника и алгоритмы',
        'description': 'Курс показывает, как алгоритмы используются для управления исполнителем, датчиками, движением и командами робота.',
        'age': (7, 12),
        'modules': [
            ('Команды робота', 'Движение вперед, поворот и остановка', ['Запиши команду движения робота вперед.', 'Добавь команду поворота направо.', 'Составь маршрут из трех команд.', 'Добавь команду остановки.']),
            ('Датчики', 'Получение сигналов от окружающей среды', ['Опиши, для чего нужен датчик касания.', 'Выбери действие при обнаружении препятствия.', 'Добавь проверку расстояния до объекта.', 'Запиши реакцию робота на сигнал датчика.']),
            ('Маршруты', 'Пошаговое движение по схеме', ['Составь маршрут до цели.', 'Добавь поворот на перекрестке.', 'Определи короткий путь.']),
            ('Проект робота', 'Робот выполняет полезную задачу', ['Опиши задачу робота-помощника.', 'Составь алгоритм работы робота.', 'Проверь алгоритм на ошибку.']),
        ],
    },
    {
        'title': 'Компьютерная грамотность',
        'description': 'Курс помогает безопасно работать с компьютером, файлами, папками, браузером и образовательными сервисами.',
        'age': (6, 10),
        'modules': [
            ('Работа с компьютером', 'Мышь, клавиатура и рабочий стол', ['Открой нужную программу с рабочего стола.', 'Создай новую папку для проекта.', 'Переименуй файл с заданием.', 'Закрой лишнее окно программы.']),
            ('Файлы и папки', 'Хранение и поиск материалов', ['Сохрани файл в папку Уроки.', 'Найди файл по названию.', 'Перемести изображение в папку проекта.', 'Удалить лишнюю копию файла.']),
            ('Интернет-безопасность', 'Логины, пароли и личные данные', ['Выбери безопасный пароль.', 'Определи, какие данные нельзя сообщать незнакомым людям.', 'Объясни, зачем выходить из аккаунта.']),
            ('Образовательные сервисы', 'Вход, задания и результаты', ['Войди в учебный сервис.', 'Открой задание по теме.', 'Проверь результат выполнения.']),
        ],
    },
]

QUESTION_BANK = {
    'Scratch': [
        ('Что нужно нажать, чтобы запустить проект в Scratch?', 'Зеленый флаг', ['Красный круг', 'Клавишу Esc', 'Корзину']),
        ('Что такое спрайт?', 'Объект или персонаж проекта', ['Фон рабочего стола', 'Пароль пользователя', 'Название папки']),
        ('Для чего используется сцена?', 'Для размещения спрайтов и фона', ['Для удаления файлов', 'Для печати текста', 'Для настройки интернета']),
        ('Какая команда повторяет действия?', 'Повторять', ['Сказать', 'Ждать', 'Сменить костюм']),
        ('Что происходит при касании края?', 'Можно изменить направление движения', ['Закрывается браузер', 'Удаляется проект', 'Меняется пароль']),
    ],
    'Python': [
        ('Что такое переменная?', 'Имя для хранения данных', ['Ошибка в программе', 'Кнопка на клавиатуре', 'Цвет текста']),
        ('Как создать переменную age со значением 10?', 'age = 10', ['10 = age', 'age == 10', 'print age 10']),
        ('Для чего используется if?', 'Для выполнения действий по условию', ['Для создания папки', 'Для выключения экрана', 'Для удаления Python']),
        ('Какой оператор сравнивает “больше”?', '>', ['=', '#', '+']),
        ('Что делает цикл?', 'Повторяет действия', ['Меняет монитор', 'Стирает файл', 'Открывает браузер']),
    ],
    'Игры': [
        ('Что является целью игры?', 'Действие, к которому стремится игрок', ['Размер монитора', 'Цвет клавиатуры', 'Имя файла']),
        ('Что такое условие победы?', 'Правило завершения игры успехом', ['Случайный звук', 'Пустая строка', 'Название папки']),
        ('Для чего нужен счет?', 'Для фиксации результата игрока', ['Для изменения пароля', 'Для выключения игры', 'Для удаления уровня']),
        ('Что такое препятствие?', 'Объект, мешающий игроку', ['Кнопка браузера', 'Файл на диске', 'Название курса']),
        ('Зачем тестировать игру?', 'Чтобы найти и исправить ошибки', ['Чтобы удалить персонажа', 'Чтобы закрыть проект', 'Чтобы сменить монитор']),
    ],
    'Web': [
        ('Для чего используется HTML?', 'Для структуры веб-страницы', ['Для зарядки ноутбука', 'Для удаления браузера', 'Для смены пароля']),
        ('Какой тег задает главный заголовок?', '<h1>', ['<img>', '<br>', '<input>']),
        ('Для чего используется CSS?', 'Для оформления страницы', ['Для хранения паролей', 'Для выключения сайта', 'Для удаления текста']),
        ('Что такое ссылка?', 'Элемент для перехода на другую страницу', ['Кнопка питания', 'Папка проекта', 'Цвет блока']),
        ('Что такое карточка интерфейса?', 'Отдельный блок с информацией', ['Ошибка сервера', 'Название монитора', 'Пустой файл']),
    ],
    'Робот': [
        ('Что такое команда робота?', 'Действие, которое должен выполнить робот', ['Цвет корпуса', 'Название компьютера', 'Пароль']),
        ('Для чего нужен датчик?', 'Для получения информации об окружающей среде', ['Для удаления проекта', 'Для смены имени', 'Для рисования фона']),
        ('Что такое маршрут?', 'Последовательность движения к цели', ['Случайная картинка', 'Папка с файлами', 'Звук уведомления']),
        ('Что делает команда поворота?', 'Меняет направление движения', ['Создает пароль', 'Удаляет датчик', 'Выключает экран']),
        ('Зачем проверять алгоритм робота?', 'Чтобы найти ошибку в действиях', ['Чтобы заменить стол', 'Чтобы скрыть файл', 'Чтобы закрыть браузер']),
    ],
    'Компьютер': [
        ('Что такое файл?', 'Объект для хранения данных', ['Кнопка мыши', 'Часть стола', 'Зарядное устройство']),
        ('Для чего нужна папка?', 'Для хранения и упорядочивания файлов', ['Для смены пароля', 'Для выключения экрана', 'Для удаления браузера']),
        ('Какой пароль безопаснее?', 'Сложный пароль из букв и цифр', ['12345', 'qwerty', 'имя пользователя']),
        ('Почему нужно выходить из аккаунта?', 'Чтобы защитить личные данные', ['Чтобы сломать сайт', 'Чтобы удалить курс', 'Чтобы выключить звук']),
        ('Что нельзя сообщать незнакомым людям?', 'Личные данные и пароль', ['Название любимого цвета', 'Тему урока', 'Название программы']),
    ],
}


def course_key(title):
    if 'Scratch' in title:
        return 'Scratch'
    if 'Python' in title:
        return 'Python'
    if 'игр' in title:
        return 'Игры'
    if 'Веб' in title:
        return 'Web'
    if 'Робот' in title:
        return 'Робот'
    return 'Компьютер'


class Command(BaseCommand):
    help = 'Наполняет базу демонстрационными данными для диплома: 128 пользователей, 6 курсов, 84 задания, 24 теста.'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true', help='Удалить учебный контент и неадминистративных пользователей перед заполнением.')

    def handle(self, *args, **options):
        if options['reset']:
            Recommendation.objects.all().delete()
            StudentProgress.objects.all().delete()
            TaskResult.objects.all().delete()
            TestResult.objects.all().delete()
            Course.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()

        admin = self.ensure_admin()
        tutors = self.ensure_tutors()
        students = self.ensure_students(tutors)
        courses = self.ensure_courses()
        self.ensure_progress(students, courses)

        self.stdout.write(self.style.SUCCESS('База наполнена демонстрационными данными.'))
        self.stdout.write(f'Пользователи: {User.objects.count()}')
        self.stdout.write(f'Курсы: {Course.objects.count()}')
        self.stdout.write(f'Задания: {Task.objects.count()}')
        self.stdout.write(f'Тесты: {Test.objects.count()}')
        self.stdout.write(f'Администратор: {admin.username} / 123456789')

    def ensure_admin(self):
        admin, _ = User.objects.get_or_create(username='admin', defaults={'email': 'admin@mail.ru', 'first_name': 'Администратор', 'is_staff': True, 'is_superuser': True})
        admin.email = 'admin@mail.ru'
        admin.is_staff = True
        admin.is_superuser = True
        admin.set_password('123456789')
        admin.save()
        return admin

    def ensure_tutors(self):
        tutors = []
        for index in range(12):
            user, _ = User.objects.get_or_create(username=f'tutor{index + 1:02d}', defaults={'email': f'tutor{index + 1:02d}@kiberone.local', 'first_name': FIRST_NAMES[index % len(FIRST_NAMES)], 'last_name': LAST_NAMES[(index + 3) % len(LAST_NAMES)]})
            user.set_password('123456789')
            user.save()
            TutorProfile.objects.get_or_create(user=user, defaults={'specialization': 'Программирование'})
            tutors.append(user)
        return tutors

    def ensure_students(self, tutors):
        target_students = 128 - User.objects.filter(is_superuser=True).count() - len(tutors)
        students = []
        for index in range(target_students):
            user, _ = User.objects.get_or_create(username=f'student{index + 1:03d}', defaults={'email': f'student{index + 1:03d}@kiberone.local', 'first_name': FIRST_NAMES[index % len(FIRST_NAMES)], 'last_name': LAST_NAMES[index % len(LAST_NAMES)]})
            user.set_password('123456789')
            user.save()
            profile, _ = StudentProfile.objects.get_or_create(user=user, defaults={'age': 6 + index % 10, 'avatar': AVATARS[index % len(AVATARS)], 'current_level': 1 + index % 3, 'total_score': 20 + index % 80, 'tutor': tutors[index % len(tutors)]})
            profile.age = 6 + index % 10
            profile.avatar = profile.avatar or AVATARS[index % len(AVATARS)]
            profile.tutor = tutors[index % len(tutors)]
            profile.save()
            students.append(profile)
        return students

    def ensure_courses(self):
        courses = []
        task_number = 0
        for course_index, data in enumerate(COURSE_DATA):
            age_min, age_max = data['age']
            course, _ = Course.objects.get_or_create(title=data['title'], defaults={'description': data['description'], 'age_min': age_min, 'age_max': age_max, 'is_active': True})
            course.description = data['description']
            course.age_min = age_min
            course.age_max = age_max
            course.is_active = True
            course.save()
            courses.append(course)

            for module_index, (module_title, lesson_content, task_descriptions) in enumerate(data['modules']):
                module, _ = Module.objects.get_or_create(course=course, title=module_title, defaults={'description': lesson_content, 'order_number': module_index + 1, 'difficulty_level': min(module_index + 1, 3)})
                module.description = lesson_content
                module.order_number = module_index + 1
                module.difficulty_level = min(module_index + 1, 3)
                module.save()

                lesson, _ = Lesson.objects.get_or_create(module=module, title=f'Урок {module_index + 1}. {module_title}', defaults={'content': lesson_content, 'lesson_type': 'theory', 'order_number': 1})
                lesson.content = lesson_content
                lesson.order_number = 1
                lesson.save()

                for local_index, description in enumerate(task_descriptions):
                    task_number += 1
                    Task.objects.get_or_create(lesson=lesson, title=f'Задание {task_number}. {description}', defaults={'description': description, 'difficulty_level': min(module_index + 1, 3), 'expected_answer': 'готово', 'points': 10, 'recommended_time': 300})

                test, _ = Test.objects.get_or_create(module=module, title=f'Тест: {module_title}', defaults={'description': f'Проверка знаний по теме «{module_title}».', 'adaptive_enabled': True})
                bank = QUESTION_BANK[course_key(data['title'])]
                for question_text, correct, wrong_answers in bank:
                    question, _ = Question.objects.get_or_create(test=test, question_text=question_text, defaults={'difficulty_level': min(module_index + 1, 3), 'question_type': 'single', 'points': 1})
                    Answer.objects.get_or_create(question=question, answer_text=correct, defaults={'is_correct': True})
                    for wrong in wrong_answers:
                        Answer.objects.get_or_create(question=question, answer_text=wrong, defaults={'is_correct': False})
        return courses

    def ensure_progress(self, students, courses):
        tests = list(Test.objects.select_related('module').all())
        for index, student in enumerate(students[:60]):
            course = courses[index % len(courses)]
            module = course.modules.order_by('order_number').first()
            if module:
                StudentProgress.objects.update_or_create(student=student, course=course, module=module, defaults={'status': 'in_progress', 'progress_percent': 40 + index % 61})
                Recommendation.objects.get_or_create(student=student, module=module, recommendation_text='Рекомендуется закрепить материал и выполнить практическое задание.')
        for index, student in enumerate(students[:30]):
            test = tests[index % len(tests)]
            percent = [40, 65, 80, 90, 100][index % 5]
            TestResult.objects.get_or_create(student=student, test=test, defaults={'score': int(percent / 20), 'percent_result': percent, 'difficulty_before': 1 + index % 3, 'difficulty_after': 1 + (index + 1) % 3})
