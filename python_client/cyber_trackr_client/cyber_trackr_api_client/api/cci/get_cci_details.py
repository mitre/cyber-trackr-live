from http import HTTPStatus
from typing import Any, Optional, Union, cast

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.cci_detail import CciDetail
from ...models.error import Error
from typing import cast



def _get_kwargs(
    item: str,

) -> dict[str, Any]:
    

    

    

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/cci/{item}".format(item=item,),
    }


    return _kwargs



def _parse_response(*, client: Union[AuthenticatedClient, Client], response: httpx.Response) -> Optional[Union[CciDetail, Error]]:
    if response.status_code == 200:
        response_200 = CciDetail.from_dict(response.json())



        return response_200

    if response.status_code == 500:
        response_500 = Error.from_dict(response.json())



        return response_500

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(*, client: Union[AuthenticatedClient, Client], response: httpx.Response) -> Response[Union[CciDetail, Error]]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    item: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Response[Union[CciDetail, Error]]:
    """ Get CCI details with RMF mapping

     Returns complete CCI details including RMF control mapping

    Args:
        item (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Union[CciDetail, Error]]
     """


    kwargs = _get_kwargs(
        item=item,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    item: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Optional[Union[CciDetail, Error]]:
    """ Get CCI details with RMF mapping

     Returns complete CCI details including RMF control mapping

    Args:
        item (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Union[CciDetail, Error]
     """


    return sync_detailed(
        item=item,
client=client,

    ).parsed

async def asyncio_detailed(
    item: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Response[Union[CciDetail, Error]]:
    """ Get CCI details with RMF mapping

     Returns complete CCI details including RMF control mapping

    Args:
        item (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Union[CciDetail, Error]]
     """


    kwargs = _get_kwargs(
        item=item,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    item: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Optional[Union[CciDetail, Error]]:
    """ Get CCI details with RMF mapping

     Returns complete CCI details including RMF control mapping

    Args:
        item (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Union[CciDetail, Error]
     """


    return (await asyncio_detailed(
        item=item,
client=client,

    )).parsed
