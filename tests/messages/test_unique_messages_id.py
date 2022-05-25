from typing import Any, Dict, List

import project_otto.messages
from project_otto.uart import Message


def test_unique_messages_id():
    # Set up dictionary with Key as type_id and Value as message name
    messages_id: Dict[int, str] = dict()

    # Get all message classes in project_otto.messages
    all_classes: List[str] = project_otto.messages.__all__

    # Check each message class for their type_id, assert that type_id is not
    # already in the dictionary
    for cls in all_classes:
        message: Any = project_otto.messages.__dict__.get(cls)
        if isinstance(message, Message):
            type: int = message.get_type_id()
            assert type not in messages_id
            messages_id[type] = cls
