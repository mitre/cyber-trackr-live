from http import HTTPStatus
from typing import Any, Optional, Union, cast

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.document_detail import DocumentDetail
from typing import cast



def _get_kwargs(
    title: str,
    version: str,
    release: str,

) -> dict[str, Any]:
    

    

    

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/scap/{title}/{version}/{release}".format(title=title,version=version,release=release,),
    }


    return _kwargs



def _parse_response(*, client: Union[AuthenticatedClient, Client], response: httpx.Response) -> Optional[DocumentDetail]:
    if response.status_code == 200:
        response_200 = DocumentDetail.from_dict(response.json())



        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(*, client: Union[AuthenticatedClient, Client], response: httpx.Response) -> Response[DocumentDetail]:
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
    *,
    client: Union[AuthenticatedClient, Client],

) -> Response[DocumentDetail]:
    """ Get SCAP document details

     Returns complete SCAP document with all requirements (same structure as STIG)

    Args:
        title (str):
        version (str):
        release (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DocumentDetail]
     """


    kwargs = _get_kwargs(
        title=title,
version=version,
release=release,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    title: str,
    version: str,
    release: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Optional[DocumentDetail]:
    """ Get SCAP document details

     Returns complete SCAP document with all requirements (same structure as STIG)

    Args:
        title (str):
        version (str):
        release (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DocumentDetail
     """


    return sync_detailed(
        title=title,
version=version,
release=release,
client=client,

    ).parsed

async def asyncio_detailed(
    title: str,
    version: str,
    release: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Response[DocumentDetail]:
    """ Get SCAP document details

     Returns complete SCAP document with all requirements (same structure as STIG)

    Args:
        title (str):
        version (str):
        release (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DocumentDetail]
     """


    kwargs = _get_kwargs(
        title=title,
version=version,
release=release,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    title: str,
    version: str,
    release: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Optional[DocumentDetail]:
    """ Get SCAP document details

     Returns complete SCAP document with all requirements (same structure as STIG)

    Args:
        title (str):
        version (str):
        release (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DocumentDetail
     """


    return (await asyncio_detailed(
        title=title,
version=version,
release=release,
client=client,

    )).parsed
