import os
from unittest import mock

from project_otto.data_logging import LogDirectorySelector, LogDirectorySelectorConfig


def test__log_directory_selector__creates_new_directory():
    with mock.patch("os.listdir") as mocked_listdir:
        # Given
        test_root = "test_root"
        test_prefix = "session"
        test_minimum_index_digits = 4
        symlink_name = "latest"
        config = LogDirectorySelectorConfig(
            test_root, test_prefix, test_minimum_index_digits, symlink_name
        )
        log_directory_selector = LogDirectorySelector(config)
        mocked_listdir.return_value = []

        # When
        path = log_directory_selector.get_save_dir_path()

        # Then
        expected = os.path.join("test_root", "session_0001")
        assert path == expected


def test__log_directory_selector__creates_directory_incremented_index():
    with mock.patch("os.listdir") as mocked_listdir:
        # Given
        test_root = "test_root"
        test_prefix = "session"
        test_minimum_index_digits = 4
        symlink_name = "latest"
        config = LogDirectorySelectorConfig(
            test_root, test_prefix, test_minimum_index_digits, symlink_name
        )
        log_directory_selector = LogDirectorySelector(config)
        test_num1 = "1"
        test_num2 = "2"
        mocked_listdir.return_value = [test_prefix + "_" + test_num1, test_prefix + "_" + test_num2]

        # When
        path = log_directory_selector.get_save_dir_path()

        # Then
        expected = os.path.join("test_root", "session_0003")
        assert path == expected


def test__log_directory_selector__creates_directory_larger_than_padding():
    with mock.patch("os.listdir") as mocked_listdir:
        # Given
        test_root = "test_root"
        test_prefix = "session"
        test_minimum_index_digits = 4
        symlink_name = "latest"
        config = LogDirectorySelectorConfig(
            test_root, test_prefix, test_minimum_index_digits, symlink_name
        )
        log_directory_selector = LogDirectorySelector(config)
        test_num999 = "9999"
        mocked_listdir.return_value = [test_prefix + "_" + test_num999]

        # When
        path = log_directory_selector.get_save_dir_path()

        # Then
        expected = os.path.join("test_root", "session_10000")
        assert path == expected
