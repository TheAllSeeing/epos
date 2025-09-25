from fastapi import APIRouter

from app.business_logic.exceptions import ResourceNotFoundException


class DefaultRouter(APIRouter):
    def __init__(self):
        super().__init__()
        self.api_route('{full_path:path}')(self._handle_unmatched_endpoints)

    @staticmethod
    def _handle_unmatched_endpoints(full_path: str):
        return f'Lol, {full_path}'
