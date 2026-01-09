# Poly-Maker Web Application

A web-based control panel for the Poly-Maker automated market-making bot for Polymarket.

## Features

- **Bot Control**: Start, stop, and monitor bot status in real-time
- **Configuration Management**: Securely configure wallet address, private key, and Google Sheets URL
- **Parameter Dashboard**: View all available trading parameters and their descriptions
- **Live Monitoring**: Real-time status updates with uptime tracking
- **Log Viewer**: View bot logs directly in the browser
- **Responsive Design**: Works on desktop, tablet, and mobile devices

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Google Sheets

Create a Google Spreadsheet with the following worksheets:
- **Selected Markets**: Markets you want to trade
- **All Markets**: Full database of available Polymarket markets
- **Volatility Markets**: Low-volatility markets
- **Hyperparameters**: Trading parameter configuration
- **Full Markets**: Complete market metadata

See the main project README for detailed spreadsheet setup instructions.

### 3. Configure Google API Credentials

Place your Google API service account credentials JSON file in the project root:
```
poly-maker/
├── webapp/
└── service_account.json
```

## Usage

### Starting the Webapp

From the project root directory:

```bash
python webapp/app.py
```

Or from the webapp directory:

```bash
cd webapp
python app.py
```

The webapp will start on `http://localhost:5000`

### Using the Interface

1. **Configure Settings**
   - Enter your Ethereum wallet address
   - Enter your wallet private key (stored locally, never transmitted)
   - Enter your Google Spreadsheet URL
   - Click "Save Configuration"

2. **Start the Bot**
   - Once configured, click "Start Bot"
   - Monitor status in real-time
   - View logs to track bot activity

3. **Configure Trading Parameters**
   - Open your Google Spreadsheet
   - Navigate to the "Hyperparameters" worksheet
   - Edit parameter values for each market type
   - Changes take effect immediately

4. **Select Markets**
   - Open your Google Spreadsheet
   - Navigate to the "Selected Markets" worksheet
   - Add or remove markets to trade
   - Bot automatically trades selected markets

## Trading Parameters

The webapp displays the following configurable parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `trade_size` | Base order size per trade (in USDC) | 50 |
| `max_size` | Maximum position size before forced selling | 200 |
| `min_size` | Minimum order size | 20 |
| `stop_loss_threshold` | PnL % trigger for stop-loss selling (negative) | -5 |
| `take_profit_threshold` | PnL % target for take-profit selling | 2 |
| `volatility_threshold` | Max 3-hour volatility before stopping trades | 30 |
| `max_spread` | Max acceptable bid-ask spread (%) | 10 |
| `sleep_period` | Hours to pause trading after stop-loss | 3 |

These parameters are configured in your Google Spreadsheet's "Hyperparameters" worksheet.

## API Endpoints

The webapp provides the following REST API endpoints:

### Configuration
- `GET /api/config` - Get current configuration
- `POST /api/config` - Update configuration

### Bot Control
- `POST /api/bot/start` - Start the bot
- `POST /api/bot/stop` - Stop the bot
- `GET /api/bot/status` - Get bot status

### Information
- `GET /api/parameters` - Get available trading parameters
- `GET /api/bot/logs` - Get bot logs (last 50 lines)

## Security Notes

⚠️ **Important Security Considerations:**

1. **Private Key Storage**: Your private key is stored locally in the `.env` file and never transmitted over the network except to the blockchain
2. **Local Access Only**: By default, the webapp runs on `localhost` (127.0.0.1)
3. **Production Deployment**: If deploying to a server:
   - Use HTTPS
   - Implement proper authentication
   - Restrict access with firewall rules
   - Change the Flask secret key
   - Set `debug=False` in production

## Troubleshooting

### Bot Won't Start
- Verify configuration is complete and valid
- Check that Google Sheets URL is accessible
- Ensure service account credentials are properly configured
- Check bot logs for specific errors

### Configuration Won't Save
- Verify wallet address format (should be `0x` + 40 hex characters)
- Verify private key format (should be `0x` + 64 hex characters)
- Check file permissions on `.env` file

### Can't See Logs
- Start the bot at least once to generate logs
- Check that `bot.log` file exists in project root
- Verify file permissions

## Development

### Project Structure

```
webapp/
├── app.py                  # Flask application
├── templates/
│   └── index.html         # Main UI template
├── static/
│   ├── css/
│   │   └── style.css      # Styling
│   └── js/
│       └── script.js      # Frontend JavaScript
└── README.md              # This file
```

### Running in Debug Mode

```python
# app.py (already configured)
app.run(host='0.0.0.0', port=5000, debug=True)
```

## License

Same as the main Poly-Maker project (MIT License).

## Support

For issues or questions:
1. Check the main project README
2. Review bot logs for errors
3. Verify Google Sheets configuration
4. Ensure all dependencies are installed

---

**⚠️ Warning:** This bot trades with real funds on Polymarket. Always test with small amounts first and understand the risks involved.
