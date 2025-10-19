# 🚗 AutoSniper - AI Car Deal Monitor

**AutoSniper** is an AI-powered car deal monitoring system that continuously scans PakWheels for undervalued cars and sends instant WhatsApp alerts when great deals are found.

## ✨ Features

- 🤖 **AI-Powered Analysis**: Uses Gemini AI to analyze car prices and detect good deals
- 📱 **WhatsApp Notifications**: Instant alerts via Twilio WhatsApp API
- 🔍 **Advanced Filtering**: Filter by year, city, make, model, and price range
- ⚙️ **Dynamic Configuration**: Web interface for easy configuration
- 📊 **Real-time Monitoring**: Continuous scanning with processing indicators
- 🎯 **Smart Targeting**: Focus on specific car models and locations
- 💰 **Margin Detection**: Configurable percentage thresholds for deal detection

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Install Python packages
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### 2. Configure Environment

```bash
# Copy environment template
cp env.example .env

# Edit .env file with your API keys
nano .env
```

**Required API Keys:**

- `SUPABASE_URL` and `SUPABASE_KEY` (for database)
- `GEMINI_API_KEY` (for AI analysis)
- `TWILIO_ACCOUNT_SID` and `TWILIO_AUTH_TOKEN` (for WhatsApp)
- `TARGET_WHATSAPP_NUMBER` (your WhatsApp number)

### 3. Start AutoSniper

```bash
# Easy startup (recommended)
python start_autosniper.py

# Or manual startup
python test_app.py
```

### 4. Access Web Interface

Open your browser and go to: **http://localhost:8000**

## 🎯 Usage

### Web Interface

1. **Visit**: http://localhost:8000
2. **Configure**: Click "⚙️ Configuration" button
3. **Set Filters**:
   - **Year**: Target specific years (e.g., 2022)
   - **City**: Focus on specific cities (e.g., Lahore)
   - **Make/Model**: Target specific brands and models
   - **Price Range**: Set minimum and maximum prices
   - **Margin Threshold**: Set percentage for good deals (e.g., 15%)
4. **Save Configuration**
5. **Monitor**: The system will automatically scan and alert you!

### Advanced Configuration

```json
{
  "year_filter": 2022,
  "city_filter": "Lahore",
  "make_filter": "Honda",
  "model_filter": "Civic",
  "price_range_min": 2000000,
  "price_range_max": 6000000,
  "price_threshold_percentage": 15.0,
  "monitored_models": ["Honda Civic", "Toyota Corolla"],
  "scraping_interval_minutes": 5
}
```

## 🔧 Commands

### Start AutoSniper

```bash
# Recommended: Full startup with checks
python start_autosniper.py

# Manual startup
python test_app.py

# Production startup
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Test Components

```bash
# Test scraper
python test_fixed_scraper.py

# Test advanced features
python demo_advanced_features.py

# Test WhatsApp notifications
python send_honda_civic_whatsapp.py
```

### Development

```bash
# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Run with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 📱 API Endpoints

- **Web Interface**: `GET /`
- **Health Check**: `GET /health`
- **API Status**: `GET /api/status`
- **Configuration**: `GET /api/config`
- **Update Config**: `POST /api/config`
- **Reset Config**: `POST /api/config/reset`
- **Manual Scan**: `POST /trigger-scan`
- **API Docs**: `GET /docs`

## 🎯 Example Use Cases

### 1. Find Honda Civic 2022 in Lahore

```json
{
  "year_filter": 2022,
  "city_filter": "Lahore",
  "make_filter": "Honda",
  "model_filter": "Civic",
  "price_threshold_percentage": 15.0
}
```

### 2. Monitor All Toyota Cars Under 5M PKR

```json
{
  "make_filter": "Toyota",
  "price_range_max": 5000000,
  "price_threshold_percentage": 10.0
}
```

### 3. Find Luxury Cars in Karachi

```json
{
  "city_filter": "Karachi",
  "price_range_min": 5000000,
  "price_threshold_percentage": 20.0
}
```

## 🔍 How It Works

1. **Continuous Monitoring**: Scans PakWheels every 5 minutes (configurable)
2. **AI Analysis**: Uses Gemini AI to analyze car prices vs market value
3. **Smart Filtering**: Applies your configured filters (year, city, price, etc.)
4. **Deal Detection**: Identifies cars significantly below market value
5. **WhatsApp Alerts**: Sends instant notifications with car details and links

## 📊 Monitoring Dashboard

The web interface shows:

- **Real-time Status**: Active monitoring indicator
- **Current Configuration**: Active filters and settings
- **Statistics**: Total scans, deals found, alerts sent
- **Processing Indicators**: Visual feedback during scans
- **Configuration Panel**: Easy setup and modification

## 🛠️ Troubleshooting

### Common Issues

1. **"Module not found" errors**

   ```bash
   pip install -r requirements.txt
   ```

2. **Playwright browser issues**

   ```bash
   playwright install chromium
   ```

3. **API key errors**

   - Check your `.env` file
   - Verify API keys are correct
   - Ensure services are active

4. **Port already in use**
   ```bash
   # Kill process on port 8000
   lsof -ti:8000 | xargs kill -9
   ```

### Debug Mode

```bash
# Run with debug logging
python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
from main import app
import uvicorn
uvicorn.run(app, host='0.0.0.0', port=8000, log_level='debug')
"
```

## 📈 Performance

- **Scraping Speed**: ~2-3 seconds per page
- **Memory Usage**: ~100-200MB
- **CPU Usage**: Low (background monitoring)
- **Network**: Minimal (only during scans)

## 🔒 Security

- Environment variables for sensitive data
- Input validation for all configurations
- Rate limiting for API calls
- Secure WhatsApp integration

## 📝 License

This project is for educational and personal use. Please respect PakWheels' terms of service.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

For issues and questions:

1. Check the troubleshooting section
2. Review the API documentation at `/docs`
3. Check the logs for error messages
4. Ensure all dependencies are installed

---

**Happy Car Hunting! 🚗💰**
# auto-sniper
