import pytest
from app import app, device_configs

@pytest.fixture
def client():
    """Create a test client for the Flask app."""
    app.config['TESTING'] = True
    client = app.test_client()
    
    # Clear device_configs before each test
    device_configs.clear()
    
    yield client

def test_health_endpoint(client):
    """Test the health check endpoint."""
    response = client.get('/health')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['status'] == 'healthy'

def test_get_configs_empty(client):
    """Test getting configs when none exist."""
    response = client.get('/config')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data == {}

def test_get_config_not_found(client):
    """Test getting a config for a non-existent device."""
    response = client.get('/config/device123')
    assert response.status_code == 404
    json_data = response.get_json()
    assert 'error' in json_data

def test_add_config(client):
    """Test adding a new device configuration."""
    config_data = {
        'device_id': 'device123',
        'name': 'Test Device',
        'type': 'sensor',
        'settings': {'threshold': 100}
    }
    response = client.post('/config', json=config_data)
    assert response.status_code == 201
    json_data = response.get_json()
    assert 'message' in json_data
    assert json_data['device_id'] == 'device123'

def test_add_config_missing_device_id(client):
    """Test adding a config without device_id."""
    config_data = {'name': 'Test Device'}
    response = client.post('/config', json=config_data)
    assert response.status_code == 400
    json_data = response.get_json()
    assert 'error' in json_data

def test_get_config_after_add(client):
    """Test getting a config after it has been added."""
    config_data = {
        'device_id': 'device456',
        'name': 'Another Device',
        'type': 'actuator'
    }
    client.post('/config', json=config_data)
    
    response = client.get('/config/device456')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['device_id'] == 'device456'
    assert json_data['name'] == 'Another Device'
