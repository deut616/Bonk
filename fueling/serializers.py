from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile, FuelingResult


class RegisterSerializer(serializers.ModelSerializer):
    """Handles new user registration."""
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password'],
        )


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['age', 'weight', 'height', 'sex', 'activity_level']


class FuelingResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = FuelingResult
        fields = [
            'id', 'created_at', 'distance', 'distance_label', 'pace',
            'bmr', 'tdee', 'race_burn', 'race_hours',
            'carbs_during', 'carbs_per_hour', 'gels', 'pre_race_carbs',
        ]
        read_only_fields = ['id', 'created_at']
