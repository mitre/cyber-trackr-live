from collections.abc import Mapping
from typing import Any, TypeVar, Optional, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..models.rmf_control_detail_baseline_item import RmfControlDetailBaselineItem
from typing import cast

if TYPE_CHECKING:
  from ..models.assessment_procedure import AssessmentProcedure





T = TypeVar("T", bound="RmfControlDetail")



@_attrs_define
class RmfControlDetail:
    """ Complete RMF control details with CCI mappings

        Attributes:
            number (str):  Example: AC-1.
            title (str):  Example: POLICY AND PROCEDURES.
            family (str):  Example: ACCESS CONTROL.
            baseline (list[RmfControlDetailBaselineItem]):  Example: ['LOW', 'MODERATE', 'HIGH', 'PRIVACY'].
            statements (str):
            assessment_procedures (list['AssessmentProcedure']):
     """

    number: str
    title: str
    family: str
    baseline: list[RmfControlDetailBaselineItem]
    statements: str
    assessment_procedures: list['AssessmentProcedure']
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        from ..models.assessment_procedure import AssessmentProcedure
        number = self.number

        title = self.title

        family = self.family

        baseline = []
        for baseline_item_data in self.baseline:
            baseline_item = baseline_item_data.value
            baseline.append(baseline_item)



        statements = self.statements

        assessment_procedures = []
        for assessment_procedures_item_data in self.assessment_procedures:
            assessment_procedures_item = assessment_procedures_item_data.to_dict()
            assessment_procedures.append(assessment_procedures_item)




        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({
            "number": number,
            "title": title,
            "family": family,
            "baseline": baseline,
            "statements": statements,
            "assessment_procedures": assessment_procedures,
        })

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.assessment_procedure import AssessmentProcedure
        d = dict(src_dict)
        number = d.pop("number")

        title = d.pop("title")

        family = d.pop("family")

        baseline = []
        _baseline = d.pop("baseline")
        for baseline_item_data in (_baseline):
            baseline_item = RmfControlDetailBaselineItem(baseline_item_data)



            baseline.append(baseline_item)


        statements = d.pop("statements")

        assessment_procedures = []
        _assessment_procedures = d.pop("assessment_procedures")
        for assessment_procedures_item_data in (_assessment_procedures):
            assessment_procedures_item = AssessmentProcedure.from_dict(assessment_procedures_item_data)



            assessment_procedures.append(assessment_procedures_item)


        rmf_control_detail = cls(
            number=number,
            title=title,
            family=family,
            baseline=baseline,
            statements=statements,
            assessment_procedures=assessment_procedures,
        )


        rmf_control_detail.additional_properties = d
        return rmf_control_detail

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
