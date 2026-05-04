from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.authentication import TokenAuthentication
from courses.models import Course, CourseRating, Lesson
from django.contrib.auth.models import User
from .serializers import CourseSerializer, LessonOrderItemSerializer, LessonReorderSerializer, LessonSerializer, RateSerializer
from django.db import transaction


"""
RATING CURSOS
"""
@authentication_classes([TokenAuthentication]) #define el tipo de auth
@permission_classes([IsAuthenticated]) # verifica quee ste autenticado

class RateCourseView(APIView):
    
    def post(self, request, course_id):
        

        """
        if value is None:
            return Response(
                {"error": "rate_value is required"},
                status=status.HTTP_400_BAD_REQUEST)
        
        try:
            value = int(value)
        except(TypeError, ValueError):
            return Response(
                {"error": "Invalid Value"},
                status=status.HTTP_400_BAD_REQUEST)

        if value < 1 or value > 10:
            return Response(
                {"error": "Value must be between 1 and 10"},
                status=status.HTTP_400_BAD_REQUEST)
        """
        course = get_object_or_404(Course, id=course_id)
        
        user = request.user
        try:
           rating = CourseRating.objects.get(user=user, course=course )
        except CourseRating.DoesNotExist:
           serializer = RateSerializer(data=request.data)
           if serializer.is_valid():
            serializer.save(user=user, course=course)
           
           return Response({"message": "Course rated successfully"}, status=status.HTTP_201_CREATED)

        serializer = RateSerializer(instance= rating, data=request.data)
        if serializer.is_valid():
         serializer.save()
        return Response({"message": "Course rated successfully"}, status=status.HTTP_200_OK)
        

"""
TRAER LECCIONES Y CURSOS
"""
@authentication_classes([TokenAuthentication]) 
@permission_classes([IsAuthenticated]) 
class GetAllCourses(APIView): # get api/courses
    def get(self, request):
        courses = Course.objects.all()
        serializer = CourseSerializer(instance=courses, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)

@authentication_classes([TokenAuthentication]) 
@permission_classes([IsAuthenticated]) 
class GetCourse(APIView):
    def get(self, request, course_id):
        course = get_object_or_404(Course, id=course_id)
        
        serializer = CourseSerializer(instance=course)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
@authentication_classes([TokenAuthentication]) 
@permission_classes([IsAuthenticated])        
class GetLesson(APIView):
    def get(self,request,course_id,lesson_id):
        course = get_object_or_404(Course, id=course_id)
        
        lesson = get_object_or_404(Lesson, id=lesson_id ,course=course )
        
        
        serializer = LessonSerializer(instance=lesson)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
@authentication_classes([TokenAuthentication]) 
@permission_classes([IsAuthenticated])    
class GetAllLessons(APIView):
    def get(self,request,course_id):

        course = get_object_or_404(Course, id=course_id)

        try:
         lesson = Lesson.objects.filter(course=course)
        except Lesson.DoesNotExist:
            return Response({"error": "Lessons not found"}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = LessonSerializer(instance=lesson, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
"""
CREAR LECCIONES Y CURSOS
"""
@authentication_classes([TokenAuthentication]) 
@permission_classes([IsAuthenticated])     
class CreateCourse(APIView):
   def post(self, request):
      serializer = CourseSerializer(data=request.data)
    
      if serializer.is_valid():
        course=serializer.save(user=request.user)

        json_course = CourseSerializer(instance=course)

        return Response({"Message": "Course has been created successfully" ,"data": json_course.data}, status=status.HTTP_201_CREATED)
      
      return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
   
@authentication_classes([TokenAuthentication]) 
@permission_classes([IsAuthenticated])     
class CreateLesson(APIView):
   def post(self, request, course_id):
      serializer = LessonSerializer(data=request.data)
      user: User = request.user
      course = get_object_or_404(Course, id=course_id, user=user)
    

      if serializer.is_valid():
        lesson=serializer.save(course=course)

        json_lesson = LessonSerializer(instance=lesson)

        return Response({"Message": "Lesson has been created successfully" ,"data": json_lesson.data}, status=status.HTTP_201_CREATED)
      
      return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
   
"""
EDITAR LECCIONES Y CURSOS
"""
@authentication_classes([TokenAuthentication]) 
@permission_classes([IsAuthenticated])     
class EditCourse(APIView):
   def patch(self,request, course_id):
      user: User = request.user
      course = get_object_or_404(Course, id=course_id, user=user)

      serializer = CourseSerializer(course, data=request.data, partial=True)
      if serializer.is_valid():
         serializer.save()
         return Response(serializer.data, status=status.HTTP_200_OK)
      
      return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

      

      


@authentication_classes([TokenAuthentication]) 
@permission_classes([IsAuthenticated])     
class EditLesson(APIView):
   def patch(self, request, course_id,lesson_id):
      
      user: User = request.user
      course = get_object_or_404(Course, id=course_id, user=user)
      old_lesson = get_object_or_404(Lesson, id=lesson_id, course_id=course.pk)
      serializer = LessonSerializer(old_lesson, data=request.data, partial=True)

      if serializer.is_valid():
        serializer.save(course=course)
        return Response(serializer.data, status=status.HTTP_200_OK)
      
      return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

      

@authentication_classes([TokenAuthentication]) 
@permission_classes([IsAuthenticated])     
class OrderLessons(APIView):
   def patch(self, request, course_id):
      user: User = request.user
      get_object_or_404(Course, id=course_id, user=user)
    
      actual_lessons = Lesson.objects.filter(course_id=course_id)
      

      if not actual_lessons.exists():
         return Response({"error": "Course do not have any lessons"}, status=status.HTTP_400_BAD_REQUEST)
      
      lesson_map = {lesson.id: lesson for lesson in actual_lessons} #guardo las lessons en un mapa que luego usare en la insercion final para evitar el error n+1
      
      serializer = LessonReorderSerializer(data=request.data)
      if not serializer.is_valid():
         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
      
      new_order_data = serializer.validated_data["lessons"]

      """
      validacion de lecciones dentro del curso
      """

      request_ids = [item["id"] for item in new_order_data] # Lista de compresion, por cada id del array de dicts, lo guarda en un nuevo array llamado request_ids
      
      actual_ids = list(actual_lessons.values_list("id", flat=True)) #a cada opbjeto del queryset de lessons actuales, le saca solamente el campo id, value list para que no los deuelva como objetos (Lesson(id=10)) y flat=true para que no lo devuelva como tupla ((10,)), de manera que quede solo el valor del id en una lista (10, 11, 12...)


      if set(request_ids) != set(actual_ids): #Al convertir a set, eliminamos duplicados y orden, terminamos comparando que el usuario haya enviado las mismas lecciones que figuran en el curso, ni mas ni menos
         return Response({"error": "Incosistency in Course lessons detected" }, status=status.HTTP_400_BAD_REQUEST)
      
      """
      validacion de ordenes correctos y duplicados
      """

      orders = [item["order"] for item in new_order_data] # ya comprobamos los ids, ahora comprobamos los orders, los llevamos a una lista de la misma manera que la anterior (lista de compresion, por cada item order, se lleva su valor y lo guarda en una lista)

      if len(orders) != len(set(orders)):
         return Response({"error":"Duplicated orders detected" }, status=status.HTTP_400_BAD_REQUEST)
      
      if sorted(orders) != list(range(1, len(orders) + 1)): #ordena los ordenes y compara un una lista generada que va desde el 1 hasta la cantidad total de items de la lista, si nota alguna inconsistencia (numero negativo o hueco en el medio, larga error)
        return Response({"error": "Orden inválido"}, status=400)
      


      #ante cualquier error, utilizamos una transaccion sql para poder revertir los cambios ante cualquier inconveniente

      
      """
      Este bucle es para cambiar momentaneamente el valor de los ordenes para que en el momento de asignarles el orden (for debajo) no haya problemas de constrains en la bd (un orden no puede estar repetido, inevitablemente los ordenes se repiten al actualizar las lecciones una por una) , esto se soluciona de manera mas profesional bulk_update, que actualiza todo junto, pero con sqlite no me funciona)
      """
      with transaction.atomic():
        for lesson in actual_lessons: 
           
           lesson.order += 1000
           lesson.save()
        for item in new_order_data:
            lesson = lesson_map[item["id"]]
            lesson.order = item["order"]
            lesson.save()
        
      return Response({"message": "Lessons reordered successfully"}, status=status.HTTP_200_OK)

"""
ELIMINAR LECCIONES Y CURSOS
"""
@authentication_classes([TokenAuthentication]) 
@permission_classes([IsAuthenticated])     
class DeleteCourse(APIView):
   def delete(self,request, course_id):
      user: User = request.user
      course = get_object_or_404(Course, id=course_id, user=user)
      
      course.delete()

      return Response({"Message:" : "Course deleted successfully"}, status=status.HTTP_200_OK)



@authentication_classes([TokenAuthentication]) 
@permission_classes([IsAuthenticated])     
class DeleteLesson(APIView):
   def delete(self,request, course_id, lesson_id):
      user: User = request.user
      course = get_object_or_404(Course, id=course_id, user=user)
      lesson = get_object_or_404(Lesson, id=lesson_id, course_id=course.pk)   
      lesson.delete()

      return Response({"Message:" : "Lesson deleted successfully"}, status=status.HTTP_200_OK)
   