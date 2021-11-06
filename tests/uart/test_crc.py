from project_otto.uart import compute_table, crc8, crc16


def test__crc8__returns_correct_checksum():
    # Given
    input_bytes = b"123456789"
    init_crc = 0xFF
    result = 0x0B

    # Then
    assert crc8(input_bytes, init_crc) == result


def test__crc16__returns_correct_checksum():
    # Given
    input_bytes = b"123456789"
    init_crc = 0xFFFF
    result = 0x6F91

    # Then
    assert crc16(input_bytes, init_crc) == result


def test__compute_table__128th_value_equals_polynomial():
    # Given
    polynomial_0 = 0x8C
    polynomial_1 = 0x8408

    # Then
    assert (
        compute_table(polynomial_0)[128] == polynomial_0
        and compute_table(polynomial_1)[128] == polynomial_1
    )
