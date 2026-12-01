"""Experimental read-only client for Leghe Fantacalcio."""
from aiohttp import ClientError, ClientTimeout

BASE = "https://apileague.fantacalcio.it"


class ApiError(Exception):
    pass


class AuthError(ApiError):
    pass


class TeamError(AuthError):
    pass


class TokenError(AuthError):
    pass


class CompetitionError(AuthError):
    pass


class Api:
    def __init__(self, session, config):
        self.session = session
        self.config = config
        self.token = None
        self.division = "A"

    async def request(self, method, path, **kwargs):
        headers = {"app_key": "ICiELOObd5DF5uJEATi77CRvHiiRuMU0",
                   "Accept": "application/json",
                   "Origin": "https://leghe.fantacalcio.it"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        try:
            async with self.session.request(method, BASE + path, headers=headers,
                    timeout=ClientTimeout(total=30), allow_redirects=False, **kwargs) as response:
                if response.status in (401, 403):
                    raise AuthError(f"HTTP {response.status} at {path.split('/')[1]}")
                if response.status != 200:
                    raise ApiError(f"HTTP {response.status}")
                result = await response.json(content_type=None)
                if not isinstance(result, dict):
                    raise ApiError("Unexpected response")
                return result
        except (ClientError, TimeoutError, ValueError):
            raise ApiError("Network or response error") from None

    async def login(self):
        self.token = None
        result = await self.request("POST", "/onboarding/v1/login", json={
            "username": self.config["username"].strip(), "password": self.config["password"]})
        if not result.get("success"):
            raise AuthError("Login rejected")
        data = result.get("data") or {}
        for league in data.get("leghe", []):
            if str(league.get("id_squadra")) == str(self.config["team_id"]):
                self.token = league.get("jwt")
                self.division = league.get("divisione") or "A"
                if self.token:
                    return
                raise TokenError("Team found but JWT missing")
        raise TeamError("Team not found in login response")

    async def fetch(self):
        if not self.token:
            await self.login()
        path = f"/gaming/v1/teamLineup/visualizza/{self.division}/{self.config['competition_id']}"
        try:
            result = await self.request("GET", path)
        except AuthError:
            await self.login()
            try:
                result = await self.request("GET", path)
            except AuthError:
                raise CompetitionError("Competition access rejected") from None
        if result.get("success") is False:
            raise ApiError("API rejected request")
        data = result.get("data", result)
        if not isinstance(data, dict) or not any(k in data for k in ("teamLineupDto", "lineUpInfo")):
            raise ApiError("Unexpected lineup schema")
        dto = data.get("teamLineupDto") or {}
        if not isinstance(dto, dict):
            raise ApiError("Unexpected lineup schema")
        return {"matchday": dto.get("mday"), "competition_matchday": dto.get("cmday")}
