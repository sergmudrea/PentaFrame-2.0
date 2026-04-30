import logging

log = logging.getLogger("pfmd.stack")

class StackPositionDetector:
    def __init__(self, pin_mode='digital', gpio_pin=None, adc=None):
        self.pin_mode = pin_mode
        self.gpio_pin = gpio_pin
        self.adc = adc
        # GPIO setup будет, когда перейдём на реальную плату

    def get_module_count(self):
        # В будущем будет читать пин MOD_POS.
        # Сейчас заглушка: возвращаем 0 (нет датчика)
        return 0

    @property
    def stack_size(self):
        return self.get_module_count()