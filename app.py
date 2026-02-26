#!/usr/bin/env python3
"""Simple IoT Configuration Server for managing device configurations."""

from flask import Flask, request, jsonify

app = Flask(__name__)

# In-memory storage for device configurations
device_configs = {}


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint for monitoring server status."""
    return jsonify({'status': 'healthy'}), 200


@app.route('/config', methods=['GET'])
def get_configs():
    """Get all device configurations."""
    return jsonify(device_configs), 200


@app.route('/config/<device_id>', methods=['GET'])
def get_config(device_id):
    """Get configuration for a specific device."""
    if device_id in device_configs:
        return jsonify(device_configs[device_id]), 200
    return jsonify({'error': 'Device not found'}), 404


@app.route('/config', methods=['POST'])
def create_config():
    """Create or update device configuration."""
    data = request.get_json()
    if not data or 'device_id' not in data:
        return jsonify({'error': 'device_id is required'}), 400
    
    device_id = data['device_id']
    device_configs[device_id] = data
    return jsonify({'message': 'Configuration saved', 'device_id': device_id}), 201


@app.route('/config/<device_id>', methods=['DELETE'])
def delete_config(device_id):
    """Delete configuration for a specific device."""
    if device_id in device_configs:
        del device_configs[device_id]
        return jsonify({'message': 'Configuration deleted', 'device_id': device_id}), 200
    return jsonify({'error': 'Device not found'}), 404


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
