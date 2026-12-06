# Architecture of pfmd

## Core concept

pfmd (PentaFrame Module Daemon) is a system service that:

1. Scans communication busses (I2C, SPI, USB) for modules.
2. Reads the module’s EEPROM and identifies it.
3. Determines the stack position (via MOD_POS line).
4. Allocates hardware resources (SPI CS, I2C channels, UART).
5. Powers the appropriate slot.
6. Loads the driver (kernel module or user‑space script).
7. Answers GUI requests via REST API.

## Data flow

Hall sensor → event → pfmd main loop → CompositeDetector.scan() → I2CModuleDetector → EEPROM data → ModuleManager.register_module() → driver loading → status 'active'

## Hot‑plug

When a module is removed (HALL signal lost), the daemon unloads the driver and cuts power to the slot.  
Timeline: < 200 ms detection, < 100 ms shutdown.