import sys
import time
from threading import Thread
from typing import Any, List, Tuple, Type

import project_otto.messages
import project_otto.spatial
import project_otto.timestamps
from project_otto.timestamps import JetsonTimestamp
from project_otto.uart import (
    AbstractSerial,
    CppSerialSerial,
    Message,
    ReadableMessage,
    RxHandler,
    SerializableMessage,
    Transceiver,
    TransceiverConfiguration,
)

DEFAULT_SERIAL_PORT_NAME = "/dev/ttyTHS0"
DEFAULT_SERIAL_PORT_BAUD_RATE = 1000000


class GenericMessageHandler(RxHandler[ReadableMessage, JetsonTimestamp]):
    """
    Hacky message handler which can accept arbitrary message types. Prints out received data.
    """

    def __init__(self, message_cls: Type[ReadableMessage]):
        self._msg_cls = message_cls

    def handle(self, msg: ReadableMessage, timestamp: JetsonTimestamp):
        print("Message received: " + repr(msg))


class DummySerialPort(AbstractSerial):
    @property
    def in_waiting(self) -> int:
        return 10**9

    def read(self, size: int = 1) -> bytes:
        while True:
            time.sleep(10)

    def write(self, data: bytes):
        print("[Dummy serial] Writing bytes: " + repr(data))

    def close(self):
        pass


all_readable_message_types = [
    cls
    for cls in project_otto.messages.__dict__.values()
    if isinstance(cls, type) and issubclass(cls, ReadableMessage)
]

all_writable_message_types = [
    cls
    for cls in project_otto.messages.__dict__.values()
    if isinstance(cls, type) and issubclass(cls, SerializableMessage)
]


def _repr_message_class(cls: Type[Message]) -> str:
    return f"{cls.__name__} (type = {cls.get_type_id():04x})"


def _parse_args() -> Tuple[str, int]:
    # TODO: auto-discover ports
    port_name = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SERIAL_PORT_NAME
    port_baud_rate = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_SERIAL_PORT_BAUD_RATE

    return port_name, port_baud_rate


def main():
    print("=====================================")
    print("Project Otto interactive UART console")
    print("=====================================")

    port_name, port_baud_rate = _parse_args()
    # Special port name "dummy" avoids actual hardware to support a spot-check of this app
    serial_port = (
        DummySerialPort()
        if port_name == "dummy"
        else CppSerialSerial(port_name, port_baud_rate, 1024)
    )

    message_handlers: List[RxHandler[Any, JetsonTimestamp]] = [
        GenericMessageHandler(cls) for cls in all_readable_message_types
    ]

    config = TransceiverConfiguration(100)

    transceiver = Transceiver(
        config, message_handlers, serial_port, lambda: JetsonTimestamp.get_current_time()
    )

    def _receive_thread():
        while True:
            transceiver.process_in(max_packets=None)
            print("Warning: blocking read returned")

    rx_thread = Thread(target=_receive_thread)
    rx_thread.start()

    print("Available incoming message types:")
    for cls in all_readable_message_types:
        print("\t" + _repr_message_class(cls))
    print("Available outgoing message types:")
    for cls in all_writable_message_types:
        print("\t" + _repr_message_class(cls))
    print()

    print('Monitoring for incoming messages. Type "exit" or input EOF to exit.')

    while True:
        try:
            send_command = input("send> ")
        except EOFError:
            break

        send_command = send_command.strip()

        if send_command == "exit":
            break

        try:
            eval_globals = {
                **project_otto.messages.__dict__,
                **project_otto.spatial.__dict__,
                **project_otto.timestamps.__dict__,
            }
            message = eval(send_command, eval_globals)

        except Exception as e:
            print(e)
            continue

        if not isinstance(message, SerializableMessage):
            print(
                f"Error: sent message must be subclass of SerializableMessage. Got: {type(message)}"
            )
            continue

        transceiver.send(message)


if __name__ == "__main__":
    main()
