from typing import Any, Dict, Protocol, Sequence, TypeVar, Union, runtime_checkable

from ._type_categories import PrimitiveType

PrimitiveConfigType = Union[
    PrimitiveType, Sequence["PrimitiveConfigType"], Dict[Any, "PrimitiveConfigType"]
]

T = TypeVar("T", covariant=True)


@runtime_checkable
class CustomParseFromConfigPrimitive(Protocol[T]):
    """
    When implemented by a type, defines a custom config deserialization strategy.
    """

    @classmethod
    def parse_from_config_primitive(cls, value: PrimitiveConfigType) -> T:
        """
        Construct an instance of this class from the given primitive value.

        Raises an exception if the value is illegal.
        """
        ...
