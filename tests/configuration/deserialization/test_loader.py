import re
from dataclasses import dataclass
from tempfile import TemporaryDirectory
from typing import Any, List, Optional

import pytest

from project_otto.configuration.deserialization import (
    TypedYAMLLoadInvalidTypeError,
    TypedYAMLLoadMissingError,
    load_yaml_from_file,
)


def _create_test_config_file(config: str):
    """
    Creates a temporary config file based on the given config.

    Args:
        config: The contents to be written to the config file. Assumed to be valid YAML.

    Returns:
        A pointer to the temporary file.
    """
    dir_pointer = TemporaryDirectory()
    with open(dir_pointer.name + "\\config.yaml", "w") as file:
        _ = file.write(config)
        _ = file.seek(0)
    return dir_pointer


@dataclass
class BasicTestConfiguration:
    foo: int
    bar: float
    baz: bool
    whatever: str


@dataclass
class BasicTestApplicationConfiguration:
    test: BasicTestConfiguration


def test_load_basic_valid_config():
    config = """test:
    foo: 42
    bar: 1.54
    baz: true
    whatever: whatever"""
    with _create_test_config_file(config) as dir_pointer:
        assert load_yaml_from_file(
            dir_pointer + "\\config.yaml", BasicTestApplicationConfiguration
        ) == BasicTestApplicationConfiguration(BasicTestConfiguration(42, 1.54, True, "whatever"))


def test_load_basic_invalid_config_type():
    config = """test:
    foo: 42
    bar: 1..54
    baz: true
    whatever: whatever"""
    with pytest.raises(
        TypedYAMLLoadInvalidTypeError,
        match="Key 'bar' was supposed to be a <class 'float'>, but instead was <class 'str'>",
    ):
        with _create_test_config_file(config) as dir_pointer:
            _ = load_yaml_from_file(
                dir_pointer + "\\config.yaml", BasicTestApplicationConfiguration
            )


def test_load_basic_coercion():
    config = """test:
    foo: 42
    bar: 1
    baz: true
    whatever: whatever"""
    with pytest.raises(
        TypedYAMLLoadInvalidTypeError,
        match="Key 'bar' was supposed to be a <class 'float'>, but instead was <class 'int'>",
    ):
        with _create_test_config_file(config) as dir_pointer:
            _ = load_yaml_from_file(
                dir_pointer + "\\config.yaml", BasicTestApplicationConfiguration
            )
    config = """test:
    foo: 42
    bar: 1.
    baz: true
    whatever: whatever"""
    with _create_test_config_file(config) as dir_pointer:
        assert load_yaml_from_file(
            dir_pointer + "\\config.yaml", BasicTestApplicationConfiguration
        ) == BasicTestApplicationConfiguration(BasicTestConfiguration(42, 1.0, True, "whatever"))


def test_load_basic_invalid_config_missing():
    config = """test:
    foo: 42
    bar: 1.54
    whatever: whatever"""
    with pytest.raises(
        TypedYAMLLoadMissingError,
        match="Key 'baz' expected to be in the config, but was missing",
    ):
        with _create_test_config_file(config) as dir_pointer:
            _ = load_yaml_from_file(
                dir_pointer + "\\config.yaml", BasicTestApplicationConfiguration
            )


def test_load_empty_config():
    config = ""
    with pytest.raises(ValueError):
        with _create_test_config_file(config) as dir_pointer:
            _ = load_yaml_from_file(
                dir_pointer + "\\config.yaml", BasicTestApplicationConfiguration
            )


@dataclass
class ListTestConfiguration:
    a_list: List[int]


@dataclass
class ListTestApplicationConfiguration:
    test: ListTestConfiguration


def test_load_list_valid_list():
    config = """test:
    a_list: [1, 5, 4]"""
    with _create_test_config_file(config) as dir_pointer:
        assert load_yaml_from_file(
            dir_pointer + "\\config.yaml", ListTestApplicationConfiguration
        ) == ListTestApplicationConfiguration(ListTestConfiguration([1, 5, 4]))


def test_load_list_invalid_list_item():
    config = """test:
    a_list: [1, a, 4]"""
    with pytest.raises(
        TypedYAMLLoadInvalidTypeError,
        match="Key 'a_list' was supposed to be a <class 'int'>, but instead was <class 'str'>",
    ):
        with _create_test_config_file(config) as dir_pointer:
            _ = load_yaml_from_file(dir_pointer + "\\config.yaml", ListTestApplicationConfiguration)


def test_load_list_valid_empty():
    config = """test:
    a_list: []"""
    with _create_test_config_file(config) as dir_pointer:
        assert load_yaml_from_file(
            dir_pointer + "\\config.yaml", ListTestApplicationConfiguration
        ) == ListTestApplicationConfiguration(ListTestConfiguration([]))


def test_load_list_invalid_config_type():
    config = """test:
    a_list: 154"""
    with pytest.raises(
        TypedYAMLLoadInvalidTypeError,
        match=re.escape(
            "Key 'a_list' was supposed to be a typing.List[int], but instead was <class 'int'>"
        ),
    ):
        with _create_test_config_file(config) as dir_pointer:
            _ = load_yaml_from_file(dir_pointer + "\\config.yaml", ListTestApplicationConfiguration)


def test_load_list_invalid_config_missing():
    config = """test:
    bar: 1"""
    with pytest.raises(
        TypedYAMLLoadMissingError,
        match="Key 'a_list' expected to be in the config, but was missing",
    ):
        with _create_test_config_file(config) as dir_pointer:
            _ = load_yaml_from_file(dir_pointer + "\\config.yaml", ListTestApplicationConfiguration)


@dataclass
class NestedTestConfigA:
    foo: int


@dataclass
class NestedTestConfigB:
    things: List[NestedTestConfigA]


@dataclass
class NestedTestAppConfig:
    test: NestedTestConfigB


def test_load_nested_config():
    config = """test:
    things:
      - foo: 1
      - foo: 5
      - foo: 4"""
    with _create_test_config_file(config) as dir_pointer:
        assert load_yaml_from_file(
            dir_pointer + "\\config.yaml", NestedTestAppConfig
        ) == NestedTestAppConfig(
            NestedTestConfigB([NestedTestConfigA(1), NestedTestConfigA(5), NestedTestConfigA(4)])
        )


@dataclass
class OptionalTestConfig:
    test: Optional[int]


def test_load_optional():
    config = """test: 1"""
    with _create_test_config_file(config) as dir_pointer:
        assert load_yaml_from_file(
            dir_pointer + "\\config.yaml", OptionalTestConfig
        ) == OptionalTestConfig(1)

    config = """no_test: 1"""
    with _create_test_config_file(config) as dir_pointer:
        assert load_yaml_from_file(
            dir_pointer + "\\config.yaml", OptionalTestConfig
        ) == OptionalTestConfig(None)

    config = """test: 'a'"""
    with pytest.raises(
        TypedYAMLLoadInvalidTypeError,
        match=re.escape(
            "Key 'test' was supposed to be a typing.Union[int, NoneType], but instead was <class "
            + "'str'>"
        ),
    ):
        with _create_test_config_file(config) as dir_pointer:
            _ = load_yaml_from_file(dir_pointer + "\\config.yaml", OptionalTestConfig)


@dataclass
class AnyTestConfig:
    test: Any


def test_load_any():
    config = """test: 1"""
    with _create_test_config_file(config) as dir_pointer:
        assert load_yaml_from_file(dir_pointer + "\\config.yaml", AnyTestConfig) == AnyTestConfig(1)

    config = """test: abc"""
    with _create_test_config_file(config) as dir_pointer:
        assert load_yaml_from_file(dir_pointer + "\\config.yaml", AnyTestConfig) == AnyTestConfig(
            "abc"
        )
