from rest_framework import serializers
from courses.models import Course, CourseRating, Lesson

class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model= Course
        fields = ["title", "description", "photo"]
   

class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model= Lesson
        fields=["title", "content", "order", "video_url"]

class RateSerializer(serializers.ModelSerializer):
    class Meta:
        model= CourseRating
        fields= ["value"]

class LessonOrderItemSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    order = serializers.IntegerField()

class LessonReorderSerializer(serializers.Serializer):
    lessons = LessonOrderItemSerializer(many=True)