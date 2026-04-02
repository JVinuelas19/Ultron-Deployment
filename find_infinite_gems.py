import requests
import json
from dotenv import load_dotenv
import os

load_dotenv()

# Problem 1

KEYWORDS = ["SPACE", "MIND", "REALITY", "TIME", "POWER", "SOUL"]
PROBLEM_URL = os.getenv("PROBLEM_URL_1")
SOLUTION_URL = os.getenv("SOLUTION_URL_1")
CANDIDATE_KEY = os.getenv("CANDIDATE_KEY")

def find_infinite_gems(example):
    matches = []
    for i in range(len(example)): #Row 
        row, column = "", ""
        for j in range(len(example[i])): #Column
            row += example[i][j]
            column += example[j][i]
        for keyword in KEYWORDS:
            if row.find(keyword) != -1:
                matches.append(keyword)
                print(f"Word found in row {i}: {keyword}")
            if column.find(keyword) != -1:
                matches.append(keyword)
                print(f"Word found in column {i}: {keyword}")
    return matches

def main():
    request = requests.get(url=PROBLEM_URL, headers={"candidate-key":CANDIDATE_KEY})

    if request.status_code == 200:
        request_json = json.loads(request.text)
        matrix = request_json["matrix"]
        matches = find_infinite_gems(matrix)
        response_json = {"solution": matches}
        response = requests.post(url=SOLUTION_URL, headers={"candidate-key":CANDIDATE_KEY}, json=response_json)
        print(response.text)
    else:
        print(f"Bad response with status code {request.status_code}")

if __name__ == "__main__":
    main()