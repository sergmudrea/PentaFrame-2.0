import logging

log = logging.getLogger("pfmd.resource")

class ResourceAllocator:
    def __init__(self, config):
        self.config = config

    def allocate(self, module_type, stack_position, eeprom_addr):
        resources = {}
        # пример: выделение SPI CS
        if module_type.startswith('hackrf'):
            cs_list = self.config.get('spi_cs', [8])
            cs_index = stack_position % len(cs_list)
            resources['spi_cs'] = cs_list[cs_index]
        # I2C channel (мультиплексор)
        resources['i2c_channel'] = stack_position
        # UART allocation (заглушка)
        if module_type.startswith('serial_analyzer'):
            resources['uart'] = f'/dev/ttyAMA{stack_position%4}'
        log.debug(f"Alloc resources for pos {stack_position}: {resources}")
        return resources