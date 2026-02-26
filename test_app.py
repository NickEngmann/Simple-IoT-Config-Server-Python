#!/usr/bin/env python3
"""Tests for the Simple IoT Configuration Server."""

import pytest
from app import app


@pytest.fixture
def client():
    """Create a test client for the Flask application."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    """Test the /health endpoint returns healthy status."""
    response = client.get('/health')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['status'] == 'healthy'


def test_get_configs_empty(client):
    """Test getting configs when none exist returns empty dict."""
    response = client.get('/config')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data == {}


def test_create_config(client):
    """Test creating a new device configuration."""
    config_data = {
        'device_id': 'device_001',
        'name': 'Temperature Sensor',
        'type': 'sensor',
        'settings': {'interval': 60}
    }
    response = client.post('/config', json=config_data)
    assert response.status_code == 201
    json_data = response.get_json()
    assert json_data['message'] == 'Configuration saved'
    assert json_data['device_id'] == 'device_001'


def test_get_config_by_id(client):
    """Test getting a specific device configuration."""
    # First create a config
    config_data = {
        'device_id': 'device_002',
        'name': 'Humidity Sensor',
        'type': 'sensor'
    }
    client.post('/config', json=config_data)
    
    # Then retrieve it
    response = client.get('/config/device_002')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['device_id'] == 'device_002'
    assert json_data['name'] == 'Humidity Sensor'


def test_get_config_not_found(client):
    """Test getting a non-existent device configuration."""
    response = client.get('/config/nonexistent')
    assert response.status_code == 404
    json_data = response.get_json()
    assert 'error' in json_data


def test_delete_config(client):
    """Test deleting a device configuration."""
    # First create a config
    config_data = {
        'device_id': 'device_003',
        'name': 'Door Sensor',
        'type': 'sensor'
    }
    client.post('/config', json=config_data)
    
    # Then delete it
    response = client.delete('/config/device_003')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['message'] == 'Configuration deleted'
    
    # Verify it's gone
    response = client.get('/config/device_003')
    assert response.status_code == 404
