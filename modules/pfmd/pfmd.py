#!/usr/bin/env python3
# pfmd.py – PentaFrame Module Daemon v0.1
# Автоопределение модулей, горячая замена, стек, ресурсы.

import argparse
import logging
import time
import yaml
import threading
import queue
import signal
import sys

import RPi.GPIO as GPIO

from module_detector import I2CModuleDetector, CompositeDetector
from module_manager import ModuleManager
from api_server import start_api_server
from stack_manager import StackPositionDetector
from power_control import ModulePowerControl
from resource_allocator import ResourceAllocator

logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(name)s: %(message)s')
log = logging.getLogger("pfmd")

class PentaFrameDaemon:
    def __init__(self, config_path):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        self.event_queue = queue.Queue()
        self.exit_event = threading.Event()

        # Детекторы
        detectors = []
        i2c_conf = self.config.get('detectors', {}).get('i2c', {})
        if i2c_conf:
            detectors.append(I2CModuleDetector(
                bus_num=i2c_conf.get('bus', 1),
                eeprom_addresses=i2c_conf.get('eeprom_addresses', range(0x50, 0x58))
            ))
        self.detector = CompositeDetector(detectors)

        # Стек позиционирования
        self.stack_detector = StackPositionDetector(
            pin_mode=i2c_conf.get('stack_mode', 'digital'),
            gpio_pin=i2c_conf.get('stack_gpio', 17)
        )

        # Питание модулей
        power_pins = {int(k): v for k, v in self.config.get('power', {}).get('pins', {}).items()}
        self.power_control = ModulePowerControl(power_pins)

        # Распределение ресурсов
        self.allocator = ResourceAllocator(self.config.get('resources', {}))

        # Менеджер модулей
        self.manager = ModuleManager(self.config.get('module_db', '/etc/pfmd/modules.yaml'))

        # События от датчиков
        if self.config.get('hall_sensor_pin'):
            threading.Thread(target=self._hall_sensor_loop, daemon=True).start()

        self._running = True

    def _hall_sensor_loop(self):
        hall_pin = self.config['hall_sensor_pin']
        GPIO.setup(hall_pin, GPIO.IN)
        while self._running:
            if GPIO.wait_for_edge(hall_pin, GPIO.RISING, timeout=1000):
                self.event_queue.put('module_attached')
            time.sleep(0.1)

    def _handle_event(self, event):
        if event == 'module_attached':
            log.info("HALL sensor: module attachment detected. Triggering rescan.")
            # принудительное сканирование будет в следующем цикле

    def _scan_and_register(self):
        new_modules = self.detector.scan()
        for addr, info in new_modules.items():
            # временная эвристика позиции по порядку обнаружения
            position = self.stack_detector.get_module_count()
            resources = self.allocator.allocate(info.get('driver', 'generic'), position, addr)
            # включаем питание для слота (если ещё не включено)
            self.power_control.power_on(position)
            # регистрируем
            self.manager.register_module(addr, info['id'], info, resources)
        return len(new_modules)

    def run(self):
        log.info("pfmd v0.1 started. Press Ctrl+C to exit.")
        # запускаем REST API в отдельном потоке
        api_port = self.config.get('api_port', 8080)
        api_thread = threading.Thread(
            target=start_api_server,
            args=(self.manager, self.detector, api_port),
            daemon=True
        )
        api_thread.start()

        try:
            while self._running:
                # обрабатываем события (hot-plug)
                while not self.event_queue.empty():
                    ev = self.event_queue.get()
                    self._handle_event(ev)

                # плановое сканирование
                self._scan_and_register()
                time.sleep(self.config.get('scan_interval', 2))
        except KeyboardInterrupt:
            self._running = False
        finally:
            GPIO.cleanup()
            log.info("pfmd stopped.")

def main():
    parser = argparse.ArgumentParser(description="PentaFrame Module Daemon")
    parser.add_argument('--config', default='/etc/pfmd/config.yaml', help='Path to config file')
    args = parser.parse_args()

    daemon = PentaFrameDaemon(args.config)
    daemon.run()

if __name__ == "__main__":
    main()