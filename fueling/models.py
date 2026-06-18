from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    SEX_CHOICES = [('male', 'Male'), ('female', 'Female')]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    age = models.PositiveIntegerField()
    weight = models.FloatField(help_text='kg')
    height = models.FloatField(help_text='cm')
    sex = models.CharField(max_length=6, choices=SEX_CHOICES)
    activity_level = models.FloatField(default=1.55)

    def __str__(self):
        return f'{self.user.username} — profile'


class FuelingResult(models.Model):
    DISTANCE_CHOICES = [
        ('5', '5K'),
        ('10', '10K'),
        ('21.1', 'Half Marathon'),
        ('42.2', 'Full Marathon'),
        ('custom', 'Custom'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fueling_results')
    created_at = models.DateTimeField(auto_now_add=True)

    # inputs
    distance = models.FloatField(help_text='km')
    distance_label = models.CharField(max_length=20, choices=DISTANCE_CHOICES, default='custom')
    pace = models.FloatField(help_text='min/km')

    # outputs
    bmr = models.IntegerField()
    tdee = models.IntegerField()
    race_burn = models.IntegerField()
    race_hours = models.FloatField()
    carbs_during = models.IntegerField()
    carbs_per_hour = models.IntegerField()
    gels = models.IntegerField()
    pre_race_carbs = models.IntegerField()

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} — {self.distance_label} on {self.created_at.date()}'
