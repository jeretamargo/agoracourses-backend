from django.contrib import admin
from .models import Course, Lesson, Profile, CourseRating

admin.site.register(Course)
admin.site.register(Lesson)
admin.site.register(Profile)
admin.site.register(CourseRating)