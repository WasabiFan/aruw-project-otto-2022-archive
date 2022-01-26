project_otto.configuration
==========================

.. automodule:: project_otto.configuration

Deserializing YAML
------------------

Handles deserializing data from YAML files to inflate instances of Python classes
(otherwise known as a "Construct"), using the type annotations contained in those classes to
typecheck. Values are pulled from the parsed YAML file based on the fields defined in the class, so
extraneous values are ignored. Other Python classes within the construct are recursively inflated.

For example:

.. code-block:: python

    @dataclass
    class SubsystemConfig:
        name: str

    @dataclass
    class ApplicationConfig:
        x: int
        y: SubsystemConfig

    # given a yaml file, config.yml, with the following contents:
    # x: 5
    # y:
    #   name: foo
    # z: bar

    from project_otto.configuration.deserialization import load_yaml_from_file

    config: ApplicationConfig = load_yaml_from_file("config.yml", ApplicationConfig)
    assert config.x == 5
    assert config.y.name == "foo"

.. automodule:: project_otto.configuration.deserialization
