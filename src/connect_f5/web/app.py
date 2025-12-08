#!/usr/bin/env python
"""
Flask web application for F5 Load Balancer configuration management.
"""
import os
import json
import threading
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
from pathlib import Path

# Import crew and tools
from connect_f5.crew import ConnectF5
from connect_f5.config.f5_config import get_f5_config

# Get the directory where this module is located
_module_dir = Path(__file__).parent
_template_dir = _module_dir / 'templates'
_static_dir = _module_dir / 'static'

app = Flask(__name__, template_folder=str(_template_dir), static_folder=str(_static_dir))
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'f5-config-web-app-secret-key-change-in-production')
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Store active configuration tasks
active_tasks = {}


@app.route('/')
def index():
    """Serve the dashboard home page."""
    return render_template('dashboard.html')


@app.route('/api/f5-devices', methods=['GET'])
def get_f5_devices():
    """Get list of available F5 devices."""
    try:
        config = get_f5_config()
        devices = []
        for ip in config.get('f5_management', {}).get('management_ips', []):
            devices.append({
                'ip': ip,
                'name': f'F5-{ip}',
                'status': 'available'
            })
        return jsonify({'status': 'success', 'devices': devices})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/configure-service', methods=['POST'])
def configure_service():
    """Initiate F5 service configuration."""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['device_ip', 'vip_ip', 'port', 'pool_members']
        for field in required_fields:
            if field not in data:
                return jsonify({'status': 'error', 'message': f'Missing required field: {field}'}), 400
        
        # Prepare inputs for crew
        inputs = {
            'device_ip': data['device_ip'],
            'vip_ip': data['vip_ip'],
            'port': data['port'],
            'service_name': data.get('service_name', f"vs_{data['vip_ip'].replace('.', '_')}_{data['port']}"),
            'pool_name': data.get('pool_name', f"pool_{data['vip_ip'].replace('.', '_')}_{data['port']}"),
            'pool_members': data['pool_members'],
            'load_balancing_method': data.get('load_balancing_method', 'round-robin'),
            'monitor_type': data.get('monitor_type', 'http'),
            'monitor_name': data.get('monitor_name', f"monitor_{data['vip_ip'].replace('.', '_')}_{data['port']}"),
            'send_string': data.get('send_string', 'GET / HTTP/1.1\\r\\nHost: example.com\\r\\n\\r\\n'),
            'receive_string': data.get('receive_string', ''),
            'ssl_enabled': data.get('ssl_enabled', False),
            'certificate_name': data.get('certificate_name', ''),
            'client_ssl_profile': data.get('client_ssl_profile', ''),
            'server_ssl_profile': data.get('server_ssl_profile', ''),
            'snat': data.get('snat', 'auto'),
            'persistence': data.get('persistence', ''),
            'irules': data.get('irules', []),
            'http_profile': data.get('http_profile', 'http')
        }
        
        # Create a task ID
        task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Store task info
        active_tasks[task_id] = {
            'status': 'running',
            'inputs': inputs,
            'started_at': datetime.now().isoformat(),
            'progress': []
        }
        
        # Run crew in background thread
        def run_configuration():
            try:
                crew_instance = ConnectF5()
                # Create a crew with only F5 configuration tasks
                f5_crew = crew_instance.f5_configuration_crew()
                
                # Emit progress updates
                with app.app_context():
                    socketio.emit('task_progress', {
                        'task_id': task_id,
                        'status': 'running',
                        'message': 'Starting F5 service configuration...',
                        'step': 'pre_configuration'
                    })
                
                result = f5_crew.kickoff(inputs=inputs)
                
                active_tasks[task_id]['status'] = 'completed'
                active_tasks[task_id]['completed_at'] = datetime.now().isoformat()
                active_tasks[task_id]['result'] = str(result)
                
                with app.app_context():
                    socketio.emit('task_complete', {
                        'task_id': task_id,
                        'status': 'completed',
                        'result': str(result)
                    })
            except Exception as e:
                active_tasks[task_id]['status'] = 'failed'
                active_tasks[task_id]['error'] = str(e)
                with app.app_context():
                    socketio.emit('task_error', {
                        'task_id': task_id,
                        'status': 'failed',
                        'error': str(e)
                    })
        
        thread = threading.Thread(target=run_configuration, daemon=True)
        thread.start()
        
        return jsonify({
            'status': 'success',
            'task_id': task_id,
            'message': 'Configuration task started'
        })
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/configuration-status/<task_id>', methods=['GET'])
def get_configuration_status(task_id):
    """Get status of a configuration task."""
    if task_id not in active_tasks:
        return jsonify({'status': 'error', 'message': 'Task not found'}), 404
    
    task_info = active_tasks[task_id]
    return jsonify({
        'status': 'success',
        'task': task_info
    })


@app.route('/api/configuration-history', methods=['GET'])
def get_configuration_history():
    """Get history of past configurations."""
    # Return recent tasks
    history = []
    for task_id, task_info in list(active_tasks.items())[-10:]:
        history.append({
            'task_id': task_id,
            'status': task_info['status'],
            'started_at': task_info['started_at'],
            'service_name': task_info['inputs'].get('service_name', ''),
            'vip_ip': task_info['inputs'].get('vip_ip', ''),
            'port': task_info['inputs'].get('port', '')
        })
    
    return jsonify({'status': 'success', 'history': history})


@socketio.on('connect')
def handle_connect():
    """Handle client connection."""
    emit('connected', {'data': 'Connected to F5 Configuration Web App'})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection."""
    pass


@socketio.on('get_task_status')
def handle_get_task_status(data):
    """Handle request for task status."""
    task_id = data.get('task_id')
    if task_id in active_tasks:
        emit('task_status', {
            'task_id': task_id,
            'status': active_tasks[task_id]
        })
    else:
        emit('task_status', {
            'task_id': task_id,
            'status': 'not_found'
        })


def create_app():
    """Create and configure the Flask application."""
    return app


def run_web_app(host='127.0.0.1', port=5000, debug=False):
    """Run the web application."""
    print(f"Starting F5 Configuration Web App on http://{host}:{port}")
    socketio.run(app, host=host, port=port, debug=debug, use_reloader=False)


if __name__ == '__main__':
    run_web_app(debug=True)

