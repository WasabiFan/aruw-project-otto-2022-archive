import os
from unittest import mock

from project_otto.data_logging import LogDirectorySelector, LogDirectorySelectorConfig


def test__log_directory_selector__creates_new_directory():
    with mock.patch("os.listdir") as mocked_listdir:
        # Given
        test_root = "test_root"
        test_prefix = "session"
        config = LogDirectorySelectorConfig(test_root, test_prefix)
        log_directory_selector = LogDirectorySelector(config)
        mocked_listdir.return_value = []

        # When
        path = log_directory_selector.get_save_dir_path()

        # Then
        expected = os.path.join(test_root, test_prefix + "_1")
        assert path == expected


def test__log_directory_selector__creates_directory_incremented_index():
    with mock.patch("os.listdir") as mocked_listdir:
        # Given
        test_root = "test_root"
        test_prefix = "session"
        config = LogDirectorySelectorConfig(test_root, test_prefix)
        log_directory_selector = LogDirectorySelector(config)
        mocked_listdir.return_value = [test_prefix + "_1", test_prefix + "_2"]

        # When
        path = log_directory_selector.get_save_dir_path()

        # Then
        expected = os.path.join(test_root, test_prefix + "_3")
        assert path == expected
