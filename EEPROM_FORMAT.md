# Module EEPROM Format

Every module must contain an I2C EEPROM (AT24C02) at an address in the range 0x50‑0x57.

## Memory map (256 bytes)

| Offset | Length | Field                   |
|--------|--------|-------------------------|
| 0x00   | 4      | Magic "PFM1"            |
| 0x04   | 2      | Module ID (uint16 BE)   |
| 0x06   | 16     | Serial number (ASCII)   |
| 0x16   | 4      | Firmware version (major.minor.patch.rev) |
| 0x1A   | 20     | Manufacturer (ASCII)    |
| 0x2E   | 20     | Model name (ASCII)      |
| 0x42   | 24     | Driver hint (ASCII)     |
| 0x5A   | 160    | Reserved                |
| 0xFA   | 4      | CRC32                   |

An example writer utility will be added later (`utils/eeprom_writer.py`).