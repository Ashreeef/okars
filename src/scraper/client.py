import time
import uuid

import httpx

API_URL = "https://api.ouedkniss.com/graphql"

_BASE_HEADERS = {
    "accept": "*/*",
    "accept-language": "ar",
    "content-type": "application/json",
    "locale": "ar",
    "origin": "https://www.ouedkniss.com",
    "referer": "https://www.ouedkniss.com/",
    "user-agent": (
        "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1"
    ),
    "x-app-version": "3.5.3",
    "x-referer": "https://www.ouedkniss.com/automobiles_vehicules/1",
}


class OuedknissClient:
    def __init__(self):
        self._track_id = str(uuid.uuid4())
        self._session = httpx.Client(timeout=30)

    def _headers(self) -> dict:
        return {
            **_BASE_HEADERS,
            "x-track-id": self._track_id,
            "x-track-timestamp": str(int(time.time())),
        }

    def query(self, operation_name: str, query: str, variables: dict) -> dict:
        resp = self._session.post(
            API_URL,
            headers=self._headers(),
            json={"operationName": operation_name, "variables": variables, "query": query},
        )
        resp.raise_for_status()
        data = resp.json()
        if "errors" in data:
            raise RuntimeError(f"GraphQL errors: {data['errors']}")
        return data["data"]

    def close(self):
        self._session.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
