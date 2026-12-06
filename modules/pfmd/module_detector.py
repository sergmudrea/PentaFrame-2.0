import smbus2
import logging
import struct

log = logging.getLogger("pfmd.detector")

class ModuleDetector:
    def scan(self):
        raise NotImplementedError

class I2CModuleDetector(ModuleDetector):
    MAGIC = b'PFM1'

    def __init__(self, bus_num=1, eeprom_addresses=range(0x50,0x58)):
        self.bus = smbus2.SMBus(bus_num)
        self.addresses = list(eeprom_addresses)

    def scan(self):
        found = {}
        for addr in self.addresses:
            try:
                data = self.bus.read_i2c_block_data(addr, 0, 4)
                if bytes(data) == self.MAGIC:
                    log.info(f"Found PentaFrame module at 0x{addr:02X}")
                    module_info = self._read_full_eeprom(addr)
                    found[addr] = module_info
            except OSError:
                pass
            except Exception as e:
                log.warning(f"Error reading 0x{addr:02X}: {e}")
        return found

    def _read_full_eeprom(self, addr):
        # EEPROM AT24C02 – 256 bytes
        data = self.bus.read_i2c_block_data(addr, 0, 256)
        return self._parse_eeprom(data)

    def _parse_eeprom(self, data):
        # schema: 0-3 magic, 4-5 module_id, 6-21 serial, 22-25 version,
        # 26-45 vendor, 46-65 model, 66-89 driver, 90-249 reserved, 250-253 CRC32
        module_id = struct.unpack('>H', bytes(data[4:6]))[0]
        serial = bytes(data[6:22]).decode('ascii', errors='ignore').strip('\x00')
        version = '.'.join(str(b) for b in data[22:26])
        vendor = bytes(data[26:46]).decode('ascii', errors='ignore').strip('\x00')
        model = bytes(data[46:66]).decode('ascii', errors='ignore').strip('\x00')
        driver = bytes(data[66:90]).decode('ascii', errors='ignore').strip('\x00')
        return {
            'id': module_id,
            'serial': serial,
            'version': version,
            'vendor': vendor,
            'model': model,
            'driver': driver,
        }

class CompositeDetector(ModuleDetector):
    def __init__(self, detectors):
        self._detectors = detectors

    def scan(self):
        result = {}
        for det in self._detectors:
            res = det.scan()
            result.update(res)
        return result