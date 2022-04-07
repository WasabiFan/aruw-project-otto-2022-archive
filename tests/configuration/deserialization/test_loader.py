import os
import re
from dataclasses import dataclass
from typing import Any, List, Optional

import pytest

from project_otto.configuration.deserialization import (
    PrimitiveConfigType,
    TypedYAMLLoadCustomParseFailedError,
    TypedYAMLLoadInvalidTypeError,
    TypedYAMLLoadMissingError,
    load_yaml_from_file,
)


class TemporaryConfigFile:
    def __init__(self, file_path: str):
        super().__init__()
        self._file_path = file_path

    def __call__(self, config_contents: str) -> str:
        with open(self._file_path, "w") as file:
            _ = file.write(config_contents)
            file.flush()
        return self._file_path


@pytest.fixture
def make_temporary_config_file(tmp_path: str) -> TemporaryConfigFile:
    """
    Pytest "fixture" which provides a callable (function) which, when called, creates a temp file.

    "tmp_path" is also a Pytest fixture. This function should not be called directly.
    """
    file_path = os.path.join(tmp_path, "test_config.yaml")
    return TemporaryConfigFile(file_path)


@dataclass
class BasicTestConfiguration:
    foo: int
    bar: float
    baz: bool
    whatever: str


@dataclass
class BasicTestApplicationConfiguration:
    test: BasicTestConfiguration


def test__load__basic_valid_config_succeeds(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        test:
            foo: 42
            bar: 1.54
            baz: true
            whatever: whatever
        """
    )

    expected_configuration = BasicTestApplicationConfiguration(
        BasicTestConfiguration(42, 1.54, True, "whatever")
    )
    assert (
        load_yaml_from_file(config_path, BasicTestApplicationConfiguration)
        == expected_configuration
    )


def test__load__basic_invalid_type_errors(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        test:
            foo: 42
            bar: 1..54
            baz: true
            whatever: whatever
        """
    )
    with pytest.raises(
        TypedYAMLLoadInvalidTypeError,
        match="Key 'bar' was supposed to be a <class 'float'>, but instead was <class 'str'>",
    ):
        _ = load_yaml_from_file(config_path, BasicTestApplicationConfiguration)


def test__load__basic_coercing_types_errors(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        test:
            foo: 42
            bar: 1
            baz: true
            whatever: whatever
        """
    )
    with pytest.raises(
        TypedYAMLLoadInvalidTypeError,
        match="Key 'bar' was supposed to be a <class 'float'>, but instead was <class 'int'>",
    ):
        _ = load_yaml_from_file(config_path, BasicTestApplicationConfiguration)


def test__load__basic_float_with_dot_succeeds(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        test:
            foo: 42
            bar: 1.
            baz: true
            whatever: whatever
        """
    )

    expected_config = BasicTestApplicationConfiguration(
        BasicTestConfiguration(42, 1.0, True, "whatever")
    )
    assert load_yaml_from_file(config_path, BasicTestApplicationConfiguration) == expected_config


def test__load__basic_invalid_config_missing(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        test:
            foo: 42
            bar: 1.54
            whatever: whatever
        """
    )

    with pytest.raises(
        TypedYAMLLoadMissingError,
        match="Key 'baz' expected to be in the config, but was missing",
    ):
        _ = load_yaml_from_file(config_path, BasicTestApplicationConfiguration)


def test__load__empty_config(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file("")
    with pytest.raises(ValueError):
        _ = load_yaml_from_file(config_path, BasicTestApplicationConfiguration)


@dataclass
class ListTestConfiguration:
    a_list: List[int]


@dataclass
class ListTestApplicationConfiguration:
    test: ListTestConfiguration


def test__load__list_valid_list(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        test:
            a_list: [1, 5, 4]
        """
    )
    assert load_yaml_from_file(
        config_path, ListTestApplicationConfiguration
    ) == ListTestApplicationConfiguration(ListTestConfiguration([1, 5, 4]))


def test__load__list_invalid_list_item(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        test:
            a_list: [1, a, 4]
        """
    )
    with pytest.raises(
        TypedYAMLLoadInvalidTypeError,
        match="Key 'a_list' was supposed to be a <class 'int'>, but instead was <class 'str'>",
    ):
        _ = load_yaml_from_file(config_path, ListTestApplicationConfiguration)


def test__load__list_valid_empty(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        test:
            a_list: []
        """
    )
    assert load_yaml_from_file(
        config_path, ListTestApplicationConfiguration
    ) == ListTestApplicationConfiguration(ListTestConfiguration([]))


def test__load__list_invalid_config_type(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        test:
            a_list: 154
        """
    )

    with pytest.raises(
        TypedYAMLLoadInvalidTypeError,
        match=re.escape(
            "Key 'a_list' was supposed to be a typing.List[int], but instead was <class 'int'>"
        ),
    ):
        _ = load_yaml_from_file(config_path, ListTestApplicationConfiguration)


def test__load__list_invalid_config_missing(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        test:
            bar: 1
        """
    )

    with pytest.raises(
        TypedYAMLLoadMissingError,
        match="Key 'a_list' expected to be in the config, but was missing",
    ):
        _ = load_yaml_from_file(config_path, ListTestApplicationConfiguration)


@dataclass
class NestedTestConfigA:
    foo: int


@dataclass
class NestedTestConfigB:
    things: List[NestedTestConfigA]


@dataclass
class NestedTestAppConfig:
    test: NestedTestConfigB


def test__load__nested_config(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        test:
            things:
                - foo: 1
                - foo: 5
                - foo: 4
        """
    )
    assert load_yaml_from_file(config_path, NestedTestAppConfig) == NestedTestAppConfig(
        NestedTestConfigB([NestedTestConfigA(1), NestedTestConfigA(5), NestedTestConfigA(4)])
    )


@dataclass
class OptionalTestConfig:
    test: Optional[int]


def test__load__optional_with_defined_value_succeeds(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file("test: 1")
    assert load_yaml_from_file(config_path, OptionalTestConfig) == OptionalTestConfig(1)


def test__load__optional_without_value_succeeds(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file("~~~")
    assert load_yaml_from_file(config_path, OptionalTestConfig) == OptionalTestConfig(None)


def test__load__optional_incorrect_type_errors(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file("test: 'a'")
    with pytest.raises(
        TypedYAMLLoadInvalidTypeError,
        match="Key 'test' was supposed to be a .+, but instead was <class " + "'str'>",
    ):
        _ = load_yaml_from_file(config_path, OptionalTestConfig)


@dataclass
class AnyTestConfig:
    test: Any


def test__load__any(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file("test: 1")
    assert load_yaml_from_file(config_path, AnyTestConfig) == AnyTestConfig(1)

    config_path = make_temporary_config_file("test: abc")
    assert load_yaml_from_file(config_path, AnyTestConfig) == AnyTestConfig("abc")


@dataclass
class DefaultTestConfig:
    test: int = 154


def test__load__default_with_defined_value_succeeds(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file("test: 1")
    assert load_yaml_from_file(config_path, DefaultTestConfig) == DefaultTestConfig(1)


def test__load__default_using_default_value_succeeds(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file("~~~")
    assert load_yaml_from_file(config_path, DefaultTestConfig) == DefaultTestConfig()


@dataclass
class OnlySomeDefault:
    y: int
    x: int = 1


@dataclass
class DefaultComplexTestConfig:
    child: DefaultTestConfig
    some: OnlySomeDefault


def test__load__default_complex_with_missing_required_key_errors(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file("~~~")
    with pytest.raises(
        TypedYAMLLoadMissingError,
        match="Key 'y' expected to be in the config, but was missing",
    ):
        _ = load_yaml_from_file(config_path, DefaultComplexTestConfig)


def test__load__default_complex_with_valid_config_succeeds(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file(
        """
        some:
            y: 1
        """
    )

    assert load_yaml_from_file(config_path, DefaultComplexTestConfig) == DefaultComplexTestConfig(
        DefaultTestConfig(), OnlySomeDefault(y=1)
    )


@dataclass
class UnionGenericTestConfig:
    foo: Optional[List[int]]  # equivalent to Union[List[int], None]


def test__load__union_with_generic_with_valid_config_succeeds(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file(
        """
        foo: [1, 5, 4]
        """
    )

    assert load_yaml_from_file(config_path, UnionGenericTestConfig) == UnionGenericTestConfig(
        [1, 5, 4]
    )


class ClassWithDifferentPrivateName:
    private_property_name: int

    def __init__(self, public_property_name: int):
        self.private_property_name = public_property_name


def test__load__uses_constructor_param_names(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file(
        """
        public_property_name: 7
        """
    )

    assert (
        load_yaml_from_file(config_path, ClassWithDifferentPrivateName).private_property_name == 7
    )


@dataclass
class ClassWithCustomParser:
    was_created_by_parser: bool
    parsed_value: Any

    @classmethod
    def parse_from_config_primitive(cls, value: PrimitiveConfigType) -> "ClassWithCustomParser":
        return ClassWithCustomParser(True, {"value": value})


@dataclass
class CustomParseGenericTestConfig:
    with_an_int: ClassWithCustomParser
    with_a_list: ClassWithCustomParser
    with_a_float: ClassWithCustomParser
    with_a_dict: ClassWithCustomParser


def test__load__custom_parse_implementation_used(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file(
        """
        with_an_int: 5
        with_a_list: [ 1, 'foo', 5.5 ]
        with_a_float: 6.66
        with_a_dict:
            foo: 1
            bar: 88
            baz: -44
        """
    )

    assert load_yaml_from_file(
        config_path, CustomParseGenericTestConfig
    ) == CustomParseGenericTestConfig(
        with_an_int=ClassWithCustomParser(True, {"value": 5}),
        with_a_list=ClassWithCustomParser(True, {"value": [1, "foo", 5.5]}),
        with_a_float=ClassWithCustomParser(True, {"value": 6.66}),
        with_a_dict=ClassWithCustomParser(
            True,
            {
                "value": {
                    "foo": 1,
                    "bar": 88,
                    "baz": -44,
                }
            },
        ),
    )


@dataclass
class ClassWithCustomParserRaisingError:
    @classmethod
    def parse_from_config_primitive(
        cls, value: PrimitiveConfigType
    ) -> "ClassWithCustomParserRaisingError":
        raise ValueError("foo")


@dataclass
class SinglePropertyRaisingErrorConfig:
    foo: ClassWithCustomParserRaisingError


def test__load__custom_parse_error_raises_wrapped_exception(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file(
        """
        foo: 5
        """
    )

    with pytest.raises(
        TypedYAMLLoadCustomParseFailedError,
        match=(
            "Custom parser '<class 'test_loader.ClassWithCustomParserRaisingError'> invoked for key"
            + " 'foo' failed"
        ),
    ) as exception:
        _ = load_yaml_from_file(config_path, SinglePropertyRaisingErrorConfig)

    assert isinstance(exception.value.__cause__, ValueError)
