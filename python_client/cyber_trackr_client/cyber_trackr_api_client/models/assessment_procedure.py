from collections.abc import Mapping
from typing import Any, TypeVar, Optional, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset







T = TypeVar("T", bound="AssessmentProcedure")



@_attrs_define
class AssessmentProcedure:
    """ Assessment procedure linking RMF control sub-parts to CCIs

        Attributes:
            assessment_procedures (str):  Example: AC-1.3.
            cci (str):  Example: CCI-000001.
            description (str):
     """

    assessment_procedures: str
    cci: str
    description: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        assessment_procedures = self.assessment_procedures

        cci = self.cci

        description = self.description


        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({
            "assessment_procedures": assessment_procedures,
            "cci": cci,
            "description": description,
        })

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        assessment_procedures = d.pop("assessment_procedures")

        cci = d.pop("cci")

        description = d.pop("description")

        assessment_procedure = cls(
            assessment_procedures=assessment_procedures,
            cci=cci,
            description=description,
        )


        assessment_procedure.additional_properties = d
        return assessment_procedure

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
