import json
from contextlib import contextmanager
from dataclasses import field
from typing import Literal, Dict

import requests
from loguru import logger
from pydantic import JsonValue, ValidationError, BaseModel, TypeAdapter
from requests import session

from app.business_logic.exceptions import ServiceUnavailableException, ProcessingError, ResourceNotFoundException, \
    AuthenticationException
from app.utils.stack_auth_client.config import StackAuthConfig
from app.utils.stack_auth_client.models import StackAuthRequestHeaders, AuthenticationAccessType, StackAuthUser, \
    StackAuthAuthenticationHeaders, StackAuthUserUpdateRequest, StackAuthUserDeletionResponse, \
    StackAuthPaginatedResponse, StackAuthUserCreationRequest


class StackAuthClientException(ProcessingError):
    status_code: int
    stack_auth_message: str
    service_name: Literal['Stack Auth'] = 'Stack Auth'

class StackAuthServerException(ServiceUnavailableException):
    status_code: int
    stack_auth_message: str
    service_name: Literal['Stack Auth'] = 'Stack Auth'

class StackAuthConnectionException(ServiceUnavailableException):
    service_name: Literal['Stack Auth'] = 'Stack Auth'


USERS_ENDPOINT = '/api/v1/users'

class StackAuthClient:
    def __init__(self, config: StackAuthConfig):
        self._config = config
        self._session = session()

        self._session.headers = StackAuthRequestHeaders(
            access_type=AuthenticationAccessType.SERVER,
            project_id=self._config.project_id,
            secret_server_key=self._config.secret_server_key,
        ).model_dump(mode='json', by_alias=True, exclude_unset=True)

    def search_users(self, *,
                     team_id: str | None = None,
                     limit: int | None = None,
                     cursor: str | None = None,
                     order_by: str | None = None,
                     desc: bool | None = None,
                     query: str | None = None):
        return self._make_request('GET', USERS_ENDPOINT,
                                  team_id=team_id, limit=limit, cursor=cursor,
                                  order_by=order_by, desc=desc, query=query,
                                  response_model=StackAuthPaginatedResponse[StackAuthUser])

    def get_user(self, user_id: str) -> StackAuthUser:
        return self._make_request('GET', f'{USERS_ENDPOINT}/{user_id}', response_model=StackAuthUser)

    def create_user(self, user: StackAuthUserCreationRequest) -> StackAuthUser:
        with self._handle_client_exceptions():
            return self._make_request('POST', USERS_ENDPOINT, body=user,
                                      response_model=StackAuthUser)

    def update_user(self, user_id: str, user: StackAuthUserUpdateRequest) -> StackAuthUser:
        with self._handle_client_exceptions(resource_ref=user_id):
            return self._make_request('PATCH', f'{USERS_ENDPOINT}/{user_id}', body=user,
                                      response_model=StackAuthUser)

    def delete_user(self, user_id: str) -> StackAuthUserDeletionResponse:
        with self._handle_client_exceptions(resource_ref=user_id):
            return self._make_request('DELETE', f'{USERS_ENDPOINT}/{user_id}',
                                      response_model=StackAuthUserDeletionResponse)


    def get_self(self, access_token: str) -> StackAuthUser:
        headers = StackAuthAuthenticationHeaders(
            **self._session.headers,
            access_token=access_token
        )
        try:
            return self._make_request('GET', "/api/v1/users/me", headers=headers, response_model=StackAuthUser)
        except StackAuthClientException as e:
            if e.status_code == 401:
                raise AuthenticationException(json.loads(e.stack_auth_message)['error'])
            raise


    @contextmanager
    def _handle_client_exceptions(self, resource_ref: str | None = None):
        try:
            yield
        except StackAuthClientException as e:
            if e.status_code == 404 and resource_ref:
                raise ResourceNotFoundException('No such user', ref=resource_ref)
            raise

    def _make_request[TResponse](
            self, method: str, uri: str, *, response_model: type[TResponse],
            headers: StackAuthRequestHeaders = None, body: BaseModel | None = None,
            **query_params: JsonValue
    ) -> TResponse:
        logger.debug('Making stack auth request', method=method, uri=uri)
        try:
            response = self._session.request(
                method, self._config.hostname + uri,
                headers=headers.model_dump(mode='json', by_alias=True, exclude_unset=True) if headers else None,
                json=body.model_dump(mode='json', by_alias=True) if body else None,
                params={k: v for k, v in query_params.items() if v},
                timeout=self._config.requests_timeout.total_seconds()
            )
        except requests.exceptions.RequestException as e:
            raise StackAuthConnectionException('Failed to make Stack auth request') from e

        if 400 <= response.status_code < 500:
            raise StackAuthClientException('Server made invalid request to Stack Auth',
                                           status_code=response.status_code, stack_auth_message=response.text)

        if 500 <= response.status_code < 600:
            raise StackAuthServerException(f'Stack auth encountered a server error',
                                           status_code=response.status_code, stack_auth_message=response.text)

        try:
            logger.info('Made stack auth request')
            return TypeAdapter(response_model).validate_python(response.json())
        except ValidationError as e:
            raise StackAuthServerException('Received malformed output from StackAuth',
                                           status_code=response.status_code, stack_auth_message=response.text)
