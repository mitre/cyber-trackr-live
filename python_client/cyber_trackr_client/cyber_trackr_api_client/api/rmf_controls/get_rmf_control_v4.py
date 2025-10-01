from http import HTTPStatus
from typing import Any, Optional, Union, cast

import httpx

from ...client import AuthenticatedClient, Client
from ...types import Response, UNSET
from ... import errors

from ...models.rmf_control_detail import RmfControlDetail
from typing import cast



def _get_kwargs(
    control: str,

) -> dict[str, Any]:
    

    

    

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/rmf/4/{control}".format(control=control,),
    }


    return _kwargs



def _parse_response(*, client: Union[AuthenticatedClient, Client], response: httpx.Response) -> Optional[RmfControlDetail]:
    if response.status_code == 200:
        response_200 = RmfControlDetail.from_dict(response.json())



        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(*, client: Union[AuthenticatedClient, Client], response: httpx.Response) -> Response[RmfControlDetail]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    control: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Response[RmfControlDetail]:
    """ Get RMF revision 4 control details

     Returns complete RMF control details including CCI mappings

    Args:
        control (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RmfControlDetail]
     """


    kwargs = _get_kwargs(
        control=control,

    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)

def sync(
    control: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Optional[RmfControlDetail]:
    """ Get RMF revision 4 control details

     Returns complete RMF control details including CCI mappings

    Args:
        control (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RmfControlDetail
     """


    return sync_detailed(
        control=control,
client=client,

    ).parsed

async def asyncio_detailed(
    control: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Response[RmfControlDetail]:
    """ Get RMF revision 4 control details

     Returns complete RMF control details including CCI mappings

    Args:
        control (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RmfControlDetail]
     """


    kwargs = _get_kwargs(
        control=control,

    )

    response = await client.get_async_httpx_client().request(
        **kwargs
    )

    return _build_response(client=client, response=response)

async def asyncio(
    control: str,
    *,
    client: Union[AuthenticatedClient, Client],

) -> Optional[RmfControlDetail]:
    """ Get RMF revision 4 control details

     Returns complete RMF control details including CCI mappings

    Args:
        control (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RmfControlDetail
     """


    return (await asyncio_detailed(
        control=control,
client=client,

    )).parsed
