from django.db import models

class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    precio = models.FloatField()
    imagen = models.ImageField(upload_to='productos/')
    ventas = models.IntegerField(default=0)
    categoria = models.CharField(max_length=50, default='')  # Amor: nueva línea para categoría

    def __str__(self):
        return self.nombre
