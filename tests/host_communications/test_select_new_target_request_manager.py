from project_otto.host_communications import SelectNewTargetRequest, SelectNewTargetRequestManager
from project_otto.messages import SelectNewTargetMessage


def test__peek__returns_none_with_no_requests():
    # Given
    manager = SelectNewTargetRequestManager()

    # When
    request = manager.peek_queued_request()

    # Then
    assert request is None


def test__consume__returns_none_with_no_requests():
    # Given
    manager = SelectNewTargetRequestManager()

    # When
    request = manager.consume_queued_request()

    # Then
    assert request is None


def test__peek__returns_some_queued_request():
    # Given
    message = SelectNewTargetMessage(5)
    manager = SelectNewTargetRequestManager()
    manager.register_new_selection_message(message)

    # When
    request = manager.peek_queued_request()

    # Then
    assert request == SelectNewTargetRequest(5)


def test__consume__returns_some_queued_request():
    # Given
    message = SelectNewTargetMessage(5)
    manager = SelectNewTargetRequestManager()
    manager.register_new_selection_message(message)

    # When
    request = manager.consume_queued_request()

    # Then
    assert request == SelectNewTargetRequest(5)


def test__peek__does_not_remove_request_from_state():
    # Given
    message = SelectNewTargetMessage(5)
    manager = SelectNewTargetRequestManager()
    manager.register_new_selection_message(message)

    # When
    _ = manager.peek_queued_request()

    # Then
    assert manager.peek_queued_request() == SelectNewTargetRequest(5)


def test__consume__removes_request_from_state():
    # Given
    message = SelectNewTargetMessage(5)
    manager = SelectNewTargetRequestManager()
    manager.register_new_selection_message(message)

    # When
    _ = manager.consume_queued_request()

    # Then
    assert manager.peek_queued_request() is None


def test__peek__returns_latest_queued_request_of_many():
    # Given
    manager = SelectNewTargetRequestManager()
    manager.register_new_selection_message(SelectNewTargetMessage(5))
    manager.register_new_selection_message(SelectNewTargetMessage(6))

    # When
    request = manager.peek_queued_request()

    # Then
    assert request == SelectNewTargetRequest(6)


def test__consume__returns_latest_queued_request_of_many():
    # Given
    manager = SelectNewTargetRequestManager()
    manager.register_new_selection_message(SelectNewTargetMessage(5))
    manager.register_new_selection_message(SelectNewTargetMessage(6))

    # When
    request1 = manager.consume_queued_request()
    request2 = manager.consume_queued_request()

    # Then
    assert request1 == SelectNewTargetRequest(6)
    assert request2 is None
