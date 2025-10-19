# AutoSniper Usage Guide

## 🚀 Quick Start

### 1. Initial Setup

```bash
# Run setup script
python setup.py

# Install dependencies
python deploy.py
```

### 2. Configure Environment

Edit `.env` file with your API keys:

```env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
GEMINI_API_KEY=your_gemini_api_key
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TARGET_WHATSAPP_NUMBER=whatsapp:+923001234567
```

### 3. Setup Database

1. Create Supabase project
2. Run `database_schema.sql` in Supabase SQL Editor
3. Copy URL and API key to `.env`

### 4. Test System

```bash
python test_system.py
```

### 5. Start Monitoring

```bash
python start.py
# or
python main.py
```

## 📱 WhatsApp Setup

### Twilio WhatsApp Sandbox (Testing)

1. Sign up for Twilio
2. Enable WhatsApp Sandbox
3. Send "join <sandbox-code>" to the sandbox number
4. Use sandbox number in `TWILIO_WHATSAPP_NUMBER`

### Production WhatsApp (Recommended)

1. Apply for WhatsApp Business API access
2. Get approved by Meta
3. Use your business number

## 🔧 Configuration Options

### Monitored Models

Edit `MONITORED_MODELS` in `.env`:

```env
MONITORED_MODELS=Honda Civic, Toyota Corolla, Suzuki Alto, Honda City, Toyota Camry
```

### Price Threshold

Set minimum discount to trigger alerts:

```env
PRICE_THRESHOLD_PERCENTAGE=15  # 15% below market
```

### Scraping Frequency

```env
SCRAPING_INTERVAL_MINUTES=5  # Check every 5 minutes
```

## 📊 Monitoring Dashboard

Access the web interface at `http://localhost:8000`:

- **Status**: System health and monitoring status
- **Health Check**: `/health` endpoint
- **Manual Scan**: `POST /trigger-scan`

## 🚨 Troubleshooting

### Common Issues

1. **"No module named 'src'"**

   ```bash
   # Run from project root directory
   cd /path/to/auto-sniper
   python main.py
   ```

2. **WhatsApp not working**

   - Check Twilio credentials
   - Verify phone number format: `whatsapp:+923001234567`
   - Test with sandbox first

3. **Scraping fails**

   - PakWheels may have changed structure
   - Check internet connection
   - Review logs for specific errors

4. **AI analysis fails**
   - Verify Gemini API key
   - Check API quota
   - Ensure internet connection

### Debug Mode

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📈 Analytics

### Database Views

- `daily_stats`: Daily statistics
- `model_stats`: Statistics by car model

### Logs

Check logs in the `logs/` directory for detailed information.

## 🔒 Security

### API Key Management

- Never commit `.env` file to version control
- Use environment variables in production
- Rotate API keys regularly

### Rate Limiting

- Respect PakWheels' terms of service
- Use delays between requests
- Monitor API usage

## 🚀 Deployment

### Local Development

```bash
python main.py
```

### Production (Docker)

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

### Cloud Deployment

- **Railway**: Connect GitHub repo
- **Render**: Deploy from GitHub
- **Google Cloud**: Use Cloud Run
- **AWS**: Use Elastic Beanstalk

## 📞 Support

### Getting Help

1. Check the troubleshooting section
2. Review logs for error messages
3. Ensure all API keys are configured
4. Test individual components

### Common Commands

```bash
# Test system
python test_system.py

# Check environment
python -c "from src.config import Config; print(Config.MONITORED_MODELS)"

# Manual scan
curl -X POST http://localhost:8000/trigger-scan
```

## 🎯 Tips for Best Results

1. **Start with popular models**: Honda Civic, Toyota Corolla
2. **Set reasonable thresholds**: 15-20% below market
3. **Monitor during peak hours**: Evening and weekends
4. **Check alerts regularly**: Don't miss good deals
5. **Update baselines**: Let system learn from data

## 📱 Example WhatsApp Alert

```
🚗 Hot Deal Found!

2020 Honda Civic Oriel — PKR 47.5 lac
Market Avg: PKR 55 lac (14% below market)
📍 Lahore | 38,000 km

https://www.pakwheels.com/used-cars/...

Analysis:
This appears to be a genuine good deal based on market trends and pricing analysis.

Confidence: 85%

Found by AutoSniper AI 🤖
```

## 🔄 Maintenance

### Regular Tasks

- Monitor API usage and costs
- Update car models based on market trends
- Review and adjust price thresholds
- Check system logs for errors

### Updates

- Keep dependencies updated
- Monitor for PakWheels structure changes
- Update AI prompts for better analysis
- Optimize scraping performance
