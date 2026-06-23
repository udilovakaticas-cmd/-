from django.contrib import admin

from .models import (
    StudentProfile,
    TutorProfile,
    Course,
    Module,
    Lesson,
    Task,
    Test,
    Question,
    Answer,
    AssignedTask,
    TaskResult,
    TestResult,
    StudentProgress,
    Recommendation,
)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'age', 'current_level', 'total_score', 'tutor')
    list_filter = ('current_level', 'age')
    search_fields = ('user__first_name', 'user__last_name', 'user__username')


@admin.register(TutorProfile)
class TutorProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialization')
    search_fields = ('user__first_name', 'user__last_name', 'user__username')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'age_min', 'age_max', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('title',)


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order_number', 'difficulty_level')
    list_filter = ('course', 'difficulty_level')
    search_fields = ('title',)


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'module', 'lesson_type', 'order_number')
    list_filter = ('module', 'lesson_type')
    search_fields = ('title',)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'lesson', 'difficulty_level', 'points', 'recommended_time')
    list_filter = ('difficulty_level', 'lesson')
    search_fields = ('title',)


@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ('title', 'module', 'adaptive_enabled')
    list_filter = ('adaptive_enabled', 'module')
    search_fields = ('title',)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('question_text', 'test', 'difficulty_level', 'points')
    list_filter = ('test', 'difficulty_level')
    search_fields = ('question_text',)


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('answer_text', 'question', 'is_correct')
    list_filter = ('is_correct',)


@admin.register(TaskResult)
class TaskResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'task', 'score', 'attempts_count', 'time_spent', 'completed_at')
    list_filter = ('completed_at',)


@admin.register(AssignedTask)
class AssignedTaskAdmin(admin.ModelAdmin):
    list_display = ('student', 'task', 'tutor', 'is_completed', 'assigned_at')
    list_filter = ('is_completed', 'assigned_at')
    search_fields = ('student__user__first_name', 'student__user__last_name', 'task__title')


@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'test', 'score', 'percent_result', 'difficulty_before', 'difficulty_after', 'completed_at')
    list_filter = ('completed_at', 'difficulty_after')


@admin.register(StudentProgress)
class StudentProgressAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'module', 'lesson', 'status', 'progress_percent', 'updated_at')
    list_filter = ('status', 'course')


@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ('student', 'module', 'recommendation_text', 'created_at')
    list_filter = ('created_at',)
