import requests
from datetime import datetime
from zoneinfo import ZoneInfo
import warnings
from bs4 import BeautifulSoup
from typing import List
from JobDescription import JobDescription
from time import sleep

warnings.filterwarnings("ignore")

def parse_french_date(date_str):
    months = {
        "janvier": 1, "février": 2, "mars": 3,
        "avril": 4, "mai": 5, "juin": 6,
        "juillet": 7, "août": 8, "septembre": 9,
        "octobre": 10, "novembre": 11, "décembre": 12,
    }

    day, month, year = date_str.split()
    return datetime(int(year), months[month], int(day), tzinfo=ZoneInfo("Europe/Paris"))

def _get_job(job_id) -> JobDescription:
    url = f"https://candidat.francetravail.fr/api-descriptifoffre/offre/{job_id}"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:141.0) Gecko/20100101 Firefox/141.0",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Referer": f"https://candidat.francetravail.fr/offres/recherche/detail/{job_id}",
        "Connection": "keep-alive",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin"
    }
    response = requests.get(url, headers=headers, verify=False)
    
    if response.status_code == 200:
        data = response.json()

        job_desc = JobDescription(title=data["intituleOffre"], company=data["etablissement"]["libelleEnseigne"], url=f"https://candidat.francetravail.fr/offres/recherche/detail/{job_id}", company_url="",
                                          job_description=response.text, from_platform="FranceTravail")
        job_desc.salary_range = data["salaire"]
        job_desc.published_at = parse_french_date(data["dateDerniereModification"])

        return job_desc

    else:
        return None

def get_job(job_id) -> JobDescription:
    try:
        return _get_job(job_id)
    except:
        sleep(5)
        return _get_job(job_id)


def _get_jobs(search_term)-> List[JobDescription]:
    jobs = []

    url = "https://candidat.francetravail.fr/offres/recherche?lieux=75D&motsCles=" + search_term.lower().replace("\"", "").replace(" ", "+") + "&offresPartenaires=true&rayon=20&tri=0"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:141.0) Gecko/20100101 Firefox/141.0",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Content-Type": "application/json",
        "Origin": "https://candidat.francetravail.fr",
        "Connection": "keep-alive",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin"
    }

    response = requests.post(url, headers=headers)
    #print(response.text)
    # Check response
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, "html.parser")

        job_ids = [
            li.get("data-id-offre")
            for li in soup.select("li.result[data-id-offre]")
        ]

        print(job_ids)

        for job_id in job_ids:
            job = get_job(job_id)
            jobs.append(job)
    else:
        print(f"Request failed with status code {response.status_code}")
    return jobs

def get_jobs(search_term)-> List[JobDescription]:
    try:
        return _get_jobs(search_term)
    except:
        sleep(5)
        return _get_jobs(search_term)


def francetravail_get_jobs(search_term)-> List[JobDescription]:
    unique_objects = get_jobs(search_term)

    return sorted(unique_objects, key=lambda x: x.published_at, reverse=True)

