"""
Flask webapp for Poly-Maker bot configuration and control
"""
import os
import sys
import json
import subprocess
import signal
import time
from pathlib import Path
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv, set_key

# Add parent directory to path to import bot modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

app = Flask(__name__)
app.config['SECRET_KEY'] = 'poly-maker-secret-key-change-in-production'

# Global variable to track bot process
bot_process = None
bot_status = {
    'running': False,
    'pid': None,
    'start_time': None,
    'error': None
}

ENV_FILE = Path(__file__).parent.parent / '.env'


@app.route('/')
def index():
    """Render the main configuration page"""
    return render_template('index.html')


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration from .env file"""
    load_dotenv(ENV_FILE)

    config = {
        'BROWSER_ADDRESS': os.getenv('BROWSER_ADDRESS', ''),
        'PK': os.getenv('PK', '')[:10] + '...' if os.getenv('PK') else '',  # Mask private key
        'SPREADSHEET_URL': os.getenv('SPREADSHEET_URL', ''),
    }

    return jsonify(config)


@app.route('/api/config', methods=['POST'])
def update_config():
    """Update configuration in .env file"""
    try:
        data = request.json

        # Validate required fields
        required_fields = ['BROWSER_ADDRESS', 'PK', 'SPREADSHEET_URL']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'success': False, 'error': f'Missing required field: {field}'}), 400

        # Validate Ethereum address format (basic check)
        if not data['BROWSER_ADDRESS'].startswith('0x') or len(data['BROWSER_ADDRESS']) != 42:
            return jsonify({'success': False, 'error': 'Invalid Ethereum address format'}), 400

        # Validate private key format (basic check)
        if not data['PK'].startswith('0x') or len(data['PK']) != 66:
            return jsonify({'success': False, 'error': 'Invalid private key format (should be 0x + 64 hex chars)'}), 400

        # Create .env file if it doesn't exist
        if not ENV_FILE.exists():
            ENV_FILE.touch()

        # Update environment variables
        set_key(ENV_FILE, 'BROWSER_ADDRESS', data['BROWSER_ADDRESS'])
        set_key(ENV_FILE, 'PK', data['PK'])
        set_key(ENV_FILE, 'SPREADSHEET_URL', data['SPREADSHEET_URL'])

        return jsonify({'success': True, 'message': 'Configuration updated successfully'})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/bot/start', methods=['POST'])
def start_bot():
    """Start the market-making bot"""
    global bot_process, bot_status

    try:
        # Check if bot is already running
        if bot_process is not None and bot_process.poll() is None:
            return jsonify({'success': False, 'error': 'Bot is already running'}), 400

        # Verify configuration exists
        load_dotenv(ENV_FILE)
        if not all([os.getenv('BROWSER_ADDRESS'), os.getenv('PK'), os.getenv('SPREADSHEET_URL')]):
            return jsonify({'success': False, 'error': 'Configuration incomplete. Please update settings first.'}), 400

        # Get the project root directory
        project_root = Path(__file__).parent.parent

        # Start the bot as a subprocess
        bot_process = subprocess.Popen(
            [sys.executable, 'main.py'],
            cwd=project_root,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        bot_status = {
            'running': True,
            'pid': bot_process.pid,
            'start_time': time.time(),
            'error': None
        }

        return jsonify({
            'success': True,
            'message': 'Bot started successfully',
            'pid': bot_process.pid
        })

    except Exception as e:
        bot_status['error'] = str(e)
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/bot/stop', methods=['POST'])
def stop_bot():
    """Stop the market-making bot"""
    global bot_process, bot_status

    try:
        if bot_process is None or bot_process.poll() is not None:
            bot_status['running'] = False
            return jsonify({'success': False, 'error': 'Bot is not running'}), 400

        # Send SIGTERM to gracefully stop the bot
        bot_process.terminate()

        # Wait up to 10 seconds for graceful shutdown
        try:
            bot_process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            # Force kill if not stopped gracefully
            bot_process.kill()
            bot_process.wait()

        bot_status = {
            'running': False,
            'pid': None,
            'start_time': None,
            'error': None
        }
        bot_process = None

        return jsonify({'success': True, 'message': 'Bot stopped successfully'})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/bot/status', methods=['GET'])
def get_status():
    """Get current bot status"""
    global bot_process, bot_status

    # Update running status based on process state
    if bot_process is not None:
        poll_result = bot_process.poll()
        if poll_result is not None:
            # Process has ended
            bot_status['running'] = False
            bot_status['pid'] = None
            if poll_result != 0:
                bot_status['error'] = f'Bot process exited with code {poll_result}'

    # Calculate uptime if running
    uptime = None
    if bot_status['running'] and bot_status['start_time']:
        uptime = int(time.time() - bot_status['start_time'])

    return jsonify({
        'running': bot_status['running'],
        'pid': bot_status['pid'],
        'uptime': uptime,
        'error': bot_status['error']
    })


@app.route('/api/bot/logs', methods=['GET'])
def get_logs():
    """Get bot logs (last 50 lines)"""
    try:
        log_file = Path(__file__).parent.parent / 'bot.log'

        if not log_file.exists():
            return jsonify({'logs': 'No logs available yet.'})

        # Read last 50 lines
        with open(log_file, 'r') as f:
            lines = f.readlines()
            last_lines = lines[-50:] if len(lines) > 50 else lines

        return jsonify({'logs': ''.join(last_lines)})

    except Exception as e:
        return jsonify({'logs': f'Error reading logs: {str(e)}'})


@app.route('/api/parameters', methods=['GET'])
def get_parameters():
    """Get available trading parameters and their descriptions"""
    parameters = {
        'trade_size': {
            'description': 'Base order size per trade (in USDC)',
            'type': 'number',
            'min': 1,
            'default': 50
        },
        'max_size': {
            'description': 'Maximum position size before forced selling',
            'type': 'number',
            'min': 1,
            'default': 200
        },
        'min_size': {
            'description': 'Minimum order size',
            'type': 'number',
            'min': 1,
            'default': 20
        },
        'stop_loss_threshold': {
            'description': 'PnL % trigger for stop-loss selling (negative value)',
            'type': 'number',
            'max': 0,
            'default': -5
        },
        'take_profit_threshold': {
            'description': 'PnL % target for take-profit selling',
            'type': 'number',
            'min': 0,
            'default': 2
        },
        'volatility_threshold': {
            'description': 'Max 3-hour volatility before stopping trades',
            'type': 'number',
            'min': 0,
            'default': 30
        },
        'max_spread': {
            'description': 'Max acceptable bid-ask spread (%)',
            'type': 'number',
            'min': 0,
            'default': 10
        },
        'sleep_period': {
            'description': 'Hours to pause trading after stop-loss',
            'type': 'number',
            'min': 0,
            'default': 3
        }
    }

    return jsonify(parameters)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
