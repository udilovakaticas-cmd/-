from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import (
    Answer,
    AssignedTask,
    Course,
    Lesson,
    Module,
    Question,
    StudentProfile,
    StudentProgress,
    Task,
    Test,
    TestResult,
    TutorProfile,
)


class LearningWorkflowTests(TestCase):
    def setUp(self):
        self.tutor_user = User.objects.create_user(
            username='tutor',
            password='123456789',
            first_name='Мария',
        )
        TutorProfile.objects.create(user=self.tutor_user)

        self.student_user = User.objects.create_user(
            username='student',
            password='123456789',
            first_name='Анна',
            email='student@example.com',
        )
        self.student = StudentProfile.objects.create(
            user=self.student_user,
            age=10,
            tutor=self.tutor_user,
        )

        self.course = Course.objects.create(
            title='Основы Scratch',
            description='Курс для проверки',
        )
        self.module = Module.objects.create(
            course=self.course,
            title='Знакомство со Scratch',
            order_number=1,
            difficulty_level=1,
        )
        self.lesson = Lesson.objects.create(
            module=self.module,
            title='Урок 1',
            content='Материал урока',
        )
        self.task = Task.objects.create(
            lesson=self.lesson,
            title='Практика',
            description='Выполнить упражнение',
            expected_answer='готово',
        )
        self.test = Test.objects.create(
            module=self.module,
            title='Тест',
            description='Проверка знаний',
        )
        self.question = Question.objects.create(
            test=self.test,
            question_text='Что запускает проект?',
        )
        self.correct_answer = Answer.objects.create(
            question=self.question,
            answer_text='Зеленый флаг',
            is_correct=True,
        )
        Answer.objects.create(
            question=self.question,
            answer_text='Красный круг',
            is_correct=False,
        )

    def test_registration_validates_password_confirmation_and_email(self):
        User.objects.create_user(
            username='existing',
            email='used@example.com',
            password='123456789',
        )

        response = self.client.post(reverse('register'), {
            'first_name': 'Иван',
            'last_name': 'Иванов',
            'username': 'new_student',
            'email': 'new@example.com',
            'password': '123456789',
            'password_confirm': '987654321',
            'role': 'student',
            'age': '10',
            'avatar': 'avatar-1',
        })
        self.assertContains(response, 'Пароли не совпадают')

        response = self.client.post(reverse('register'), {
            'first_name': 'Иван',
            'last_name': 'Иванов',
            'username': 'new_student',
            'email': 'used@example.com',
            'password': '123456789',
            'password_confirm': '123456789',
            'role': 'student',
            'age': '10',
            'avatar': 'avatar-1',
        })
        self.assertContains(response, 'Пользователь с таким email уже существует')

    def test_tutor_assigns_task_and_student_sees_it(self):
        self.client.login(username='tutor', password='123456789')
        response = self.client.post(reverse('dashboard'), {
            'student_id': str(self.student.id),
            'task_id': str(self.task.id),
            'comment': 'Повторить тему',
        })

        self.assertEqual(response.status_code, 200)
        self.assertTrue(AssignedTask.objects.filter(
            student=self.student,
            task=self.task,
            comment='Повторить тему',
        ).exists())
        self.assertContains(response, 'Задание назначено ученику')

        self.client.logout()
        self.client.login(username='student', password='123456789')
        response = self.client.get(reverse('dashboard'))
        self.assertContains(response, 'Назначено тьютором')
        self.assertContains(response, 'Повторить тему')

    def test_incomplete_test_is_not_saved(self):
        self.client.login(username='student', password='123456789')
        response = self.client.post(reverse('test_detail', args=[self.test.id]), {})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ответьте на все вопросы')
        self.assertFalse(TestResult.objects.filter(student=self.student).exists())

    def test_test_page_uses_step_by_step_questions(self):
        self.client.login(username='student', password='123456789')
        response = self.client.get(reverse('test_detail', args=[self.test.id]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-question-step="0"')
        self.assertContains(response, 'data-question-nav="0"')
        self.assertContains(response, 'id="test-next-btn"')
        self.assertContains(response, 'id="test-submit-btn"')
        self.assertContains(response, 'Отвечайте на вопросы по одному')

    def test_completed_lesson_is_highlighted_on_dashboard(self):
        Course.objects.exclude(id=self.course.id).update(is_active=False)
        self.client.login(username='student', password='123456789')
        response = self.client.post(reverse('lesson_detail', args=[self.lesson.id]))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(StudentProgress.objects.filter(
            student=self.student,
            lesson=self.lesson,
            status='completed',
            progress_percent=100,
        ).exists())

        response = self.client.get(reverse('dashboard'))
        self.assertContains(response, 'kid-topic-link completed')
        self.assertContains(response, 'изучено')

    def test_dashboard_shows_multiple_learning_directions(self):
        for title in ('Python для начинающих', 'Веб-разработка', 'Робототехника'):
            course = Course.objects.create(title=title, description='Demo direction')
            module = Module.objects.create(course=course, title=f'{title} module', order_number=1)
            Lesson.objects.create(module=module, title=f'{title} lesson', content='Demo lesson')

        self.client.login(username='student', password='123456789')
        response = self.client.get(reverse('dashboard'))

        self.assertContains(response, 'Python')
        self.assertContains(response, 'Веб-разработка')
        self.assertContains(response, 'Робототехника')

    def test_seeded_tests_do_not_repeat_question_texts(self):
        seen = set()
        duplicates = []

        for question in Question.objects.all():
            text = question.question_text.strip()
            if text in seen:
                duplicates.append(text)
            seen.add(text)

        self.assertEqual(duplicates, [])

    def test_adaptive_test_shows_questions_for_current_level(self):
        self.test.title = '\u0410\u0434\u0430\u043f\u0442\u0438\u0432\u043d\u044b\u0439 \u0442\u0435\u0441\u0442 Scratch: \u043d\u0430\u0447\u0430\u043b\u044c\u043d\u044b\u0439 \u0443\u0440\u043e\u0432\u0435\u043d\u044c'
        self.test.save(update_fields=['title'])
        self.question.difficulty_level = 1
        self.question.save(update_fields=['difficulty_level'])
        level_two_module = Module.objects.create(
            course=self.course,
            title='Адаптивный модуль среднего уровня',
            order_number=2,
            difficulty_level=2,
        )
        level_two_test = Test.objects.create(
            module=level_two_module,
            title='Адаптивный тест Scratch: средний уровень',
            description='Средний адаптивный тест',
            adaptive_enabled=True,
        )
        level_two_question = Question.objects.create(
            test=level_two_test,
            question_text='Средний уровень: какой блок повторяет действия?',
            difficulty_level=2,
        )
        Answer.objects.create(
            question=level_two_question,
            answer_text='Повторять',
            is_correct=True,
        )
        self.student.current_level = 2
        self.student.save(update_fields=['current_level'])

        self.client.login(username='student', password='123456789')
        response = self.client.get(reverse('test_detail', args=[self.test.id]))

        self.assertContains(response, 'Адаптивный режим включен')
        self.assertContains(response, 'Средний уровень: какой блок повторяет действия?')
        self.assertNotContains(response, 'Что запускает проект?')

    def test_topic_test_does_not_pull_questions_from_another_module(self):
        topic_module = Module.objects.create(
            course=self.course,
            title='Conditions and loops',
            order_number=3,
            difficulty_level=3,
        )
        topic_test = Test.objects.create(
            module=topic_module,
            title='Test: Conditions and loops',
            description='Topic test',
            adaptive_enabled=True,
        )
        Question.objects.create(
            test=topic_test,
            question_text='Topic question about loops',
            difficulty_level=3,
        )
        bank_module = Module.objects.create(
            course=self.course,
            title='Adaptive start',
            order_number=81,
            difficulty_level=1,
        )
        bank_test = Test.objects.create(
            module=bank_module,
            title='\u0410\u0434\u0430\u043f\u0442\u0438\u0432\u043d\u044b\u0439 \u0442\u0435\u0441\u0442 Scratch: \u043d\u0430\u0447\u0430\u043b\u044c\u043d\u044b\u0439 \u0443\u0440\u043e\u0432\u0435\u043d\u044c',
            adaptive_enabled=True,
        )
        Question.objects.create(
            test=bank_test,
            question_text='Question from first adaptive module',
            difficulty_level=1,
        )
        self.student.current_level = 1
        self.student.save(update_fields=['current_level'])

        self.client.login(username='student', password='123456789')
        response = self.client.get(reverse('test_detail', args=[topic_test.id]))

        self.assertContains(response, 'Topic question about loops')
        self.assertNotContains(response, 'Question from first adaptive module')

    def test_completed_test_updates_level_progress_and_result(self):
        self.client.login(username='student', password='123456789')
        response = self.client.post(reverse('test_detail', args=[self.test.id]), {
            f'question_{self.question.id}': str(self.correct_answer.id),
        })

        self.student.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.student.current_level, 2)
        self.assertTrue(TestResult.objects.filter(student=self.student, percent_result=100).exists())
        self.assertTrue(StudentProgress.objects.filter(student=self.student, progress_percent=100).exists())

    def test_new_student_does_not_see_first_module_as_completed(self):
        self.client.login(username='student', password='123456789')
        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Учебный маршрут')
        self.assertContains(response, 'Темы')
        self.assertContains(response, 'Практика')
        self.assertContains(response, 'Тесты')
        self.assertContains(response, 'Адаптивный подбор')
        self.assertContains(response, 'Подобрано системой')
        self.assertContains(response, 'Доступно')
        self.assertNotContains(response, 'Пройдено')
