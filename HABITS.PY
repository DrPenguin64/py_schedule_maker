import json

with open("habits.json", "r") as file:
    data = json.load(file)

habits = data["habits"]

for habit in habits:
    print(habit["habit"])
    print(habit["min_length"])
    print(habit["times_per_week"])
    print(habit["preferred_days"])
    print(habit["banned_days"])