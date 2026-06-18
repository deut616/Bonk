import json
from django.contrib.auth import authenticate
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status

from .models import UserProfile, FuelingResult
from .serializers import RegisterSerializer, UserProfileSerializer, FuelingResultSerializer
from .utils import FuelingCalculator


# ─── Auth ────────────────────────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """Create a new user account and return an auth token."""
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """Authenticate and return a token."""
    username = request.data.get('username')
    password = request.data.get('password')
    user = authenticate(username=username, password=password)
    if user:
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key})
    return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


# ─── Profile ─────────────────────────────────────────────────────────────────

@api_view(['GET', 'PUT'])
@permission_classes([IsAuthenticated])
def profile(request):
    """Get or update the runner's profile."""
    try:
        user_profile = request.user.profile
    except UserProfile.DoesNotExist:
        user_profile = None

    if request.method == 'GET':
        if user_profile is None:
            return Response({'detail': 'Profile not set up yet.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = UserProfileSerializer(user_profile)
        return Response(serializer.data)

    if request.method == 'PUT':
        if user_profile:
            serializer = UserProfileSerializer(user_profile, data=request.data)
        else:
            serializer = UserProfileSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Calculate ───────────────────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def calculate(request):
    """
    Calculate race day fueling from the runner's profile + race inputs.
    Expects: { distance, pace, distance_label (optional) }
    Profile must be set up first.
    """
    try:
        user_profile = request.user.profile
    except UserProfile.DoesNotExist:
        return Response(
            {'error': 'Set up your profile first at /api/profile/'},
            status=status.HTTP_400_BAD_REQUEST
        )

    distance = request.data.get('distance')
    pace = request.data.get('pace')
    distance_label = request.data.get('distance_label', 'custom')

    if not distance or not pace:
        return Response(
            {'error': 'distance and pace are required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    calc = FuelingCalculator(
        weight=user_profile.weight,
        height=user_profile.height,
        age=user_profile.age,
        sex=user_profile.sex,
        activity_level=user_profile.activity_level,
    )

    fueling = calc.race_fueling(float(distance), float(pace))
    schedule = calc.mile_by_mile(float(distance), float(pace))

    result = FuelingResult.objects.create(
        user=request.user,
        distance=float(distance),
        distance_label=distance_label,
        pace=float(pace),
        bmr=round(calc.bmr()),
        tdee=round(calc.tdee()),
        **fueling,
    )

    return Response({
        'id': result.id,
        'summary': FuelingResultSerializer(result).data,
        'mile_by_mile': schedule,
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def history(request):
    """Return the runner's past fueling calculations."""
    results = FuelingResult.objects.filter(user=request.user)
    serializer = FuelingResultSerializer(results, many=True)
    return Response(serializer.data)
