from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.shortcuts import redirect, render


AVATAR_CHOICES = [
    ('avatar-1', '</>'),
    ('avatar-2', '{ }'),
    ('avatar-3', 'Py'),
    ('avatar-4', 'JS'),
    ('avatar-5', '01'),
    ('avatar-6', '#!'),
]

LEVEL_LABELS = {
    1: 'начальный',
    2: 'средний',
    3: 'повышенный',
}

from .models import (
    Answer,
    AssignedTask,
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


def home(request):
    return render(request, 'learning/home.html')


def register_view(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        password_confirm = request.POST.get('password_confirm', '')
        role = request.POST.get('role')
        age = request.POST.get('age') or 10
        avatar = request.POST.get('avatar') or 'avatar-1'

        register_context = {
            'avatar_choices': AVATAR_CHOICES,
            'form_data': request.POST,
        }

        if password != password_confirm:
            register_context['error'] = 'Пароли не совпадают.'
            return render(request, 'learning/register.html', register_context)

        if User.objects.filter(username=username).exists():
            register_context['error'] = 'Пользователь с таким логином уже существует.'
            return render(request, 'learning/register.html', register_context)

        if email and User.objects.filter(email=email).exists():
            register_context['error'] = 'Пользователь с таким email уже существует.'
            return render(request, 'learning/register.html', register_context)

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        if role == 'student':
            StudentProfile.objects.create(user=user, age=age, avatar=avatar)
        elif role == 'tutor':
            TutorProfile.objects.create(user=user)

        login(request, user)
        return redirect('dashboard')

    return render(request, 'learning/register.html', {
        'avatar_choices': AVATAR_CHOICES,
    })


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is None:
            return render(request, 'learning/login.html', {
                'error': 'Неверный логин или пароль.'
            })

        login(request, user)
        return redirect('dashboard')

    return render(request, 'learning/login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


def dashboard(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.is_superuser:
        return admin_dashboard(request)

    if hasattr(request.user, 'studentprofile'):
        return student_dashboard(request)

    if hasattr(request.user, 'tutorprofile'):
        return tutor_dashboard(request)

    return redirect('home')


def student_dashboard(request):
    profile = request.user.studentprofile

    if request.method == 'POST':
        avatar = request.POST.get('avatar')
        if avatar in dict(AVATAR_CHOICES):
            profile.avatar = avatar
            profile.save()
        return redirect('dashboard')
    courses = Course.objects.filter(is_active=True).order_by('id')
    current_course = courses.prefetch_related('modules__lessons__tasks', 'modules__tests').first()

    current_modules = []
    module_rows = []
    current_tasks = []
    current_tests = []
    adaptive_tasks = []
    adaptive_tests = []
    completed_lesson_ids = set()
    next_lesson = None

    if courses.exists():
        current_modules = Module.objects.filter(course__in=courses).select_related('course').order_by(
            'course__title',
            'order_number',
            'id',
        )
        completed_lesson_ids = set(
            profile.progress.filter(
                course__in=courses,
                lesson__isnull=False,
                status='completed',
            ).values_list('lesson_id', flat=True)
        )
        progress_by_module_id = {
            item.module_id: item
            for item in profile.progress.filter(course__in=courses, module__isnull=False)
        }
        for module in current_modules:
            progress = progress_by_module_id.get(module.id)
            if progress and progress.status == 'completed':
                status_label = 'Пройдено'
                status_class = 'green'
            elif progress:
                status_label = 'В процессе'
                status_class = 'cyan'
            elif module.difficulty_level <= profile.current_level:
                status_label = 'Доступно'
                status_class = 'dark'
            else:
                status_label = 'Заблокировано'
                status_class = 'dark'
            module_rows.append({
                'module': module,
                'status_label': status_label,
                'status_class': status_class,
                'lessons': module.lessons.all().order_by('order_number'),
                'tasks': Task.objects.filter(lesson__module=module).select_related('lesson').order_by('difficulty_level', 'id'),
                'tests': module.tests.all().order_by('id'),
            })
        adaptive_tasks = Task.objects.filter(
            lesson__module__course__in=courses,
            difficulty_level=profile.current_level
        ).select_related('lesson', 'lesson__module').order_by('id')[:6]
        adaptive_tests = Test.objects.filter(
            module__course__in=courses,
            questions__difficulty_level=profile.current_level
        ).select_related('module').distinct().order_by('module__order_number', 'id')[:4]
        current_tasks = Task.objects.filter(
            lesson__module__course__in=courses
        ).select_related('lesson', 'lesson__module').order_by('difficulty_level', 'id')[:3]
        current_tests = Test.objects.filter(
            module__course__in=courses
        ).select_related('module').order_by('id')[:2]
        next_lesson = Lesson.objects.filter(
            module__course__in=courses,
            module__difficulty_level__lte=profile.current_level,
        ).select_related('module', 'module__course').order_by(
            'module__course__title',
            'module__order_number',
            'order_number',
        ).first()

    test_results = profile.test_results.select_related('test').order_by('-completed_at')[:5]
    task_results = profile.task_results.select_related('task').order_by('-completed_at')[:5]
    assigned_tasks = profile.assigned_tasks.filter(is_completed=False).select_related(
        'task', 'task__lesson', 'task__lesson__module'
    )[:5]
    recommendations = profile.recommendations.select_related('module').order_by('-created_at')[:3]

    progress_items = profile.progress.all()
    if progress_items.exists():
        progress_percent = round(
            sum(item.progress_percent for item in progress_items) / progress_items.count(),
            2
        )
    else:
        progress_percent = 0

    return render(request, 'learning/student_dashboard.html', {
        'profile': profile,
        'courses': courses,
        'current_course': current_course,
        'current_modules': current_modules,
        'module_rows': module_rows,
        'current_tasks': current_tasks,
        'current_tests': current_tests,
        'adaptive_tasks': adaptive_tasks,
        'adaptive_tests': adaptive_tests,
        'completed_lesson_ids': completed_lesson_ids,
        'next_lesson': next_lesson,
        'test_results': test_results,
        'task_results': task_results,
        'assigned_tasks': assigned_tasks,
        'recommendations': recommendations,
        'progress_percent': progress_percent,
        'current_level_label': LEVEL_LABELS.get(profile.current_level, 'начальный'),
        'avatar_choices': AVATAR_CHOICES,
        'avatar_icon': dict(AVATAR_CHOICES).get(profile.avatar, '</>'),
    })


def tutor_dashboard(request):
    students = StudentProfile.objects.filter(tutor=request.user).select_related('user')
    modules = Module.objects.select_related('course').order_by('course__title', 'order_number')
    tasks = Task.objects.select_related('lesson', 'lesson__module').order_by(
        'lesson__module__order_number', 'difficulty_level', 'title'
    )
    assignment_message = None
    assignment_error = None

    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        task_id = request.POST.get('task_id')
        comment = request.POST.get('comment', '').strip()

        student = students.filter(id=student_id).first()
        task = tasks.filter(id=task_id).first()

        if not student or not task:
            assignment_error = 'Выберите закрепленного ученика и задание.'
        else:
            AssignedTask.objects.create(
                student=student,
                task=task,
                tutor=request.user,
                comment=comment,
            )
            assignment_message = f'Задание назначено ученику {student.user.first_name or student.user.username}.'

    student_rows = []

    for student in students:
        last_test = student.test_results.select_related('test').order_by('-completed_at').first()
        progress_items = student.progress.all()

        if progress_items.exists():
            progress_percent = round(
                sum(item.progress_percent for item in progress_items) / progress_items.count(),
                2
            )
        else:
            progress_percent = 0

        student_rows.append({
            'student': student,
            'last_test': last_test,
            'progress_percent': progress_percent,
        })

    return render(request, 'learning/tutor_dashboard.html', {
        'student_rows': student_rows,
        'modules': modules,
        'tasks': tasks,
        'assignment_message': assignment_message,
        'assignment_error': assignment_error,
    })


def admin_dashboard(request):
    users = User.objects.all().order_by('-date_joined')[:8]

    user_rows = []
    for account in users:
        if account.is_superuser:
            role = 'Администратор'
            role_class = 'purple'
        elif hasattr(account, 'studentprofile'):
            role = 'Ребенок'
            role_class = 'cyan'
        elif hasattr(account, 'tutorprofile'):
            role = 'Тьютор'
            role_class = 'yellow'
        else:
            role = 'Пользователь'
            role_class = 'dark'

        user_rows.append({
            'user': account,
            'role': role,
            'role_class': role_class,
            'status': 'Активен' if account.is_active else 'Заблокирован',
        })

    return render(request, 'learning/admin_dashboard.html', {
        'users_count': User.objects.count(),
        'students_count': StudentProfile.objects.count(),
        'tutors_count': TutorProfile.objects.count(),
        'courses_count': Course.objects.count(),
        'modules_count': Module.objects.count(),
        'lessons_count': Lesson.objects.count(),
        'tasks_count': Task.objects.count(),
        'tests_count': Test.objects.count(),
        'test_results_count': TestResult.objects.count(),
        'user_rows': user_rows,
    })


def course_detail(request, course_id):
    if not request.user.is_authenticated:
        return redirect('login')

    course = Course.objects.get(id=course_id)
    modules = course.modules.all().order_by('order_number')

    return render(request, 'learning/course_detail.html', {
        'course': course,
        'modules': modules,
    })


def lesson_detail(request, lesson_id):
    if not request.user.is_authenticated:
        return redirect('login')

    lesson = Lesson.objects.select_related('module', 'module__course').get(id=lesson_id)
    tasks = lesson.tasks.all()
    profile = getattr(request.user, 'studentprofile', None)
    message = None
    lesson_completed = False

    if profile:
        lesson_completed = StudentProgress.objects.filter(
            student=profile,
            course=lesson.module.course,
            module=lesson.module,
            lesson=lesson,
            status='completed',
        ).exists()

    if request.method == 'POST' and profile:
        StudentProgress.objects.update_or_create(
            student=profile,
            course=lesson.module.course,
            module=lesson.module,
            lesson=lesson,
            defaults={
                'status': 'completed',
                'progress_percent': 100,
            }
        )
        lesson_completed = True
        message = 'Урок отмечен как изученный. В личном кабинете тема подсветится зеленым.'

    return render(request, 'learning/lesson_detail.html', {
        'lesson': lesson,
        'tasks': tasks,
        'message': message,
        'lesson_completed': lesson_completed,
    })


def task_detail(request, task_id):
    if not request.user.is_authenticated:
        return redirect('login')

    task = Task.objects.select_related('lesson', 'lesson__module', 'lesson__module__course').get(id=task_id)

    if not hasattr(request.user, 'studentprofile'):
        return redirect('dashboard')

    profile = request.user.studentprofile
    message = None
    is_correct = None
    result = None

    if request.method == 'POST':
        answer = request.POST.get('answer', 'выполнено').strip().lower()
        expected = task.expected_answer.strip().lower()
        is_correct = answer == expected or answer == 'выполнено'

        if is_correct:
            score = task.points
            message = 'Задание выполнено правильно. Результат сохранен в прогрессе.'
        else:
            score = 0
            message = 'Ответ отличается от ожидаемого. Рекомендуется повторить материал и попробовать еще раз.'

        result = TaskResult.objects.create(
            student=profile,
            task=task,
            score=score,
            attempts_count=1,
            time_spent=task.recommended_time
        )

        profile.total_score += score
        profile.save()
        AssignedTask.objects.filter(student=profile, task=task, is_completed=False).update(is_completed=True)
        if is_correct:
            StudentProgress.objects.update_or_create(
                student=profile,
                course=task.lesson.module.course,
                module=task.lesson.module,
                lesson=task.lesson,
                defaults={
                    'status': 'completed',
                    'progress_percent': 100,
                }
            )

    related_tasks = Task.objects.filter(
        lesson__module=task.lesson.module
    ).exclude(id=task.id).select_related('lesson').order_by('difficulty_level', 'id')[:3]
    module_tests = Test.objects.filter(module=task.lesson.module).order_by('id')[:2]

    return render(request, 'learning/task_detail.html', {
        'task': task,
        'message': message,
        'is_correct': is_correct,
        'result': result,
        'related_tasks': related_tasks,
        'module_tests': module_tests,
    })


def test_detail(request, test_id):
    if not request.user.is_authenticated:
        return redirect('login')

    test = Test.objects.select_related('module', 'module__course').get(id=test_id)
    questions = test.questions.prefetch_related('answers').all()

    if not hasattr(request.user, 'studentprofile'):
        return redirect('dashboard')

    profile = request.user.studentprofile
    all_questions = questions
    adaptive_questions = all_questions.filter(difficulty_level=profile.current_level)
    course_adaptive_questions = Question.objects.none()
    use_course_adaptive_bank = test.title.startswith('Адаптивный тест Scratch')

    if use_course_adaptive_bank:
        course_adaptive_questions = Question.objects.filter(
            test__module__course=test.module.course,
            test__adaptive_enabled=True,
            difficulty_level=profile.current_level,
            test__title__startswith='Адаптивный тест Scratch',
        ).select_related('test', 'test__module').prefetch_related('answers').order_by(
            'test__module__order_number',
            'id',
        )

    if test.adaptive_enabled:
        if adaptive_questions.exists():
            questions = adaptive_questions
        elif course_adaptive_questions.exists():
            questions = course_adaptive_questions

    test_level_label = LEVEL_LABELS.get(profile.current_level, 'начальный')

    if request.method == 'POST':
        total_questions = questions.count()
        missing_answers = [
            question.id
            for question in questions
            if not request.POST.get(f'question_{question.id}')
        ]

        if missing_answers:
            return render(request, 'learning/test_detail.html', {
                'test': test,
                'questions': questions,
                'error': 'Ответьте на все вопросы перед завершением теста.',
            })

        correct_answers = 0

        for question in questions:
            selected_answer_id = request.POST.get(f'question_{question.id}')

            if selected_answer_id:
                answer = Answer.objects.get(id=selected_answer_id)
                if answer.is_correct:
                    correct_answers += 1

        if total_questions > 0:
            percent_result = correct_answers / total_questions * 100
        else:
            percent_result = 0

        difficulty_before = profile.current_level
        difficulty_after = calculate_new_level(profile.current_level, percent_result)

        profile.current_level = difficulty_after
        profile.total_score += correct_answers
        profile.save()

        result = TestResult.objects.create(
            student=profile,
            test=test,
            score=correct_answers,
            percent_result=percent_result,
            difficulty_before=difficulty_before,
            difficulty_after=difficulty_after
        )

        recommendation_text = get_recommendation(percent_result)

        Recommendation.objects.create(
            student=profile,
            module=test.module,
            recommendation_text=recommendation_text
        )

        StudentProgress.objects.update_or_create(
            student=profile,
            course=test.module.course,
            module=test.module,
            defaults={
                'status': 'completed' if percent_result >= 50 else 'in_progress',
                'progress_percent': percent_result,
            }
        )

        next_task = Task.objects.filter(
            lesson__module=test.module,
            difficulty_level=difficulty_after
        ).select_related('lesson').order_by('id').first()
        next_test = Test.objects.filter(
            module__course=test.module.course,
            questions__difficulty_level=difficulty_after
        ).exclude(id=test.id).distinct().order_by('module__order_number', 'id').first()
        repeat_lesson = test.module.lessons.order_by('order_number').first()

        latest_results = profile.test_results.select_related('test').order_by('-completed_at')[:5]

        return render(request, 'learning/test_result.html', {
            'test': test,
            'result': result,
            'profile': profile,
            'correct_answers': correct_answers,
            'total_questions': total_questions,
            'percent_result': round(percent_result, 2),
            'difficulty_before': difficulty_before,
            'difficulty_after': difficulty_after,
            'recommendation': recommendation_text,
            'next_task': next_task,
            'next_test': next_test,
            'repeat_lesson': repeat_lesson,
            'latest_results': latest_results,
            'difficulty_before_label': LEVEL_LABELS.get(difficulty_before, 'начальный'),
            'difficulty_after_label': LEVEL_LABELS.get(difficulty_after, 'начальный'),
        })

    return render(request, 'learning/test_detail.html', {
        'test': test,
        'questions': questions,
        'test_level_label': test_level_label,
        'adaptive_mode': test.adaptive_enabled and (
            course_adaptive_questions.exists() or adaptive_questions.exists()
        ),
    })


def calculate_new_level(current_level, percent_result):
    if percent_result >= 80:
        return min(current_level + 1, 3)

    if percent_result < 50:
        return max(current_level - 1, 1)

    return current_level


def get_recommendation(percent_result):
    if percent_result >= 80:
        return 'Отличный результат. Можно переходить к заданиям повышенной сложности.'

    if percent_result >= 50:
        return 'Материал усвоен частично. Рекомендуется выполнить дополнительные задания текущего уровня.'

    return 'Рекомендуется повторить материал и выполнить задания начального уровня.'

