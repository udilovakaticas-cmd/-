from django.core.management.base import BaseCommand

from learning.models import Answer, Course, Lesson, Module, Question, Task, Test


class Command(BaseCommand):
    help = 'Создает демонстрационные курсы, уроки, задания и тесты'

    def handle(self, *args, **options):
        course, _ = Course.objects.get_or_create(
            title='Основы программирования на Python',
            defaults={
                'description': 'Курс знакомит детей с алгоритмами, переменными, условиями и циклами.',
                'age_min': 6,
                'age_max': 15,
                'is_active': True,
            }
        )

        modules_data = [
            {
                'title': 'Введение в алгоритмы',
                'description': 'Понятие алгоритма, последовательности действий и команд.',
                'order': 1,
                'difficulty': 1,
                'lessons': [
                    {
                        'title': 'Что такое алгоритм',
                        'content': (
                            'Алгоритм — это точное описание действий, которые нужно выполнить '
                            'для решения задачи. В программировании алгоритмы помогают компьютеру '
                            'выполнять команды в правильном порядке.'
                        ),
                        'tasks': [
                            {
                                'title': 'Составь алгоритм',
                                'description': 'Напиши порядок действий для запуска простой программы.',
                                'answer': 'открыть редактор, написать команду, запустить программу',
                                'difficulty': 1,
                            },
                            {
                                'title': 'Найди правильную последовательность',
                                'description': 'Что сначала: написать код или запустить программу?',
                                'answer': 'написать код',
                                'difficulty': 1,
                            },
                        ],
                    }
                ],
                'test': {
                    'title': 'Тест по алгоритмам',
                    'description': 'Проверка понимания базовых понятий алгоритмизации.',
                    'questions': [
                        {
                            'text': 'Что такое алгоритм?',
                            'correct': 'Последовательность действий для решения задачи',
                            'wrong': ['Картинка на экране', 'Ошибка в программе', 'Название компьютера'],
                        },
                        {
                            'text': 'Для чего нужен алгоритм?',
                            'correct': 'Чтобы описать порядок выполнения действий',
                            'wrong': ['Чтобы удалить файл', 'Чтобы заменить монитор', 'Чтобы выключить интернет'],
                        },
                        {
                            'text': 'Какой пример является алгоритмом?',
                            'correct': 'Рецепт приготовления блюда',
                            'wrong': ['Случайный набор букв', 'Цвет экрана', 'Название игры'],
                        },
                        {
                            'text': 'Что важно в алгоритме?',
                            'correct': 'Последовательность шагов',
                            'wrong': ['Размер монитора', 'Цвет мыши', 'Название папки'],
                        },
                        {
                            'text': 'Кто выполняет команды программы?',
                            'correct': 'Компьютер',
                            'wrong': ['Тетрадь', 'Стол', 'Окно'],
                        },
                    ],
                },
            },
            {
                'title': 'Переменные',
                'description': 'Хранение данных в программе и использование переменных.',
                'order': 2,
                'difficulty': 2,
                'lessons': [
                    {
                        'title': 'Что такое переменная',
                        'content': (
                            'Переменная — это именованное место для хранения данных. '
                            'В Python переменная создается при присваивании значения, например: age = 10.'
                        ),
                        'tasks': [
                            {
                                'title': 'Создай переменную',
                                'description': 'Напиши команду, которая создает переменную age со значением 10.',
                                'answer': 'age = 10',
                                'difficulty': 2,
                            },
                            {
                                'title': 'Переменная с именем',
                                'description': 'Напиши команду, которая сохраняет имя Masha в переменную name.',
                                'answer': 'name = "Masha"',
                                'difficulty': 2,
                            },
                        ],
                    }
                ],
                'test': {
                    'title': 'Тест по переменным',
                    'description': 'Проверка понимания переменных в Python.',
                    'questions': [
                        {
                            'text': 'Что такое переменная?',
                            'correct': 'Именованное место для хранения данных',
                            'wrong': ['Ошибка программы', 'Кнопка клавиатуры', 'Тип монитора'],
                        },
                        {
                            'text': 'Какая команда создает переменную age со значением 10?',
                            'correct': 'age = 10',
                            'wrong': ['10 = age', 'age == 10', 'print age 10'],
                        },
                        {
                            'text': 'Что хранит переменная name = "Anna"?',
                            'correct': 'Строку Anna',
                            'wrong': ['Число 10', 'Ошибку', 'Пустой файл'],
                        },
                        {
                            'text': 'Какой символ используется для присваивания значения?',
                            'correct': '=',
                            'wrong': ['+', '?', '#'],
                        },
                        {
                            'text': 'Можно ли менять значение переменной?',
                            'correct': 'Да',
                            'wrong': ['Нет', 'Только один раз в жизни', 'Только без компьютера'],
                        },
                    ],
                },
            },
            {
                'title': 'Условия',
                'description': 'Использование условий if для выбора действий в программе.',
                'order': 3,
                'difficulty': 2,
                'lessons': [
                    {
                        'title': 'Условный оператор if',
                        'content': (
                            'Условие позволяет программе выполнять разные действия в зависимости '
                            'от ситуации. В Python используется оператор if.'
                        ),
                        'tasks': [
                            {
                                'title': 'Проверка возраста',
                                'description': 'Напиши начало условия, которое проверяет, что age больше 10.',
                                'answer': 'if age > 10:',
                                'difficulty': 2,
                            },
                        ],
                    }
                ],
                'test': {
                    'title': 'Тест по условиям',
                    'description': 'Проверка понимания условного оператора.',
                    'questions': [
                        {
                            'text': 'Для чего используется if?',
                            'correct': 'Для выполнения действий по условию',
                            'wrong': ['Для создания картинки', 'Для выключения компьютера', 'Для удаления Python'],
                        },
                        {
                            'text': 'Как записать условие: если age больше 10?',
                            'correct': 'if age > 10:',
                            'wrong': ['if age < 10:', 'age if 10', 'print(age > 10)'],
                        },
                        {
                            'text': 'Что означает знак > ?',
                            'correct': 'Больше',
                            'wrong': ['Меньше', 'Равно', 'Неизвестно'],
                        },
                        {
                            'text': 'Что идет после строки if в Python?',
                            'correct': 'Блок команд с отступом',
                            'wrong': ['Случайное число', 'Название файла', 'Картинка'],
                        },
                        {
                            'text': 'Можно ли использовать else вместе с if?',
                            'correct': 'Да',
                            'wrong': ['Нет', 'Только в Scratch', 'Только без условий'],
                        },
                    ],
                },
            },
        ]

        for module_data in modules_data:
            module, _ = Module.objects.get_or_create(
                course=course,
                title=module_data['title'],
                defaults={
                    'description': module_data['description'],
                    'order_number': module_data['order'],
                    'difficulty_level': module_data['difficulty'],
                }
            )

            for lesson_data in module_data['lessons']:
                lesson, _ = Lesson.objects.get_or_create(
                    module=module,
                    title=lesson_data['title'],
                    defaults={
                        'content': lesson_data['content'],
                        'lesson_type': 'theory',
                        'order_number': 1,
                    }
                )

                for task_data in lesson_data['tasks']:
                    Task.objects.get_or_create(
                        lesson=lesson,
                        title=task_data['title'],
                        defaults={
                            'description': task_data['description'],
                            'expected_answer': task_data['answer'],
                            'difficulty_level': task_data['difficulty'],
                            'points': 10,
                            'recommended_time': 300,
                        }
                    )

            test_data = module_data['test']
            test, _ = Test.objects.get_or_create(
                module=module,
                title=test_data['title'],
                defaults={
                    'description': test_data['description'],
                    'adaptive_enabled': True,
                }
            )

            for question_data in test_data['questions']:
                question, _ = Question.objects.get_or_create(
                    test=test,
                    question_text=question_data['text'],
                    defaults={
                        'difficulty_level': module_data['difficulty'],
                        'question_type': 'single',
                        'points': 1,
                    }
                )

                Answer.objects.get_or_create(
                    question=question,
                    answer_text=question_data['correct'],
                    defaults={'is_correct': True}
                )

                for wrong_answer in question_data['wrong']:
                    Answer.objects.get_or_create(
                        question=question,
                        answer_text=wrong_answer,
                        defaults={'is_correct': False}
                    )

        self.stdout.write(self.style.SUCCESS('Демонстрационные данные успешно созданы.'))
