from collections.abc import Mapping
from typing import Any, TypeVar, Optional, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..models.document_detail_status import DocumentDetailStatus
from typing import cast

if TYPE_CHECKING:
  from ..models.document_detail_requirements import DocumentDetailRequirements





T = TypeVar("T", bound="DocumentDetail")



@_attrs_define
class DocumentDetail:
    """ Complete document details with all requirements

        Attributes:
            id (str):  Example: Juniper_SRX_SG_ALG_STIG.
            title (str):  Example: Juniper SRX Services Gateway ALG Security Technical Implementation Guide.
            description (str):
            status (DocumentDetailStatus):  Example: accepted.
            published (str): Document publication date in YYYY-MM-DD format Example: 2024-12-19.
            requirements (DocumentDetailRequirements): Requirements mapped by V-ID (e.g., V-214518 as key)
     """

    id: str
    title: str
    description: str
    status: DocumentDetailStatus
    published: str
    requirements: 'DocumentDetailRequirements'
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        from ..models.document_detail_requirements import DocumentDetailRequirements
        id = self.id

        title = self.title

        description = self.description

        status = self.status.value

        published = self.published

        requirements = self.requirements.to_dict()


        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({
            "id": id,
            "title": title,
            "description": description,
            "status": status,
            "published": published,
            "requirements": requirements,
        })

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.document_detail_requirements import DocumentDetailRequirements
        d = dict(src_dict)
        id = d.pop("id")

        title = d.pop("title")

        description = d.pop("description")

        status = DocumentDetailStatus(d.pop("status"))




        published = d.pop("published")

        requirements = DocumentDetailRequirements.from_dict(d.pop("requirements"))




        document_detail = cls(
            id=id,
            title=title,
            description=description,
            status=status,
            published=published,
            requirements=requirements,
        )


        document_detail.additional_properties = d
        return document_detail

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
