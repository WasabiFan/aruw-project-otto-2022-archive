from queue import Queue

from project_otto.messages import SelectNewTargetMessage
from project_otto.timestamps import JetsonTimestamp
from project_otto.uart import RxHandler


class SelectNewTargetMessageHandler(RxHandler[SelectNewTargetMessage, JetsonTimestamp]):
    """
    Handler for SelectNewTargetMessage.

    Stores boolean to be accessed by main loop to determine whether to select new target.
    """

    _msg_cls = SelectNewTargetMessage

    def __init__(self, queue: "Queue[bool]"):
        self._request_queue = queue

    def handle(self, msg: SelectNewTargetMessage, timestamp: JetsonTimestamp):
        """
        Sets state to true.
        """
        if self._request_queue.empty():
            self._request_queue.put(True)
