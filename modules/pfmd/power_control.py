import RPi.GPIO as GPIO
import logging
import time

log = logging.getLogger("pfmd.power")

class ModulePowerControl:
    def __init__(self, power_pins):
        """power_pins: dict {slot: gpio_pin}"""
        self.pins = power_pins
        GPIO.setmode(GPIO.BCM)  # уже один раз вызван в main
        for pin in power_pins.values():
            GPIO.setup(pin, GPIO.OUT)
            GPIO.output(pin, GPIO.LOW)

    def power_on(self, slot):
        if slot in self.pins:
            GPIO.output(self.pins[slot], GPIO.HIGH)
            log.info(f"Power ON slot {slot}")
            time.sleep(0.05)

    def power_off(self, slot):
        if slot in self.pins:
            GPIO.output(self.pins[slot], GPIO.LOW)
            log.info(f"Power OFF slot {slot}")

    def power_cycle(self, slot):
        self.power_off(slot)
        time.sleep(0.1)
        self.power_on(slot)