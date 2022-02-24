import os

from project_otto.configuration import ApplicationConfiguration
from project_otto.configuration.deserialization import load_yaml_from_file


def test__example_config__parses_successfully():
    # Given
    example_config_path = os.path.join(os.path.dirname(__file__), "../example_config.yaml")

    # When
    config = load_yaml_from_file(example_config_path, ApplicationConfiguration)

    # Then there was no error
    assert isinstance(config, ApplicationConfiguration)
