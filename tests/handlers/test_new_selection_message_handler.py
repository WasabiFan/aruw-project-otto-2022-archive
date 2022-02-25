from queue import Queue

from project_otto.handlers import SelectNewTargetMessageHandler
from project_otto.messages import SelectNewTargetMessage
from project_otto.timestamps import JetsonTimestamp


def test__handle__runs_selection():
    # Given
    queue: Queue[bool] = Queue(1)
    handler = SelectNewTargetMessageHandler(queue)
    message = SelectNewTargetMessage(0)
    timestamp = JetsonTimestamp(0)

    # When
    handler.handle(message, timestamp)

    # Then
    assert queue.qsize() == 1
