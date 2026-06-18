class FuelingCalculator:
    """
    Core fueling logic for Bonk.
    All calculations are based on the runner's biometrics and race inputs.
    """

    def __init__(self, weight, height, age, sex, activity_level=1.55):
        self.weight = weight          # kg
        self.height = height          # cm
        self.age = age                # years
        self.sex = sex                # 'male' or 'female'
        self.activity_level = activity_level

    def bmr(self):
        """Mifflin-St Jeor BMR formula."""
        base = 10 * self.weight + 6.25 * self.height - 5 * self.age
        return base + 5 if self.sex == 'male' else base - 161

    def tdee(self):
        """Total Daily Energy Expenditure."""
        return self.bmr() * self.activity_level

    def race_fueling(self, distance, pace):
        """
        Calculate race day fueling needs.
        distance: km
        pace: min/km
        """
        race_burn = self.weight * distance * 1.0
        race_hours = (distance * pace) / 60

        # Fueling only needed after first 30 minutes
        if race_hours > 0.5:
            fueling_hours = race_hours - 0.5
            carbs_during = self.weight * 0.5 * fueling_hours
            carbs_per_hour = carbs_during / fueling_hours
        else:
            carbs_during = 0
            carbs_per_hour = 0

        return {
            'race_burn': round(race_burn),
            'race_hours': round(race_hours, 2),
            'carbs_during': round(carbs_during),
            'carbs_per_hour': round(carbs_per_hour),
            'gels': -(-int(carbs_during) // 25),   # ceiling division
            'pre_race_carbs': round(self.weight * 3),
        }

    def mile_by_mile(self, distance_km, pace_min_per_km):
        """
        Generate a mile-by-mile fueling schedule.
        Returns a list of instructions keyed by mile marker.
        """
        total_miles = distance_km * 0.621371
        schedule = []

        for mile in range(1, int(total_miles) + 1):
            elapsed_min = mile * pace_min_per_km * 1.60934
            elapsed_hours = elapsed_min / 60
            instruction = self._fueling_instruction(mile, elapsed_hours, total_miles)
            schedule.append({
                'mile': mile,
                'elapsed_min': round(elapsed_min),
                'instruction': instruction,
            })

        return schedule

    def _fueling_instruction(self, mile, elapsed_hours, total_miles):
        """Plain language fueling instruction for a given mile."""
        if elapsed_hours < 0.5:
            return 'Hydrate with water only. No fuel yet — your glycogen stores are full.'
        elif mile % 4 == 0:
            return 'Take a gel now. Chase with water at the next aid station, not sports drink.'
        elif mile % 2 == 0:
            return 'Sip sports drink or water. Stay ahead of thirst, not behind it.'
        elif total_miles - mile <= 3:
            return 'Final push. No new fuel — your body needs what is already in the system.'
        else:
            return 'Stay steady. Next fuel stop coming soon.'
