"""
F5 Load Balancer configuration management.
"""
import os
import yaml
from pathlib import Path


def get_f5_config():
    """Load F5 configuration from YAML file or environment variables."""
    config_file = Path(__file__).parent / 'f5_config.yaml'
    
    if config_file.exists():
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
    else:
        # Default configuration
        config = {
            'f5_management': {
                'management_ips': ['10.1.1.0', '10.1.1.11'],
                'connection_type': 'management',
                'username': os.getenv('F5_USERNAME', 'admin'),
                'password': os.getenv('F5_PASSWORD', ''),
                'simulation_mode': os.getenv('F5_SIMULATION_MODE', 'true').lower() == 'true'
            },
            'defaults': {
                'load_balancing_method': 'round-robin',
                'monitor_interval': 5,
                'monitor_timeout': 16,
                'snat': 'auto',
                'http_profile': 'http'
            }
        }
    
    return config


def get_f5_device_config(device_ip: str):
    """Get configuration for a specific F5 device."""
    config = get_f5_config()
    
    # Check if device IP is in management IPs
    if device_ip in config.get('f5_management', {}).get('management_ips', []):
        return {
            'ip': device_ip,
            'username': config.get('f5_management', {}).get('username', 'admin'),
            'password': config.get('f5_management', {}).get('password', ''),
            'simulation_mode': config.get('f5_management', {}).get('simulation_mode', True)
        }
    
    return None

