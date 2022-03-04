from dataclasses import dataclass
from typing import Any, Dict, List, Type, TypeVar, Union
from typing import _GenericAlias as TypingGeneric  # type: ignore
from typing import _SpecialForm as TypingSpecial  # type: ignore
from typing import get_args, get_origin, get_type_hints

import numpy as np
import numpy.typing as npt
import yaml

_PRIMITIVE_TYPES = (int, float, bool, str)
_SPECIAL_TYPES = (npt.NDArray[np.float64],)


def _is_primitive_type(type_class: Any):
    return type_class in _PRIMITIVE_TYPES


Construct = TypeVar("Construct")


def array_constructor(loader: yaml.FullLoader, node: yaml.SequenceNode) -> npt.NDArray[np.float64]:
    """YAML Constructor for numpy arrays."""
    ar: npt.NDArray[np.float64] = np.array(loader.construct_sequence(node, deep=True))
    return ar


yaml.FullLoader.add_constructor("!array", array_constructor)


def load_yaml_from_str(yaml_str: str, construct: Type[Construct]) -> Construct:
    """
    Parses and typechecks the given YAML string, building the given Python construct.

    Checks against the type annotations annotations in the given Python class (`construct`).

    See :func:`load_from_dict` for details on how the contents are parsed and typechecked.

    Args:
        yaml_str: The YAML to parse. Expected to be valid YAML, containing values matching the
                  structure and type of the constructed object.
        construct: Python class to build.

    Returns:
        The constructed Python class (of the type passed in as `construct`)

    Raises:
        TypedYAMLLoadMissingError if a key expected in the config is missing in the file
        TypedYAMLLoadInvalidTypeError if a value in the file does not match the expected type
        ValueError if the file is not valid YAML
    """
    yaml_parsed = yaml.full_load(yaml_str)
    if yaml_parsed is None:
        raise ValueError("Parsing YAML failed")
    return load_from_dict(yaml_parsed, construct)


def load_yaml_from_file(file_path: str, construct: Type[Construct]) -> Construct:
    """
    Loads, parses and typechecks the given YAML file, building the given Python construct.

    Checks against the type annotations annotations in the given Python class (`construct`).

    See :func:`load_from_dict` for details on how the contents are parsed and typechecked.

    Args:
        file_path: The path of the YAML file to open. Expected to be valid YAML, containing values
                   matching the structure and type of the constructed object.
        construct: Python class to build.

    Returns:
        The constructed Python class (of the type passed in as `construct`)

    Raises:
        TypedYAMLLoadMissingError if a key expected in the config is missing in the file
        TypedYAMLLoadInvalidTypeError if a value in the file does not match the expected type
        ValueError if the file is not valid YAML
    """
    with open(file_path, "r") as the_file:
        the_file = yaml.full_load(the_file)
        if the_file is None:
            raise ValueError("Parsing YAML failed")
        result = load_from_dict(the_file, construct)
    return result


def load_from_dict(values: Dict[str, Any], construct: Type[Construct]) -> Construct:
    """
    Loads, parses, and typechecks the given dictionary of key-value pairs.

    Using these values, builds an instance of the Python class specified as the `construct`.
    Typechecks the values against the type annotations as defined in the `construct` class.

    Types that are supported include:
        - Python classes with type annotations
        - Basic types: int, float, bool, str
        - Numpy arrays (float64 dtype)
        - Lists of the above types

    Args:
        values: A dictionary of keys to values to parse
        construct: Python class to build

    Returns:
        The constructed Python class (of the type passed in as `construct`)

    Raises:
        TypedYAMLLoadMissingError if a key expected in the config is missing in the file
        TypedYAMLLoadInvalidTypeError if a value in the file does not match the expected type
        NotImplementedError if attempts to build a structure that is not supported
    """
    result_params: Dict[str, Any] = {}
    types = get_type_hints(construct)
    for key, type_val in types.items():
        if key not in values or values[key] is None:
            is_basic_type = (
                _is_primitive_type(type_val)
                or type_val in _SPECIAL_TYPES
                or isinstance(type_val, (TypingGeneric, TypingSpecial))
            )
            is_allowed_to_be_missing = (  # is a Union[T, None] or Optional[T]
                isinstance(type_val, TypingGeneric)
                and get_origin(type_val) is Union
                and type(None) in get_args(type_val)
            )
            if hasattr(construct, key):
                result_params[key] = getattr(construct, key)
            elif is_allowed_to_be_missing:
                result_params[key] = None
            elif not is_basic_type:
                result_params[key] = load_from_dict({}, construct=type_val)
            else:
                raise TypedYAMLLoadMissingError(key)
        elif _is_primitive_type(type_val):
            value = values[key]
            if isinstance(value, type_val):
                result_params[key] = value
            else:
                raise TypedYAMLLoadInvalidTypeError(key, type_val, type(value))
        elif type_val == npt.NDArray[np.float64]:
            value = values[key]
            if isinstance(value, np.ndarray):
                result_params[key] = value.astype("float64")
            else:
                raise TypedYAMLLoadInvalidTypeError(key, type_val, type(value))
        elif isinstance(type_val, TypingGeneric):
            value = values[key]
            result_params[key] = _unpack_generic(type_val, key, value)
        elif isinstance(type_val, TypingSpecial):
            if type_val is Any:
                result_params[key] = values[key]
            else:
                raise NotImplementedError(f"Handling type {type_val} is currently undefined")
        else:
            value = values[key]
            result_params[key] = load_from_dict(value, construct=type_val)
    return construct(**result_params)


def _unpack_generic(type_val: TypingGeneric, key: str, value: Any) -> Any:
    origin = get_origin(type_val)
    if origin is list:
        if not isinstance(value, List):
            raise TypedYAMLLoadInvalidTypeError(key, type_val, type(value))
        expected_item_type = get_args(type_val)[0]
        return _typecheck_list(value, expected_item_type, key)
    elif origin is Union:
        possible_types = get_args(type_val)
        for union_type in possible_types:
            is_typing_type = isinstance(union_type, (TypingGeneric, TypingSpecial))
            if is_typing_type or not isinstance(None, union_type):

                @dataclass
                class TempConstruct:
                    temp: union_type

                try:
                    result = load_from_dict({"temp": value}, TempConstruct)
                    return result.temp
                except (
                    TypedYAMLLoadInvalidTypeError,
                    TypedYAMLLoadMissingError,
                ):
                    continue
        raise TypedYAMLLoadInvalidTypeError(key, type_val, type(value))
    else:
        raise NotImplementedError(f"Handling type {type_val} is currently undefined")


def _typecheck_list(
    the_list: List[Any], expected_type: Type[Construct], key: str
) -> List[Construct]:
    checked_list: List[Any] = []
    for item in the_list:
        if _is_primitive_type(expected_type):
            if not isinstance(item, expected_type):
                raise TypedYAMLLoadInvalidTypeError(key, expected_type, type(item))
        else:
            item = load_from_dict(item, construct=expected_type)
        checked_list.append(item)
    return checked_list


class TypedYAMLLoadMissingError(Exception):
    """Exception raised when a key expected in the constructed class is missing."""

    def __init__(self, key: str):
        super().__init__(f"Key '{key}' expected to be in the config, but was missing")


class TypedYAMLLoadInvalidTypeError(Exception):
    """Exception raised when a value is not the expected type."""

    def __init__(self, key: str, expected_type: type, actual_type: type):
        super().__init__(
            f"Key '{key}' was supposed to be a {expected_type}, but instead was {actual_type}"
        )
