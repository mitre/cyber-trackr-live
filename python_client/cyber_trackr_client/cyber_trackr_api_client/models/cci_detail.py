from collections.abc import Mapping
from typing import Any, TypeVar, Optional, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset







T = TypeVar("T", bound="CciDetail")



@_attrs_define
class CciDetail:
    """ Complete CCI details with RMF control mapping

        Attributes:
            cci (str):  Example: CCI-000001.
            cci_definition (str):
            rmf (str):  Example: AC-1.
            family (str):  Example: Access Control.
            name (str):  Example: Access Control Policy And Procedures.
     """

    cci: str
    cci_definition: str
    rmf: str
    family: str
    name: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        cci = self.cci

        cci_definition = self.cci_definition

        rmf = self.rmf

        family = self.family

        name = self.name


        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({
            "cci": cci,
            "cci_definition": cci_definition,
            "rmf": rmf,
            "family": family,
            "name": name,
        })

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        cci = d.pop("cci")

        cci_definition = d.pop("cci_definition")

        rmf = d.pop("rmf")

        family = d.pop("family")

        name = d.pop("name")

        cci_detail = cls(
            cci=cci,
            cci_definition=cci_definition,
            rmf=rmf,
            family=family,
            name=name,
        )


        cci_detail.additional_properties = d
        return cci_detail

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
