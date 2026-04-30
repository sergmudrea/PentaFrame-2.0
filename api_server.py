from aiohttp import web
import logging

log = logging.getLogger("pfmd.api")

class APIHandler:
    def __init__(self, manager, detector):
        self.manager = manager
        self.detector = detector

    async def status(self, request):
        modules = {}
        for addr, mod in self.manager.get_active_modules().items():
            modules[hex(addr)] = {
                'id': mod['id'],
                'model': mod['info'].get('model', 'unknown'),
                'state': mod['state'],
                'resources': mod.get('resources', {})
            }
        return web.json_response({'status': 'ok', 'modules': modules})

    async def scan(self, request):
        found = self.detector.scan()
        result = {}
        for addr, info in found.items():
            result[hex(addr)] = info
        return web.json_response({'found': result})

def start_api_server(manager, detector, port=8080):
    app = web.Application()
    handler = APIHandler(manager, detector)
    app.router.add_get('/api/v1/status', handler.status)
    app.router.add_get('/api/v1/scan', handler.scan)
    web.run_app(app, port=port, print=log.info)