#!/usr/bin/env python3
"""Tests for Simple IoT Configuration Server"""

import unittest
import json
import threading
import time
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from server import run_server, config

SERVER_PORT = 8765

def get_url(path):
    """Helper to make GET request"""
    url = f'http://localhost:{SERVER_PORT}{path}'
    try:
        response = urlopen(url)
        return response.status, json.loads(response.read().decode())
    except HTTPError as e:
        return e.code, None

def post_url(path, data):
    """Helper to make POST request"""
    url = f'http://localhost:{SERVER_PORT}{path}'
    req = Request(url, data=json.dumps(data).encode(), headers={'Content-Type': 'application/json'})
    try:
        response = urlopen(req)
        return response.status, json.loads(response.read().decode())
    except HTTPError as e:
        return e.code, None

class TestConfigServer(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        # Start server in a thread
        cls.server_thread = threading.Thread(target=lambda: run_server(SERVER_PORT), daemon=True)
        cls.server_thread.start()
        time.sleep(0.5)  # Give server time to start
    
    def setUp(self):
        # Clear config before each test
        config.clear()
    
    def test_health_endpoint(self):
        """Test /health endpoint returns 200 and healthy status"""
        status, data = get_url('/health')
        self.assertEqual(status, 200)
        self.assertEqual(data['status'], 'healthy')
    
    def test_get_empty_config(self):
        """Test GET /config returns empty config when nothing stored"""
        status, data = get_url('/config')
        self.assertEqual(status, 200)
        self.assertEqual(data, {})
    
    def test_post_config(self):
        """Test POST /config stores configuration"""
        test_config = {'device1': 'active', 'device2': 'inactive'}
        status, data = post_url('/config', test_config)
        self.assertEqual(status, 200)
        self.assertEqual(data, test_config)
    
    def test_get_stored_config(self):
        """Test GET /config returns stored configuration"""
        test_config = {'device1': 'active'}
        post_url('/config', test_config)
        status, data = get_url('/config')
        self.assertEqual(status, 200)
        self.assertEqual(data, test_config)
    
    def test_update_config(self):
        """Test POST /config updates existing configuration"""
        post_url('/config', {'device1': 'active'})
        update_config = {'device2': 'inactive'}
        status, data = post_url('/config', update_config)
        self.assertEqual(status, 200)
        self.assertEqual(data, {'device1': 'active', 'device2': 'inactive'})
    
    def test_invalid_post_config(self):
        """Test POST /config with invalid JSON returns 400"""
        url = f'http://localhost:{SERVER_PORT}/config'
        req = Request(url, data=b'invalid json', headers={'Content-Type': 'application/json'})
        try:
            urlopen(req)
        except HTTPError as e:
            self.assertEqual(e.code, 400)
        else:
            self.fail('Expected HTTPError with 400 status')

if __name__ == '__main__':
    unittest.main()
