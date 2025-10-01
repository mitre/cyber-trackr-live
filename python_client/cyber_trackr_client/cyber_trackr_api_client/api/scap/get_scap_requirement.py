from http import HTTPStatus
from typing import Any, Optional, Union, cast

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.error import Error
from ...models.requirement_detail import RequirementDetail
from typing import cast



def _get_kwargs(
    title: str,
    version: str,
    release: str,
    vuln: str,

) -> dict[str, Any]:
    

    

    

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/scap/{title}/{version}/{release}/{vuln}".format(title=title,version=version,release=release,vuln=vuln,),
    }


    return _kwargs



def _parse_response(*, client: Union[AuthenticatedClient, Client], response: httpx.Response) -> Optional[Union[Error, RequirementDetail]]:
    if response.status_code == 200:
        response_200 = RequirementDetail.from_dict(response.json())



        return response_200

    if response.status_code == 500:
        response_500 = Error.from_dict(response.json())



        return response_500

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(*, client: Union[AuthenticatedClient, Client], response: httpx.Response) -> Response[Union[Error, RequirementDetail]]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    title: str,
    version: str,
    release: str,
    vuln: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Response[Union[Error, RequirementDetail]]:
    """ Get individual SCAP requirement details

     Returns complete details for specific SCAP requirement (same structure as STIG requirement)

    Args:
        title (str):
        version (str):
        release (str):
        vuln (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Union[Error, RequirementDetail]]
     """


    kwargs = _get_kwargs(
        title=title,
version=version,
release=release,
vuln=vuln,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    title: str,
    version: str,
    release: str,
    vuln: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Optional[Union[Error, RequirementDetail]]:
    """ Get individual SCAP requirement details

     Returns complete details for specific SCAP requirement (same structure as STIG requirement)

    Args:
        title (str):
        version (str):
        release (str):
        vuln (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Union[Error, RequirementDetail]
     """


    return sync_detailed(
        title=title,
version=version,
release=release,
vuln=vuln,
client=client,

    ).parsed

async def asyncio_detailed(
    title: str,
    version: str,
    release: str,
    vuln: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Response[Union[Error, RequirementDetail]]:
    """ Get individual SCAP requirement details

     Returns complete details for specific SCAP requirement (same structure as STIG requirement)

    Args:
        title (str):
        version (str):
        release (str):
        vuln (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Union[Error, RequirementDetail]]
     """


    kwargs = _get_kwargs(
        title=title,
version=version,
release=release,
vuln=vuln,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    title: str,
    version: str,
    release: str,
    vuln: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Optional[Union[Error, RequirementDetail]]:
    """ Get individual SCAP requirement details

     Returns complete details for specific SCAP requirement (same structure as STIG requirement)

    Args:
        title (str):
        version (str):
        release (str):
        vuln (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Union[Error, RequirementDetail]
     """


    return (await asyncio_detailed(
        title=title,
version=version,
release=release,
vuln=vuln,
client=client,

    )).parsed
