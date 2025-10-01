from collections.abc import Mapping
from typing import Any, TypeVar, Optional, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..types import UNSET, Unset
from typing import Union






T = TypeVar("T", bound="DocumentVersion")



@_attrs_define
class DocumentVersion:
    """ Version information for a specific document release

        Attributes:
            version (str):  Example: 3.
            release (str):  Example: 3.
            link (str):  Example: /stig/Juniper_SRX_Services_Gateway_ALG/3/3.
            date (Union[Unset, str]): File creation/build date in YYYY-MM-DD format (may be empty) Example: 2024-12-19.
            released (Union[Unset, str]): Publication/release date in human-readable format (with leading space) Example:
                30 Jan 2025.
     """

    version: str
    release: str
    link: str
    date: Union[Unset, str] = UNSET
    released: Union[Unset, str] = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        version = self.version

        release = self.release

        link = self.link

        date = self.date

        released = self.released


        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({
            "version": version,
            "release": release,
            "link": link,
        })
        if date is not UNSET:
            field_dict["date"] = date
        if released is not UNSET:
            field_dict["released"] = released

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        version = d.pop("version")

        release = d.pop("release")

        link = d.pop("link")

        date = d.pop("date", UNSET)

        released = d.pop("released", UNSET)

        document_version = cls(
            version=version,
            release=release,
            link=link,
            date=date,
            released=released,
        )


        document_version.additional_properties = d
        return document_version

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
