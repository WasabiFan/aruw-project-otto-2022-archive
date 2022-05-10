import os

from project_otto.application_config import ApplicationConfiguration
from project_otto.config_deserialization import load_merged_yaml_from_files


def test__base_config__parses_successfully():
    # Given
    base_config_path = os.path.join(os.path.dirname(__file__), "../base_config.yaml")
    local_config_path = os.path.join(os.path.dirname(__file__), "test_local_config.yaml")

    # When
    config = load_merged_yaml_from_files(
        [local_config_path, base_config_path], ApplicationConfiguration
    )

    # Then there was no error
    assert isinstance(config, ApplicationConfiguration)
