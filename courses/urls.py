from django.urls import path
from .views import CreateCourse, CreateLesson, DeleteCourse, DeleteLesson, EditCourse, EditLesson, GetAllCourses, GetAllLessons, GetCourse, GetLesson, OrderLessons, RateCourseView

urlpatterns = [
    path("<int:course_id>/rate/", RateCourseView.as_view()),
    path("all/", GetAllCourses.as_view() ),
    path("<int:course_id>/", GetCourse.as_view() ),
    path("<int:course_id>/<int:lesson_id>", GetLesson.as_view() ),
    path("<int:course_id>/all/", GetAllLessons.as_view() ),
    path("create/", CreateCourse.as_view() ),
    path("create/<int:course_id>/", CreateLesson.as_view() ),
    path("edit/<int:course_id>/", EditCourse.as_view()),
    path("edit/<int:course_id>/<int:lesson_id>/", EditLesson.as_view()),
    path("order/<int:course_id>", OrderLessons.as_view()),
    path("delete/<int:course_id>", DeleteCourse.as_view()),
    path("delete/<int:course_id>/<int:lesson_id>", DeleteLesson.as_view()),
    
    
    

]