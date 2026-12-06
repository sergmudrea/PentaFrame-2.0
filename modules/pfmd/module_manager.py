import logging
import subprocess
import yaml
import os

log = logging.getLogger("pfmd.manager")

class ModuleManager:
    def __init__(self, module_db_path):
        self._active_modules = {}  # addr -> { 'id': ..., 'info': ..., 'driver': ..., 'resources': ... }
        self._db = self._load_db(module_db_path)

    def _load_db(self, path):
        if not os.path.exists(path):
            log.warning(f"Module database not found at {path}")
            return {}
        with open(path, 'r') as f:
            return yaml.safe_load(f)

    def register_module(self, addr, module_id, info, resources=None):
        if addr in self._active_modules:
            return  # уже зарегистрирован

        self._active_modules[addr] = {
            'id': module_id,
            'info': info,
            'driver': info.get('driver', 'generic'),
            'resources': resources or {},
            'state': 'init'
        }
        log.info(f"Module {info.get('model','?')} (ID:{module_id}) registered at 0x{addr:02X}. Loading driver.")
        self._load_driver(addr)

    def _load_driver(self, addr):
        mod = self._active_modules[addr]
        driver_name = mod['driver']
        driver_config = self._db.get(driver_name, {})
        # kernel module
        if driver_config.get('kernel_module'):
            try:
                subprocess.run(['modprobe', driver_config['kernel_module']], check=True)
                log.info(f"Loaded kernel module: {driver_config['kernel_module']}")
            except Exception as e:
                log.error(f"Failed to load kernel module: {e}")

        # userland script
        if driver_config.get('script'):
            try:
                script = driver_config['script']
                subprocess.Popen([script, str(addr)])
                log.info(f"Started driver script for {addr}")
            except Exception as e:
                log.error(f"Script error: {e}")

        mod['state'] = 'active'

    def get_active_modules(self):
        return self._active_modules