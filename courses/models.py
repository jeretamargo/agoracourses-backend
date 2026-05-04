from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
# Create your models here.

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_image = models.URLField() 
    """
    Defino un modelo que Django convierte en tabla Profile, creo el campo user (fk con el model users de django)
    y un campo de foto de perfil, para no tener que modificar directamente el modelo
    hecho por django para añadir la foto
    """
    def __str__(self): #estas funciones me permiten identificar de manera facil los objetos en el panel de admin para que no me aparezcan como "Object"
        return self.user.username

class Course(models.Model):
    title = models.CharField(max_length=45)
    description = models.TextField()
    photo = models.URLField(blank=True, null=True)
    user= models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    

class CourseRating(models.Model):
    user= models.ForeignKey(User, on_delete=models.CASCADE)
    course= models.ForeignKey(Course, on_delete=models.CASCADE)
    value=models.IntegerField(
    validators=[MinValueValidator(1), MaxValueValidator(10)])
    
    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'course'], name='unique_rate_per_user')
        ]
    def __str__(self):
        return f"{self.user.username} - {self.course.title} ({self.value})"


class Lesson(models.Model):
    title = models.CharField(max_length=45)
    content = models.TextField()
    order = models.PositiveIntegerField()
    video_url = models.URLField(blank=True, null=True)
    course= models.ForeignKey(Course, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['course', 'order'], name='unique_order_per_course')
        ]

        """
        Defino una constraint dentro del modelo, aclaro que dentro de un course, el order no puede repetirse 
        (el array aclara que la combinacion de esos elementos debe ser unica, EJ: No pueden existir 2 campos iguales
        curso 1 - leccion 1)
        """

