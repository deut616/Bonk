# Bonk

Backend for calculating race fueling targets and logging runs. Written in Python and Django.

Most running apps only track pace and heart rate after you're already tired. Bonk takes runner biometrics and race pace, works out calorie burn and carb needs, and builds a mile-by-mile fueling schedule.

## How the fueling math works

All of the calculation logic lives in `FuelingCalculator` inside `fueling/utils.py`, separate from the Django views and models.

### BMR and TDEE

`bmr()` uses Mifflin-St Jeor (`weight` in kg, `height` in cm, `age` in years):

```text
base = 10 * weight + 6.25 * height - 5 * age
bmr  = base + 5     (if sex == 'male')
bmr  = base - 161   (otherwise)
tdee = bmr * activity_level   # defaults to 1.55
```

Both run in O(1) time and O(1) space.

### Race fueling

`race_fueling(distance, pace)` takes `distance` in km and `pace` in min/km:

- `race_burn = weight * distance * 1.0`
- `race_hours = (distance * pace) / 60`
- No carbs are scheduled during the first 30 minutes (`race_hours <= 0.5` gives `0`).
- Past 30 minutes, `fueling_hours = race_hours - 0.5`, `carbs_during = weight * 0.5 * fueling_hours`, and `carbs_per_hour = carbs_during / fueling_hours`.
- Gel count assumes 25g per gel using integer ceiling division: `-(-int(carbs_during) // 25)`.
- Pre-race carbs are `round(weight * 3)`.

Runs in O(1) time and O(1) space.

### Mile-by-mile schedule

`mile_by_mile(distance_km, pace_min_per_km)` converts distance to miles (`distance_km * 0.621371`), loops from mile `1` to `int(total_miles)`, computes `elapsed_min = mile * pace_min_per_km * 1.60934`, and picks an instruction in `_fueling_instruction()` in this order:

1. `elapsed_hours < 0.5` -> water only
2. `mile % 4 == 0` -> take a gel with water
3. `mile % 2 == 0` -> sip sports drink or water
4. `total_miles - mile <= 3` -> final push, no new fuel
5. anything else -> stay steady

Because the modulo checks run before `total_miles - mile <= 3`, even miles inside the last 3 miles still hit the gel or drink branch first.

Runs in O(M) time and O(M) space, where `M = int(distance_km * 0.621371)`.

## Endpoints

Routes in `fueling/urls.py` are mounted under `/api/`:

- `/api/auth/register/` -> `views.register`
- `/api/auth/login/` -> `views.login`
- `/api/profile/` -> `views.profile`
- `/api/calculate/` -> `views.calculate`
- `/api/history/` -> `views.history`
- `POST /api/runs/new/` -> `views.create_run` (rejects missing, non-numeric, or `<= 0` `distance_km` with `400`, saves a `Run` row, returns `201` JSON with `id` and `distance_km`)

`Run.date` has `db_index=True`, so sorting by date happens in the database instead of in Python.

## Stack

- Python, Django (`fueling` app)
- SQLite for local dev

## Local setup

```bash
git clone https://github.com
cd bonk
python3 -m venv .venv
source .venv/bin/activate
pip install django
python manage.py migrate
python manage.py runserver
```

Quick check on the run creation route:

```bash
curl -i -X POST -d "distance_km=5.5" http://127.0.0
```

## Status

Runs locally right now. Still working on tests and deployment.


