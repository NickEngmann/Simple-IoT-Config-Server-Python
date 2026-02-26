import pytest
from app import app

@pytest.fixture
def client():
    """Create a test client for the Flask app."""
    app.config['TESTING'] = True
    with app.test_client() as client:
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
    assert isinstance(json_data, dict)

def test_get_config_not_found(client):
    """Test getting a config for a non-existent device."""
    response = client.get('/config/device123')
    assert response.status_code == 404
    json_data = response.get_json()
    assert 'error' in json_data

def test_create_config(client):
    """Test creating a new device configuration."""
    config_data = {
        'device_id': 'device123',
        'name': 'Test Device',
        'settings': {'temperature': 72}
    }
    response = client.post('/config', json=config_data)
    assert response.status_code == 201
    json_data = response.get_json()
    assert json_data['message'] == 'Configuration saved'
    assert json_data['device_id'] == 'device123'

def test_get_config_after_create(client):
    """Test getting a config after it's been created."""
    # First create a config
    config_data = {
        'device_id': 'device456',
        'name': 'Another Device',
        'settings': {'humidity': 50}
    }
    client.post('/config', json=config_data)
    
    # Then retrieve it
    response = client.get('/config/device456')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['device_id'] == 'device456'
    assert json_data['name'] == 'Another Device'

def test_create_config_missing_device_id(client):
    """Test creating a config without device_id returns error."""
    response = client.post('/config', json={'name': 'Test'})
    assert response.status_code == 400
    json_data = response.get_json()
    assert 'error' in json_data
