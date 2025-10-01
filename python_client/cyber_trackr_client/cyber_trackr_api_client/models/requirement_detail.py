from collections.abc import Mapping
from typing import Any, TypeVar, Optional, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..models.requirement_detail_severity import RequirementDetailSeverity
from ..types import UNSET, Unset
from typing import cast
from typing import cast, Union
from typing import Union






T = TypeVar("T", bound="RequirementDetail")



@_attrs_define
class RequirementDetail:
    """ Complete requirement details with implementation guidance

        Attributes:
            id (str):  Example: V-214518.
            rule (str):  Example: SV-214518r997541_rule.
            severity (RequirementDetailSeverity):
            requirement_title (str):
            check_text (str):
            fix_text (str):
            requirement_description (Union[Unset, str]):
            mitigation_statement (Union[None, Unset, str]):
            identifiers (Union[Unset, list[str]]):  Example: ['V-66003', 'SV-80493', 'CCI-000213'].
            check_id (Union[Unset, str]): Check procedure identifier
            fix_id (Union[Unset, str]): Fix procedure identifier
            group (Union[Unset, str]): Requirement group identifier
            version (Union[Unset, str]): Requirement version
            stig (Union[Unset, str]): Parent STIG identifier
            stig_title (Union[Unset, str]): Parent STIG title
            stig_description (Union[Unset, str]): Parent STIG description
            stig_published (Union[Unset, str]): Parent STIG publication date
            stig_status (Union[Unset, str]): Parent STIG status
     """

    id: str
    rule: str
    severity: RequirementDetailSeverity
    requirement_title: str
    check_text: str
    fix_text: str
    requirement_description: Union[Unset, str] = UNSET
    mitigation_statement: Union[None, Unset, str] = UNSET
    identifiers: Union[Unset, list[str]] = UNSET
    check_id: Union[Unset, str] = UNSET
    fix_id: Union[Unset, str] = UNSET
    group: Union[Unset, str] = UNSET
    version: Union[Unset, str] = UNSET
    stig: Union[Unset, str] = UNSET
    stig_title: Union[Unset, str] = UNSET
    stig_description: Union[Unset, str] = UNSET
    stig_published: Union[Unset, str] = UNSET
    stig_status: Union[Unset, str] = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        id = self.id

        rule = self.rule

        severity = self.severity.value

        requirement_title = self.requirement_title

        check_text = self.check_text

        fix_text = self.fix_text

        requirement_description = self.requirement_description

        mitigation_statement: Union[None, Unset, str]
        if isinstance(self.mitigation_statement, Unset):
            mitigation_statement = UNSET
        else:
            mitigation_statement = self.mitigation_statement

        identifiers: Union[Unset, list[str]] = UNSET
        if not isinstance(self.identifiers, Unset):
            identifiers = self.identifiers



        check_id = self.check_id

        fix_id = self.fix_id

        group = self.group

        version = self.version

        stig = self.stig

        stig_title = self.stig_title

        stig_description = self.stig_description

        stig_published = self.stig_published

        stig_status = self.stig_status


        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({
            "id": id,
            "rule": rule,
            "severity": severity,
            "requirement-title": requirement_title,
            "check-text": check_text,
            "fix-text": fix_text,
        })
        if requirement_description is not UNSET:
            field_dict["requirement-description"] = requirement_description
        if mitigation_statement is not UNSET:
            field_dict["mitigation-statement"] = mitigation_statement
        if identifiers is not UNSET:
            field_dict["identifiers"] = identifiers
        if check_id is not UNSET:
            field_dict["check-id"] = check_id
        if fix_id is not UNSET:
            field_dict["fix-id"] = fix_id
        if group is not UNSET:
            field_dict["group"] = group
        if version is not UNSET:
            field_dict["version"] = version
        if stig is not UNSET:
            field_dict["stig"] = stig
        if stig_title is not UNSET:
            field_dict["stig-title"] = stig_title
        if stig_description is not UNSET:
            field_dict["stig-description"] = stig_description
        if stig_published is not UNSET:
            field_dict["stig-published"] = stig_published
        if stig_status is not UNSET:
            field_dict["stig-status"] = stig_status

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        rule = d.pop("rule")

        severity = RequirementDetailSeverity(d.pop("severity"))




        requirement_title = d.pop("requirement-title")

        check_text = d.pop("check-text")

        fix_text = d.pop("fix-text")

        requirement_description = d.pop("requirement-description", UNSET)

        def _parse_mitigation_statement(data: object) -> Union[None, Unset, str]:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(Union[None, Unset, str], data)

        mitigation_statement = _parse_mitigation_statement(d.pop("mitigation-statement", UNSET))


        identifiers = cast(list[str], d.pop("identifiers", UNSET))


        check_id = d.pop("check-id", UNSET)

        fix_id = d.pop("fix-id", UNSET)

        group = d.pop("group", UNSET)

        version = d.pop("version", UNSET)

        stig = d.pop("stig", UNSET)

        stig_title = d.pop("stig-title", UNSET)

        stig_description = d.pop("stig-description", UNSET)

        stig_published = d.pop("stig-published", UNSET)

        stig_status = d.pop("stig-status", UNSET)

        requirement_detail = cls(
            id=id,
            rule=rule,
            severity=severity,
            requirement_title=requirement_title,
            check_text=check_text,
            fix_text=fix_text,
            requirement_description=requirement_description,
            mitigation_statement=mitigation_statement,
            identifiers=identifiers,
            check_id=check_id,
            fix_id=fix_id,
            group=group,
            version=version,
            stig=stig,
            stig_title=stig_title,
            stig_description=stig_description,
            stig_published=stig_published,
            stig_status=stig_status,
        )


        requirement_detail.additional_properties = d
        return requirement_detail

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
