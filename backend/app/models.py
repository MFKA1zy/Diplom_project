from django.db import models


class DemoDataset(models.Model):
    title = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    data = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['title']
        verbose_name = 'Тестовый набор данных'
        verbose_name_plural = 'Тестовые наборы данных'

    def __str__(self):
        return self.title
