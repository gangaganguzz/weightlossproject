from django.db import models
from django.contrib.auth.models import User


class Weight(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    weight = models.FloatField()
    date = models.DateField(auto_now_add=True)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'date'],
                name='unique_user_weight_per_day'
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.weight} kg"