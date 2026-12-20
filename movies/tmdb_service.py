import requests
from django.conf import settings

BASE_URL = "https://api.themoviedb.org/3"

HEADERS = {
    "accept": "application/json",
    "Authorization": f"Bearer {settings.TMDB_ACCESS_TOKEN}"
}


def get_movies(endpoint, params=None):

    try:
        response = requests.get(
            f"{BASE_URL}/{endpoint}",
            headers=HEADERS,
            params=params,
            timeout=30
        )

        print("TMDB STATUS:", response.status_code)
        print("TMDB RESPONSE:", response.text[:500])

        response.raise_for_status()

        return response.json()

    except requests.exceptions.SSLError as e:
        print("TMDB SSL ERROR:", repr(e))
        raise

    except requests.exceptions.RequestException as e:
        print("TMDB REQUEST ERROR:", repr(e))
        raise