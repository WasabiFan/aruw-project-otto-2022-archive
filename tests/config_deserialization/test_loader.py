import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple, Union

import pytest

from project_otto.config_deserialization import (
    PrimitiveConfigType,
    TypedYAMLLoadCustomParseFailedError,
    TypedYAMLLoadDictionaryKeyParseError,
    TypedYAMLLoadInvalidTypeError,
    TypedYAMLLoadMissingError,
    TypedYAMLLoadSyntaxError,
    load_from_config_object,
    load_merged_yaml_from_files,
    load_yaml_from_file,
)
from tests._test_utils.exception_chains import assert_cause_chain_equals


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
    f = load_yaml_from_file(config_path, BasicTestApplicationConfiguration)
    assert type(f) == BasicTestApplicationConfiguration
    assert f == expected_configuration


def test__load__basic_syntax_error_raises_exception(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file(
        """
        foo: "missing quote
        """
    )

    with pytest.raises(TypedYAMLLoadSyntaxError):
        _ = load_yaml_from_file(config_path, BasicTestApplicationConfiguration)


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
    with pytest.raises(Exception) as exception:
        _ = load_yaml_from_file(config_path, BasicTestApplicationConfiguration)

    assert_cause_chain_equals(
        exception.value,
        [
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'test' on type <class 'test_loader.BasicTestApplicationConfiguration'>"
                + " failed",
            ),
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'bar' on type <class 'test_loader.BasicTestConfiguration'> failed",
            ),
            (
                TypedYAMLLoadInvalidTypeError,
                "Value was supposed to be a <class 'float'>, but instead was '1..54' "
                + "(<class 'str'>)",
            ),
        ],
    )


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
    with pytest.raises(Exception) as exception:
        _ = load_yaml_from_file(config_path, BasicTestApplicationConfiguration)

    assert_cause_chain_equals(
        exception.value,
        [
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'test' on type <class 'test_loader.BasicTestApplicationConfiguration'>"
                + " failed",
            ),
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'bar' on type <class 'test_loader.BasicTestConfiguration'> failed",
            ),
            (
                TypedYAMLLoadInvalidTypeError,
                "Value was supposed to be a <class 'float'>, but instead was 1 (<class 'int'>)",
            ),
        ],
    )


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

    with pytest.raises(Exception) as exception:
        _ = load_yaml_from_file(config_path, BasicTestApplicationConfiguration)

    assert_cause_chain_equals(
        exception.value,
        [
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'test' on type <class 'test_loader.BasicTestApplicationConfiguration'>"
                + " failed",
            ),
            (
                TypedYAMLLoadMissingError,
                "Key 'baz' expected on type <class 'test_loader.BasicTestConfiguration'> but was "
                + "missing on {'foo': 42, 'bar': 1.54, 'whatever': 'whatever'}",  # noqa
            ),
        ],
    )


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


@dataclass
class TupleTestConfiguration:
    a_tuple: Tuple[int, str]


def test__load__tuple_valid_tuple(make_temporary_config_file: TemporaryConfigFile):

    config_path = make_temporary_config_file(
        """
        a_tuple: [5, foo]
        """
    )
    assert load_yaml_from_file(config_path, TupleTestConfiguration) == TupleTestConfiguration(
        (5, "foo")
    )


@dataclass
class VariadicTupleTestConfiguration:
    a_tuple: Tuple[int, ...]


def test__load__tuple_valid_tuple_with_variadic_args(
    make_temporary_config_file: TemporaryConfigFile,
):

    config_path = make_temporary_config_file(
        """
        a_tuple: [5, 6, 7, 8]
        """
    )
    assert load_yaml_from_file(
        config_path, VariadicTupleTestConfiguration
    ) == VariadicTupleTestConfiguration((5, 6, 7, 8))


def test__load__tuple_invalid_tuple_type_variadic_args(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file(
        """
        a_tuple: [5, "foo", 7]
        """
    )
    with pytest.raises(Exception) as exception:
        _ = load_yaml_from_file(config_path, VariadicTupleTestConfiguration)

    assert_cause_chain_equals(
        exception.value,
        [
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'a_tuple' on type <class 'test_loader.VariadicTupleTestConfiguration'>"
                + " failed",
            ),
            (
                TypedYAMLLoadInvalidTypeError,
                "Value was supposed to be a typing.Tuple[int, ...], but instead was [5, 'foo', 7] "
                + "(<class 'list'>)",
            ),
            (
                TypedYAMLLoadInvalidTypeError,
                "Value was supposed to be a <class 'int'>, but instead was 'foo' (<class 'str'>)",
            ),
        ],
    )


def test__load__tuple_incorrect_item_count(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        a_tuple: [5, "foo", 7]
        """
    )
    with pytest.raises(Exception) as exception:
        _ = load_yaml_from_file(config_path, TupleTestConfiguration)

    assert_cause_chain_equals(
        exception.value,
        [
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'a_tuple' on type <class 'test_loader.TupleTestConfiguration'> failed",
            ),
            (
                TypedYAMLLoadInvalidTypeError,
                "Value was supposed to be a typing.Tuple[int, str], but instead was [5, 'foo', 7] "
                + "(<class 'list'>)",
            ),
            (
                ValueError,
                "Expected tuple with length 2, got length 3",
            ),
        ],
    )


def test__load__list_invalid_list_item(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        test:
            a_list: [1, a, 4]
        """
    )
    with pytest.raises(Exception) as exception:
        _ = load_yaml_from_file(config_path, ListTestApplicationConfiguration)

    assert_cause_chain_equals(
        exception.value,
        [
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'test' on type <class 'test_loader.ListTestApplicationConfiguration'> "
                + "failed",
            ),
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'a_list' on type <class 'test_loader.ListTestConfiguration'> failed",
            ),
            (
                TypedYAMLLoadInvalidTypeError,
                "Value was supposed to be a typing.List[int], but instead was [1, 'a', 4] "
                + "(<class 'list'>)",
            ),
            (
                TypedYAMLLoadInvalidTypeError,
                "Value was supposed to be a <class 'int'>, but instead was 'a' (<class 'str'>)",
            ),
        ],
    )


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

    with pytest.raises(Exception) as exception:
        _ = load_yaml_from_file(config_path, ListTestApplicationConfiguration)

    assert_cause_chain_equals(
        exception.value,
        [
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'test' on type <class 'test_loader.ListTestApplicationConfiguration'> "
                + "failed",
            ),
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'a_list' on type <class 'test_loader.ListTestConfiguration'> failed",
            ),
            (
                TypedYAMLLoadInvalidTypeError,
                "Value was supposed to be a typing.List[int], but instead was 154 (<class 'int'>)",
            ),
        ],
    )


def test__load__list_invalid_config_missing(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        test:
            bar: 1
        """
    )

    with pytest.raises(Exception) as exception:
        _ = load_yaml_from_file(config_path, ListTestApplicationConfiguration)

    assert_cause_chain_equals(
        exception.value,
        [
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'test' on type <class 'test_loader.ListTestApplicationConfiguration'> "
                + "failed",
            ),
            (
                TypedYAMLLoadMissingError,
                "Key 'a_list' expected on type <class 'test_loader.ListTestConfiguration'> but was "
                + "missing on {'bar': 1}",  # noqa
            ),
        ],
    )


@dataclass
class DictTestConfiguration:
    a_dict: Dict[int, str]


def test__load__dict_valid_dict(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        a_dict:
            5: abc
            99: hello
            -2: word
        """
    )
    assert load_yaml_from_file(config_path, DictTestConfiguration) == DictTestConfiguration(
        {5: "abc", 99: "hello", -2: "word"}
    )


def test__load__dict_rejects_incorrect_value_type(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        a_dict:
            5: 99
        """
    )
    with pytest.raises(Exception) as exception:
        _ = load_yaml_from_file(config_path, DictTestConfiguration)

    assert_cause_chain_equals(
        exception.value,
        [
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'a_dict' on type <class 'test_loader.DictTestConfiguration'> failed",
            ),
            (
                TypedYAMLLoadInvalidTypeError,
                "Value was supposed to be a typing.Dict[int, str], but instead was {5: 99} "  # NOQA
                + "(<class 'dict'>)",
            ),
            (
                TypedYAMLLoadInvalidTypeError,
                "Value was supposed to be a <class 'str'>, but instead was 99 (<class 'int'>)",
            ),
        ],
    )


def test__load__dict_rejects_incorrect_key_type(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file(
        """
        a_dict:
            abc: foo
        """
    )
    with pytest.raises(Exception) as exception:
        _ = load_yaml_from_file(config_path, DictTestConfiguration)

    assert_cause_chain_equals(
        exception.value,
        [
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'a_dict' on type <class 'test_loader.DictTestConfiguration'> failed",
            ),
            (
                TypedYAMLLoadInvalidTypeError,
                "Value was supposed to be a typing.Dict[int, str], but instead was {'abc': 'foo'} "  # NOQA
                + "(<class 'dict'>)",
            ),
            (
                TypedYAMLLoadInvalidTypeError,
                "Value was supposed to be a <class 'int'>, but instead was 'abc' (<class 'str'>)",
            ),
        ],
    )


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
    config_path = make_temporary_config_file("")
    assert load_yaml_from_file(config_path, OptionalTestConfig) == OptionalTestConfig(None)


def test__load__optional_without_value_succeeds_given_none(
    make_temporary_config_file: TemporaryConfigFile,
):
    assert load_from_config_object(None, OptionalTestConfig) == OptionalTestConfig(None)


def test__load__optional_incorrect_type_errors(make_temporary_config_file: TemporaryConfigFile):
    config_path = make_temporary_config_file("test: 'a'")
    with pytest.raises(Exception) as exception:
        _ = load_yaml_from_file(config_path, OptionalTestConfig)

    assert_cause_chain_equals(
        exception.value,
        [
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'test' on type <class 'test_loader.OptionalTestConfig'> failed",
            ),
            (
                TypedYAMLLoadInvalidTypeError,
                f"Value was supposed to be a {repr(Optional[int])}, but instead was 'a' "
                + "(<class 'str'>)",
            ),
        ],
    )


def test__load__list_of_unions_typechecks_successfully(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file(
        """
        [ 5, True, "foobar", 12.3 ]
        """
    )
    assert load_yaml_from_file(config_path, List[Union[int, bool, str, float]]) == [
        5,
        True,
        "foobar",
        12.3,
    ]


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
    with pytest.raises(Exception) as exception:
        _ = load_yaml_from_file(config_path, DefaultComplexTestConfig)

    assert_cause_chain_equals(
        exception.value,
        [
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'some' on type <class 'test_loader.DefaultComplexTestConfig'> failed",
            ),
            (
                TypedYAMLLoadMissingError,
                "Key 'y' expected on type <class 'test_loader.OnlySomeDefault'> but was missing on "
                + "{}",
            ),
        ],
    )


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


def test__load__accepts_bare_primitive_type(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file(
        """
        7
        """
    )

    assert load_yaml_from_file(config_path, int) == 7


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


def test__load_merged__missing_config_fails(tmp_path: str):
    file_path_1 = os.path.join(tmp_path, "test_config_1.yaml")
    make_config_path_1 = TemporaryConfigFile(file_path_1)
    config_path1 = make_config_path_1(
        """
        test:
            foo: 42
            bar: 1.54
            baz: False
            whatever: whatever
        """
    )
    with pytest.raises(Exception) as exception:
        _ = load_merged_yaml_from_files(
            [config_path1, "/thisdirdoesntexist"], BasicTestApplicationConfiguration
        )
    assert exception.type is FileNotFoundError


def test__load_merged__valid_config_succeeds(tmp_path: str):
    file_path_1 = os.path.join(tmp_path, "test_config_1.yaml")
    make_config_path_1 = TemporaryConfigFile(file_path_1)
    file_path_2 = os.path.join(tmp_path, "test_config_2.yaml")
    make_config_path_2 = TemporaryConfigFile(file_path_2)

    config_path1 = make_config_path_1(
        """
        test:
            foo: 42
            bar: 1.54
            whatever: whatever
        """
    )
    config_path2 = make_config_path_2(
        """
        test:
            foo: 69
            baz: True
        """
    )
    expected_configuration = BasicTestApplicationConfiguration(
        BasicTestConfiguration(42, 1.54, True, "whatever")
    )
    f = load_merged_yaml_from_files([config_path1, config_path2], BasicTestApplicationConfiguration)
    assert type(f) == BasicTestApplicationConfiguration
    assert f == expected_configuration


def test__load_merged__list_replaced(tmp_path: str):
    file_path_1 = os.path.join(tmp_path, "test_config_1.yaml")
    make_config_path_1 = TemporaryConfigFile(file_path_1)
    file_path_2 = os.path.join(tmp_path, "test_config_2.yaml")
    make_config_path_2 = TemporaryConfigFile(file_path_2)

    config_path1 = make_config_path_1(
        """
        test:
            a_list: [1, 3, 5]
        """
    )
    config_path2 = make_config_path_2(
        """
        test:
            a_list: [2, 4, 5]
        """
    )

    expected_configuration = ListTestApplicationConfiguration(ListTestConfiguration([1, 3, 5]))
    f = load_merged_yaml_from_files([config_path1, config_path2], ListTestApplicationConfiguration)
    assert type(f) == ListTestApplicationConfiguration
    assert f == expected_configuration


def test__load_merged__nested_config_keeps_only_one_list(tmp_path: str):
    file_path_1 = os.path.join(tmp_path, "test_config_1.yaml")
    make_config_path_1 = TemporaryConfigFile(file_path_1)
    file_path_2 = os.path.join(tmp_path, "test_config_2.yaml")
    make_config_path_2 = TemporaryConfigFile(file_path_2)

    config_path_1 = make_config_path_1(
        """
        test:
            things:
                - foo: 1
        """
    )
    config_path_2 = make_config_path_2(
        """
        test:
            things:
                - foo: 5
                - foo: 4
        """
    )
    assert load_merged_yaml_from_files(
        [config_path_1, config_path_2], NestedTestAppConfig
    ) == NestedTestAppConfig(NestedTestConfigB([NestedTestConfigA(1)]))


@dataclass
class NestedDictTestConfiguration:
    a: Dict[str, Dict[str, int]]


def test__load__nested_dicts(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file(
        """
            a:
                a2:
                    a3: 1
                b2:
                    b3: 2
                    c3: 3
                d2:
                    d3: 4
            """
    )
    assert load_yaml_from_file(
        config_path, NestedDictTestConfiguration
    ) == NestedDictTestConfiguration({"a2": {"a3": 1}, "b2": {"b3": 2, "c3": 3}, "d2": {"d3": 4}})


def test__load_merged__nested_dicts_added(tmp_path: str):
    file_path_1 = os.path.join(tmp_path, "test_config_1.yaml")
    make_config_path_1 = TemporaryConfigFile(file_path_1)
    file_path_2 = os.path.join(tmp_path, "test_config_2.yaml")
    make_config_path_2 = TemporaryConfigFile(file_path_2)

    config_path_1 = make_config_path_1(
        """
        a:
            a2:
                a3: 1
            b2:
                b3: 2
            e2:
                e3: 5
        """
    )
    config_path_2 = make_config_path_2(
        """
        a:
            c2:
                c3: 3
            d2:
                d3: 4
            e2:
                e3_2: 6
        """
    )
    expected_configuration = NestedDictTestConfiguration(
        {
            "a2": {"a3": 1},
            "b2": {"b3": 2},
            "c2": {"c3": 3},
            "d2": {"d3": 4},
            "e2": {"e3": 5, "e3_2": 6},
        }
    )
    f = load_merged_yaml_from_files([config_path_1, config_path_2], NestedDictTestConfiguration)
    assert type(f) == NestedDictTestConfiguration
    assert f == expected_configuration


def test__load__accepts_bare_custom_parse_type(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file(
        """
        "foobar"
        """
    )

    assert load_yaml_from_file(config_path, ClassWithCustomParser) == ClassWithCustomParser(
        True, {"value": "foobar"}
    )


def test__load__accepts_bare_optional_custom_parse_type_when_present(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file(
        """
        "foobar"
        """
    )

    assert load_yaml_from_file(
        config_path, Optional[ClassWithCustomParser]
    ) == ClassWithCustomParser(True, {"value": "foobar"})


def test__load__accepts_bare_optional_custom_parse_type_when_missing(
    make_temporary_config_file: TemporaryConfigFile,
):
    config_path = make_temporary_config_file("")

    assert load_yaml_from_file(
        config_path, Optional[ClassWithCustomParser]
    ) == ClassWithCustomParser(True, {"value": None})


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

    with pytest.raises(Exception) as exception:
        _ = load_yaml_from_file(config_path, SinglePropertyRaisingErrorConfig)

    assert_cause_chain_equals(
        exception.value,
        [
            (
                TypedYAMLLoadDictionaryKeyParseError,
                "Parsing key 'foo' on type <class 'test_loader.SinglePropertyRaisingErrorConfig'> "
                + "failed",
            ),
            (
                TypedYAMLLoadCustomParseFailedError,
                "Custom parser <class 'test_loader.ClassWithCustomParserRaisingError'> invoked on "
                + "value 5 failed",
            ),
            (ValueError, "foo"),
        ],
    )
