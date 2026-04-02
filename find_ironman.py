import requests
import json
import time
from dotenv import load_dotenv
import os

load_dotenv()
# Problem 3

IRONMAN_LOCATION = os.getenv("IRONMAN_LOCATION")
PROBLEM_URL = os.getenv("PROBLEM_URL_3")
SOLUTION_URL = os.getenv("SOLUTION_URL_3")
CANDIDATE_KEY = os.getenv("CANDIDATE_KEY")
STARTING_FUEL = 100
TRAVEL_FUEL = 10
MIN_FUEL = 30
WEATHER = {
    "Despejado":0,
    "Lluvia":-0.2,
    "Tormenta":-2,
    "Viento en contra":-1.5
}
STARTING_SATELLITE_ID = 1
MAX_TIMEOUT = 15

def extract_satellites(satellites):
    found_satellites = {}
    for satellite in satellites:
        found_satellites.update({satellite['id']:satellite['location']})
    return found_satellites

def define_start_and_end(found_satellites, ironman_location):
    start = STARTING_SATELLITE_ID
    for key, value in found_satellites.items():
        if value == ironman_location:
            end = key
    print(f"Starting point is {found_satellites[start]} and ending point is {found_satellites[end]}")
    return start, end

def calculate_remaining_fuel(satellites, current_route):
    weather_cost = 0
    travels = len(current_route)-1
    for route in current_route:
        weather_cost += WEATHER[satellites[route-1]['weather']]
    fuel = STARTING_FUEL - travels*TRAVEL_FUEL + weather_cost
    return fuel

def calculate_routes(city_id, current_route, fuel, routemap, start_time):
    current_satellite = satellites[city_id-1]
    weather = current_satellite['weather']
    locations_visited = []
    next_satellites = current_satellite["nearest_sats"]
    #If end is reachable from next location tries to execute remaining travels
    if end in next_satellites:
        if fuel < 2*TRAVEL_FUEL - WEATHER[weather] - WEATHER[satellites[end-1]['weather']]:
            return False
        else:
            current_route.append(city_id)
            current_route.append(end)
            fuel -= TRAVEL_FUEL + WEATHER[weather] 
            #If route is repeated we end the cycle
            if current_route in routemap:
                return True
            else:
                new_route = list(current_route)
                routemap.append(new_route)
                current_route.pop(-1)
                current_route.pop(-1)
                return False
    #Otherwise look for nearest satellites and exhaust options
    for option in next_satellites:
        if not option in locations_visited and not option in current_route:
            locations_visited.append(option)
            if fuel < TRAVEL_FUEL - WEATHER[weather]:
                fuel += TRAVEL_FUEL - WEATHER[weather]
                current_route.pop(-1)
                return False
            fuel -= TRAVEL_FUEL + WEATHER[weather]
            

            if not city_id in current_route:
                current_route.append(city_id)
            if not calculate_routes(option, current_route, fuel, routemap, start_time):
                fuel += TRAVEL_FUEL - WEATHER[weather]
            else:
                return True

    #If options are exhausted backtrack to previous location
    current_route.pop(-1)
    
    if time.time() - start_time > MAX_TIMEOUT:
        raise TimeoutError("Time for obtaining routes has expired.")
    return False


request = requests.get(url=PROBLEM_URL, headers={"candidate-key":CANDIDATE_KEY})
ironman_location = json.loads(requests.get(url=IRONMAN_LOCATION, headers={"candidate-key":CANDIDATE_KEY}).text)
ironman_location = ironman_location['ironman_location']
fuel = STARTING_FUEL

if request.status_code == 200: 
    routemap, current_route, solutions = [], [], []
    request_json = json.loads(request.text)
    satellites = request_json["satellites"]
    found_satellites = extract_satellites(satellites)
    starting_location, end = define_start_and_end(found_satellites, ironman_location)
    print(f"Starting location is {starting_location}. Target location is {end}")
    route_found = False
    try:
        start_time = time.time()
        while not route_found:
            route_found = calculate_routes(starting_location, current_route, fuel, routemap, start_time)
        
    except TimeoutError as timeout_error:
        print(timeout_error)

    if route_found:
        best_route = []
        best_fuel = 0
        for route in routemap:
            solution = []
            final_fuel = calculate_remaining_fuel(satellites, route)                
            for city in route:
                solution.append(satellites[city-1]['location'])
            if final_fuel > best_fuel:
                best_route = list(solution)
                best_fuel = final_fuel
            print(f"Route found following these locations: {solution} with final fuel: {final_fuel}")

        response_json = {
            "solution": best_route,
            "final_fuel":best_fuel
        }
        print(response_json)
        response = requests.post(url=SOLUTION_URL, headers={"candidate-key":CANDIDATE_KEY}, json=response_json)
        print(response.text)    