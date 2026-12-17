# https://api.fau.de/doc

# Example usage:
# curl -X 'GET' \
#   'https://api.fau.de/pub/v1/edu/exams?limit=20' \
#   -H 'accept: application/json' \
#   -H 'X-API-KEY: <API_KEY>' \
#   -o exams.json


import json
import math
import os
from pathlib import Path
import requests


def load_local_env() -> None:
    env_file = Path(__file__).resolve().parents[2] / ".env.local"
    if not env_file.is_file():
        return

    for line_number, raw_line in enumerate(
        env_file.read_text(encoding="utf-8").splitlines(), start=1
    ):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ValueError(f"Invalid entry in {env_file} at line {line_number}")

        name, value = line.split("=", 1)
        name = name.strip()
        value = value.strip()
        if not name:
            raise ValueError(f"Missing variable name in {env_file} at line {line_number}")
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]
        os.environ.setdefault(name, value)


load_local_env()



def fetch_fauapi_data(api: str, api_key: str, resource: str, version: str) -> dict:
    print(f"Fetching {resource} from {api} API...")
    base_url = f"https://api.fau.de/pub/{version}/{api}/{resource}"
    output_dir = Path(f"data/{api}/{resource}_pages")
    output_dir.mkdir(parents=True, exist_ok=True)

    limit = 100
    all_data = []

    headers = {
        "accept": "application/json",
        "X-API-KEY": api_key,
    }

    # First request to get total count and first page of data
    response = requests.get(
        base_url,
        params={"limit": limit, "offset": 0},
        headers=headers,
        timeout=60,
    )
    response.raise_for_status()

    data = response.json()

    total = data["pagination"]["total"]
    num_pages = math.ceil(total / limit)

    print(f"Total: {total}")
    print(f"Used Requests: {num_pages}")

    # Save first page of data
    with (output_dir / f"{resource}_0.json").open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    all_data.extend(data["data"])

    # Load remaining pages
    for page in range(1, num_pages):
        offset = page * limit

        response = requests.get(
            base_url,
            params={
                "limit": limit,
                "offset": offset,
            },
            headers=headers,
            timeout=60,
        )
        response.raise_for_status()

        data = response.json()

        with (output_dir / f"{resource}_{offset}.json").open(
            "w", encoding="utf-8"
        ) as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        all_data.extend(data["data"])

    result = {
        "data": all_data,
        "pagination": {
            "limit": limit,
            "count": len(all_data),
            "total": total,
            "offset": 0,
            "remaining": 0,
            "page": 1,
        },
    }

    print(f"{len(all_data)} entries.")

    return result



API_KEY_EDU = os.environ["API_KEY_EDU"]
RESOURCES_EDU = ["coursesOfStudy", "degrees", "subjectAreas", "subjects", "subjectShare", "commonDegrees", "commonSubjects", "commonUniversities", "commonCountries", "erTrees", "modules", "exams"]

for resource in RESOURCES_EDU:
    result = fetch_fauapi_data("edu", API_KEY_EDU, resource, "v1")    
    with open(f"data/edu/{resource}.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


# API_KEY_FAUDIR = os.environ["API_KEY_FAUDIR"]
# RESOURCES_FAUDIR = ["persons", "organizations", "contacts"]

# for resource in RESOURCES_FAUDIR:
#     result = fetch_fauapi_data("opendir", API_KEY_FAUDIR, resource, "v1")    
#     with open(f"data/opendir/{resource}.json", "w", encoding="utf-8") as f:
#         json.dump(result, f, ensure_ascii=False, indent=2)


# API_KEY_VZ = os.environ["API_KEY_VZ"]
# RESOURCES_VZ = ["educationEvents"]

# for resource in RESOURCES_VZ:
#     result = fetch_fauapi_data("vz", API_KEY_VZ, resource, "v3")    
#     with open(f"data/vz/{resource}.json", "w", encoding="utf-8") as f:
#         json.dump(result, f, ensure_ascii=False, indent=2)