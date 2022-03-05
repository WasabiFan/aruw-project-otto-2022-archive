from project_otto.handlers import SelectNewTargetMessageHandler
from project_otto.host_communications import SelectNewTargetRequest, SelectNewTargetRequestManager
from project_otto.messages import SelectNewTargetMessage
from project_otto.timestamps import JetsonTimestamp


def test__handle__issues_selection_request():
    # Given
    manager = SelectNewTargetRequestManager()
    handler = SelectNewTargetMessageHandler(manager)
    message = SelectNewTargetMessage(5)
    timestamp = JetsonTimestamp(0)

    # When
    handler.handle(message, timestamp)

    # Then
    assert manager.peek_queued_request() == SelectNewTargetRequest(5)
