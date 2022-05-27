"""
Classes related to loading and defining system config.

Deserializing YAML
------------------

Handles deserializing data from YAML files to inflate instances of Python classes
(otherwise known as a "Construct"), using the type annotations contained in those classes to
typecheck. Values are pulled from the parsed YAML file based on the fields defined in the class, so
extraneous values are ignored. Other Python classes within the construct are recursively inflated.

For example:

.. code-block:: python

    @dataclass
    class SubsystemConfig:
        name: str

    @dataclass
    class ApplicationConfig:
        x: int
        y: SubsystemConfig

    # given a yaml file, config.yml, with the following contents:
    # x: 5
    # y:
    #   name: foo
    # z: bar

    from project_otto.config_deserialization import load_yaml_from_file

    config: ApplicationConfig = load_yaml_from_file("config.yml", ApplicationConfig)
    assert config.x == 5
    assert config.y.name == "foo"
"""

from ._custom_parse import CustomParseFromConfigPrimitive, PrimitiveConfigType
from ._loader import (
    TypedYAMLLoadCustomParseFailedError,
    TypedYAMLLoadDictionaryKeyParseError,
    TypedYAMLLoadInvalidTypeError,
    TypedYAMLLoadMissingError,
    TypedYAMLLoadSyntaxError,
    load_from_config_object,
    load_merged_yaml_from_files,
    load_yaml_from_file,
    load_yaml_from_str,
)
from ._type_categories import PrimitiveType

__all__ = [
    "TypedYAMLLoadInvalidTypeError",
    "TypedYAMLLoadMissingError",
    "TypedYAMLLoadCustomParseFailedError",
    "TypedYAMLLoadDictionaryKeyParseError",
    "TypedYAMLLoadSyntaxError",
    "load_yaml_from_file",
    "load_merged_yaml_from_files",
    "load_yaml_from_str",
    "load_from_config_object",
    "CustomParseFromConfigPrimitive",
    "PrimitiveConfigType",
    "PrimitiveType",
]
