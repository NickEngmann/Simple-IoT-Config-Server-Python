#!/usr/bin/env python3
"""Simple IoT Configuration Server for managing IoT device configurations."""

import json
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs


class IoTConfigHandler(BaseHTTPRequestHandler):
    """HTTP request handler for IoT configuration management."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.config_dir = os.environ.get('CONFIG_DIR', './configs')
        os.makedirs(self.config_dir, exist_ok=True)
    
    def _send_response(self, status_code, data):
        """Send JSON response with proper headers."""
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def _read_json_body(self):
        """Read and parse JSON from request body."""
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            return None
        body = self.rfile.read(content_length)
        return json.loads(body.decode())
    
    def do_GET(self):
        """Handle GET requests."""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        query_params = parse_qs(parsed_path.query)
        
        if path == '/devices' or path.startswith('/devices/'):
            self._handle_devices_get(path)
        elif path == '/config' or path.startswith('/config/'):
            self._handle_config_get(path)
        elif path == '/health':
            self._send_response(200, {'status': 'healthy'})
        else:
            self._send_response(404, {'error': 'Not found'})
    
    def do_POST(self):
        """Handle POST requests."""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path.startswith('/devices/'):
            self._handle_devices_post(path)
        elif path.startswith('/config/'):
            self._handle_config_post(path)
        else:
            self._send_response(404, {'error': 'Not found'})
    
    def do_PUT(self):
        """Handle PUT requests."""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path.startswith('/config/'):
            self._handle_config_put(path)
        else:
            self._send_response(404, {'error': 'Not found'})
    
    def do_DELETE(self):
        """Handle DELETE requests."""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path.startswith('/devices/'):
            self._handle_devices_delete(path)
        elif path.startswith('/config/'):
            self._handle_config_delete(path)
        else:
            self._send_response(404, {'error': 'Not found'})
    
    def _handle_devices_get(self, path):
        """Handle device listing and retrieval."""
        if path == '/devices':
            devices = []
            if os.path.exists(self.config_dir):
                devices = [f for f in os.listdir(self.config_dir) 
                          if os.path.isfile(os.path.join(self.config_dir, f))]
            self._send_response(200, {'devices': devices})
        else:
            device_id = path.split('/')[-1]
            config_file = os.path.join(self.config_dir, f'{device_id}.json')
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    config = json.load(f)
                self._send_response(200, {'device_id': device_id, 'config': config})
            else:
                self._send_response(404, {'error': 'Device not found'})
    
    def _handle_devices_post(self, path):
        """Handle device creation."""
        device_id = path.split('/')[-1]
        config_file = os.path.join(self.config_dir, f'{device_id}.json')
        
        if os.path.exists(config_file):
            self._send_response(409, {'error': 'Device already exists'})
            return
        
        body = self._read_json_body()
        if body is None:
            body = {}
        
        with open(config_file, 'w') as f:
            json.dump(body, f, indent=2)
        
        self._send_response(201, {'message': 'Device created', 'device_id': device_id})
    
    def _handle_devices_delete(self, path):
        """Handle device deletion."""
        device_id = path.split('/')[-1]
        config_file = os.path.join(self.config_dir, f'{device_id}.json')
        
        if os.path.exists(config_file):
            os.remove(config_file)
            self._send_response(200, {'message': 'Device deleted', 'device_id': device_id})
        else:
            self._send_response(404, {'error': 'Device not found'})
    
    def _handle_config_get(self, path):
        """Handle configuration retrieval."""
        if path == '/config':
            self._send_response(200, {'message': 'Use /config/{device_id} for specific config'})
        else:
            device_id = path.split('/')[-1]
            config_file = os.path.join(self.config_dir, f'{device_id}.json')
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    config = json.load(f)
                self._send_response(200, {'device_id': device_id, 'config': config})
            else:
                self._send_response(404, {'error': 'Configuration not found'})
    
    def _handle_config_post(self, path):
        """Handle configuration creation."""
        device_id = path.split('/')[-1]
        config_file = os.path.join(self.config_dir, f'{device_id}.json')
        
        if os.path.exists(config_file):
            self._send_response(409, {'error': 'Configuration already exists'})
            return
        
        body = self._read_json_body()
        if body is None:
            body = {}
        
        with open(config_file, 'w') as f:
            json.dump(body, f, indent=2)
        
        self._send_response(201, {'message': 'Configuration created', 'device_id': device_id})
    
    def _handle_config_put(self, path):
        """Handle configuration update."""
        device_id = path.split('/')[-1]
        config_file = os.path.join(self.config_dir, f'{device_id}.json')
        
        if not os.path.exists(config_file):
            self._send_response(404, {'error': 'Configuration not found'})
            return
        
        body = self._read_json_body()
        if body is None:
            body = {}
        
        with open(config_file, 'w') as f:
            json.dump(body, f, indent=2)
        
        self._send_response(200, {'message': 'Configuration updated', 'device_id': device_id})
    
    def _handle_config_delete(self, path):
        """Handle configuration deletion."""
        device_id = path.split('/')[-1]
        config_file = os.path.join(self.config_dir, f'{device_id}.json')
        
        if os.path.exists(config_file):
            os.remove(config_file)
            self._send_response(200, {'message': 'Configuration deleted', 'device_id': device_id})
        else:
            self._send_response(404, {'error': 'Configuration not found'})
    
    def log_message(self, format, *args):
        """Suppress default logging."""
        pass


def create_server(port=8080):
    """Create and return an HTTP server instance."""
    server = HTTPServer(('', port), IoTConfigHandler)
    return server


def main():
    """Main entry point."""
    port = int(os.environ.get('SERVER_PORT', 8080))
    server = create_server(port)
    print(f'Starting IoT Configuration Server on port {port}')
    server.serve_forever()


if __name__ == '__main__':
    main()
