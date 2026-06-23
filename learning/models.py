from django.conf import settings
from django.db import models


class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    age = models.PositiveIntegerField(default=6)
    avatar = models.CharField(max_length=100, blank=True)
    current_level = models.PositiveIntegerField(default=1)
    total_score = models.PositiveIntegerField(default=0)
    tutor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='students'
    )

    def __str__(self):
        return f'{self.user.first_name} {self.user.last_name}'


class TutorProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    specialization = models.CharField(max_length=150, blank=True)

    def __str__(self):
        return f'{self.user.first_name} {self.user.last_name}'


class Course(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    age_min = models.PositiveIntegerField(default=6)
    age_max = models.PositiveIntegerField(default=15)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Module(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order_number = models.PositiveIntegerField(default=1)
    difficulty_level = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.title


class Lesson(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    content = models.TextField()
    lesson_type = models.CharField(max_length=50, default='theory')
    order_number = models.PositiveIntegerField(default=1)
    pdf_file = models.FileField(upload_to='lessons/pdf/', null=True, blank=True)


    def __str__(self):
        return self.title


class Task(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=200)
    description = models.TextField()
    difficulty_level = models.PositiveIntegerField(default=1)
    expected_answer = models.CharField(max_length=255)
    points = models.PositiveIntegerField(default=10)
    recommended_time = models.PositiveIntegerField(default=300)

    def __str__(self):
        return self.title


class Test(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='tests')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    adaptive_enabled = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class Question(models.Model):
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    difficulty_level = models.PositiveIntegerField(default=1)
    question_type = models.CharField(max_length=50, default='single')
    points = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.question_text[:50]


class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    answer_text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.answer_text


class TaskResult(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='task_results')
    task = models.ForeignKey(Task, on_delete=models.CASCADE)
    score = models.PositiveIntegerField(default=0)
    attempts_count = models.PositiveIntegerField(default=1)
    time_spent = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.student} - {self.task}'


class AssignedTask(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='assigned_tasks')
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='assignments')
    tutor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    comment = models.CharField(max_length=255, blank=True)
    is_completed = models.BooleanField(default=False)
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-assigned_at']

    def __str__(self):
        return f'{self.student} - {self.task}'


class TestResult(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='test_results')
    test = models.ForeignKey(Test, on_delete=models.CASCADE)
    score = models.PositiveIntegerField(default=0)
    percent_result = models.FloatField(default=0)
    difficulty_before = models.PositiveIntegerField(default=1)
    difficulty_after = models.PositiveIntegerField(default=1)
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.student} - {self.test} - {self.percent_result}%'


class StudentProgress(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='progress')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    module = models.ForeignKey(Module, on_delete=models.CASCADE, null=True, blank=True)
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, null=True, blank=True)
    status = models.CharField(max_length=50, default='in_progress')
    progress_percent = models.FloatField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.student} - {self.course} - {self.progress_percent}%'


class Recommendation(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='recommendations')
    module = models.ForeignKey(Module, on_delete=models.CASCADE, null=True, blank=True)
    recommendation_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.recommendation_text[:50]
