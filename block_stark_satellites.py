import requests
from dotenv import load_dotenv
import os

load_dotenv()

# Problem 2

PROBLEM_URL = os.getenv("PROBLEM_URL_2")
SOLUTION_URL = os.getenv("SOLUTION_URL_2")
CANDIDATE_KEY = os.getenv("CANDIDATE_KEY")

def main():
    request = requests.get(url=PROBLEM_URL, headers={"candidate-key":CANDIDATE_KEY})

    if request.status_code == 200:
        response_json = {
            "solution": [
                "SELECT location.name FROM avenger INNER JOIN location ON avenger.current_location_id=location.id",
                "SELECT location.name FROM avenger_location_log INNER JOIN location ON avenger_location_log.location.id = location.id GROUP BY avenger_location_log.location_id, location.name HAVING COUNT (avenger_location_log.id) > 3",
                "UPDATE stark_satellite SET in_maintenance = TRUE FROM avenger WHERE stark_satellite.location_id = avenger.current_location_id"
            ]
        }
        response = requests.post(url=SOLUTION_URL, headers={"candidate-key":CANDIDATE_KEY}, json=response_json)
        print(response.text)

if __name__ == "__main__":
    main()