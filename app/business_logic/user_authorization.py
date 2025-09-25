from app.business_logic.exceptions import UnauthorizedAccessException
from app.models.user import UserResource, UserRole


import logging

class UserAuthorization:
    def __init__(self, user: UserResource):
        self._user = user

    def validate_allowed_preset_management(self):
        logging.info(f"Checking preset management rights for user {self._user.id}")
        if not self._user.is_admin:
            logging.error(f"User {self._user.id} is not authorized to manage presets")
            raise UnauthorizedAccessException('Only admins can manage preset tags and collections', current_user=self._user.id)

    def validate_allowed_create_users(self):
        if not self._user.is_admin:
            raise UnauthorizedAccessException('Only admins can create users', current_user=self._user.id)

    def validate_allowed_search_users(self):
        if not self._user.is_admin:
            raise UnauthorizedAccessException('Only admins can search users', current_user=self._user.id)

    def validate_allowed_target_user(self, target_user_id: str):
        if self._user.id != target_user_id and self._user.role != UserRole.ADMIN:
            raise UnauthorizedAccessException('Non-admin users may only act on their own resources',
                                              current_user=self._user.id, target_user=target_user_id)
