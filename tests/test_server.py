#!/usr/bin/env python3
"""Tests for the IoT Configuration Server."""

import json
import os
import sys
import tempfile
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler
from unittest.mock import Mock, patch, MagicMock

import pytest

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from server import IoTConfigHandler, create_server


class MockServer:
    """Mock server object for testing."""
    def __init__(self):
        self.allow_reuse_address = True


class MockWFile:
    """Mock wfile for testing."""
    def __init__(self):
        self.content = b''
    
    def write(self, data):
        self.content = data
    
    def flush(self):
        pass


class TestIoTConfigHandler:
    """Test cases for IoTConfigHandler."""
    
    @pytest.fixture
    def temp_config_dir(self, tmp_path):
        """Create a temporary config directory for testing."""
        config_dir = tmp_path / 'configs'
        config_dir.mkdir()
        return str(config_dir)
    
    def create_handler(self, temp_config_dir, path='/', method='GET'):
        """Create a properly initialized handler."""
        # Create a minimal request object
        request = Mock()
        request.makefile = Mock(return_value=Mock(read=lambda: b''))
        
        client_address = ('127.0.0.1', 8080)
        server = MockServer()
        
        # Create handler instance
        handler = IoTConfigHandler.__new__(IoTConfigHandler)
        handler.config_dir = temp_config_dir
        handler.request = request
        handler.client_address = client_address
        handler.server = server
        handler.raw_requestline = b'GET / HTTP/1.1'
        handler.error = None
        handler.headers = {}
        handler.rfile = Mock()
        handler.wfile = MockWFile()
        handler.request_version = 'HTTP/1.1'
        handler.command = method
        handler.path = path
        handler.requestline = f'{method} {path} HTTP/1.1'
        handler.responses = {200: 'OK', 201: 'Created', 404: 'Not Found', 409: 'Conflict'}
        
        return handler
    
    def test_health_endpoint(self, temp_config_dir):
        """Test health check endpoint."""
        handler = self.create_handler(temp_config_dir, '/health', 'GET')
        handler.do_GET()
        
        response = json.loads(handler.wfile.content.decode())
        assert response['status'] == 'healthy'
    
    def test_get_devices_empty(self, temp_config_dir):
        """Test getting devices when none exist."""
        handler = self.create_handler(temp_config_dir, '/devices', 'GET')
        handler.do_GET()
        
        response = json.loads(handler.wfile.content.decode())
        assert 'devices' in response
        assert response['devices'] == []
    
    def test_get_devices_with_devices(self, temp_config_dir):
        """Test getting devices when some exist."""
        # Create some test device configs
        device1 = os.path.join(temp_config_dir, 'device1.json')
        device2 = os.path.join(temp_config_dir, 'device2.json')
        with open(device1, 'w') as f:
            json.dump({'name': 'Device 1'}, f)
        with open(device2, 'w') as f:
            json.dump({'name': 'Device 2'}, f)
        
        handler = self.create_handler(temp_config_dir, '/devices', 'GET')
        handler.do_GET()
        
        response = json.loads(handler.wfile.content.decode())
        assert 'devices' in response
        assert len(response['devices']) == 2
    
    def test_get_device_not_found(self, temp_config_dir):
        """Test getting a specific device that doesn't exist."""
        handler = self.create_handler(temp_config_dir, '/devices/nonexistent', 'GET')
        handler.do_GET()
        
        response = json.loads(handler.wfile.content.decode())
        assert 'error' in response
    
    def test_create_device(self, temp_config_dir):
        """Test creating a new device."""
        handler = self.create_handler(temp_config_dir, '/devices/newdevice', 'POST')
        handler.headers = {'Content-Length': '25'}
        handler.rfile.read = Mock(return_value=b'{"name":"New Device"}')
        
        handler.do_POST()
        
        response = json.loads(handler.wfile.content.decode())
        assert 'device_id' in response
        assert response['device_id'] == 'newdevice'
        
        # Verify file was created
        config_file = os.path.join(temp_config_dir, 'newdevice.json')
        assert os.path.exists(config_file)
    
    def test_create_device_conflict(self, temp_config_dir):
        """Test creating a device that already exists."""
        # Create existing device
        config_file = os.path.join(temp_config_dir, 'existing.json')
        with open(config_file, 'w') as f:
            json.dump({}, f)
        
        handler = self.create_handler(temp_config_dir, '/devices/existing', 'POST')
        handler.headers = {'Content-Length': '2'}
        handler.rfile.read = Mock(return_value=b'{}')
        
        handler.do_POST()
        
        response = json.loads(handler.wfile.content.decode())
        assert 'error' in response
    
    def test_delete_device(self, temp_config_dir):
        """Test deleting a device."""
        # Create device to delete
        config_file = os.path.join(temp_config_dir, 'todelete.json')
        with open(config_file, 'w') as f:
            json.dump({}, f)
        
        handler = self.create_handler(temp_config_dir, '/devices/todelete', 'DELETE')
        handler.do_DELETE()
        
        response = json.loads(handler.wfile.content.decode())
        assert 'device_id' in response
        
        # Verify file was deleted
        assert not os.path.exists(config_file)
    
    def test_delete_device_not_found(self, temp_config_dir):
        """Test deleting a device that doesn't exist."""
        handler = self.create_handler(temp_config_dir, '/devices/nonexistent', 'DELETE')
        handler.do_DELETE()
        
        response = json.loads(handler.wfile.content.decode())
        assert 'error' in response
    
    def test_get_config(self, temp_config_dir):
        """Test getting configuration."""
        # Create config file
        config_file = os.path.join(temp_config_dir, 'device1.json')
        with open(config_file, 'w') as f:
            json.dump({'setting1': 'value1'}, f)
        
        handler = self.create_handler(temp_config_dir, '/config/device1', 'GET')
        handler.do_GET()
        
        response = json.loads(handler.wfile.content.decode())
        assert 'config' in response
        assert response['config']['setting1'] == 'value1'
    
    def test_update_config(self, temp_config_dir):
        """Test updating configuration."""
        # Create initial config
        config_file = os.path.join(temp_config_dir, 'device1.json')
        with open(config_file, 'w') as f:
            json.dump({'setting1': 'old'}, f)
        
        handler = self.create_handler(temp_config_dir, '/config/device1', 'PUT')
        handler.headers = {'Content-Length': '25'}
        handler.rfile.read = Mock(return_value=b'{"setting1":"new"}')
        
        handler.do_PUT()
        
        response = json.loads(handler.wfile.content.decode())
        assert 'device_id' in response
        
        # Verify update
        with open(config_file, 'r') as f:
            config = json.load(f)
        assert config['setting1'] == 'new'
    
    def test_update_config_not_found(self, temp_config_dir):
        """Test updating a config that doesn't exist."""
        handler = self.create_handler(temp_config_dir, '/config/nonexistent', 'PUT')
        handler.headers = {'Content-Length': '2'}
        handler.rfile.read = Mock(return_value=b'{}')
        
        handler.do_PUT()
        
        response = json.loads(handler.wfile.content.decode())
        assert 'error' in response
    
    def test_create_config(self, temp_config_dir):
        """Test creating a new configuration."""
        handler = self.create_handler(temp_config_dir, '/config/newdevice', 'POST')
        handler.headers = {'Content-Length': '25'}
        handler.rfile.read = Mock(return_value=b'{"name":"New Device"}')
        
        handler.do_POST()
        
        response = json.loads(handler.wfile.content.decode())
        assert 'device_id' in response
        
        # Verify file was created
        config_file = os.path.join(temp_config_dir, 'newdevice.json')
        assert os.path.exists(config_file)
    
    def test_delete_config(self, temp_config_dir):
        """Test deleting a configuration."""
        # Create config to delete
        config_file = os.path.join(temp_config_dir, 'todelete.json')
        with open(config_file, 'w') as f:
            json.dump({}, f)
        
        handler = self.create_handler(temp_config_dir, '/config/todelete', 'DELETE')
        handler.do_DELETE()
        
        response = json.loads(handler.wfile.content.decode())
        assert 'device_id' in response
        
        # Verify file was deleted
        assert not os.path.exists(config_file)
    
    def test_404_not_found(self, temp_config_dir):
        """Test 404 response for unknown endpoints."""
        handler = self.create_handler(temp_config_dir, '/unknown/endpoint', 'GET')
        handler.do_GET()
        
        response = json.loads(handler.wfile.content.decode())
        assert 'error' in response


class TestCreateServer:
    """Test cases for server creation."""
    
    def test_create_server_default_port(self):
        """Test server creation with default port."""
        server = create_server()
        assert server is not None
        assert server.server_address[1] == 8080
    
    def test_create_server_custom_port(self):
        """Test server creation with custom port."""
        server = create_server(port=9000)
        assert server is not None
        assert server.server_address[1] == 9000


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
