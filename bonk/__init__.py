1. Read distance_km from the incoming request
# 2. If distance_km is missing or <= 0, return a 400 error
# 3. Save a new Run row in the database
# 4. Return the saved run's id and distance as JSON

from datetime import date
from django.http import JsonResponse
from .models import Run


def create_run(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    # 1. Read distance_km from the incoming request
    raw_distance = request.POST.get("distance_km")

    # 2. If distance_km is missing or <= 0, return a 400 error
    if raw_distance is None:
        return JsonResponse({"error": "distance_km is required"}, status=400)

    try:
        distance_km = float(raw_distance)
    except ValueError:
        return JsonResponse({"error": "distance_km must be a number"}, status=400)

    if distance_km <= 0:
        return JsonResponse({"error": "distance_km must be > 0"}, status=400)

    # 3. Save a new Run row in the database
    run = Run.objects.create(
        date=date.today(),
        distance_km=distance_km,
        duration_sec=0,
    )

    # 4. Return the saved run's id and distance as JSON
    return JsonResponse(
        {"id": run.id, "distance_km": run.distance_km},
        status=201,
    )

