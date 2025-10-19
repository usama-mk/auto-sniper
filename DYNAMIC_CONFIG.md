# 🎛️ AutoSniper Dynamic Configuration

## ✅ NEW FEATURES IMPLEMENTED

The AutoSniper system now supports **dynamic configuration** through the web interface! Users can now customize all settings in real-time without restarting the application.

## 🎯 Dynamic Configuration Features

### 1. **💰 Price Threshold Percentage**

- **What it does**: Sets the minimum discount percentage to trigger alerts
- **Range**: 0% to 100%
- **Default**: 15%
- **Example**: Set to 20% to only get alerts for cars 20%+ below market value

### 2. **🚗 Monitored Car Models**

- **What it does**: Choose which car models to monitor
- **Format**: One model per line
- **Default**: Honda Civic, Toyota Corolla, Suzuki Alto, Honda City
- **Example**: Add BMW 3 Series, Mercedes C-Class, etc.

### 3. **⏰ Scraping Interval**

- **What it does**: How often to check for new listings
- **Range**: 1 to 60 minutes
- **Default**: 5 minutes
- **Example**: Set to 10 minutes for less frequent checks

## 🌐 Web Interface

### Configuration Modal

- Click **"⚙️ Configuration"** button on the main dashboard
- Real-time form with current values
- Input validation and error handling
- Save, Reset, and Cancel options

### Real-time Updates

- Changes take effect immediately
- No application restart required
- Configuration persists across restarts
- Live updates to dashboard display

## 🔧 API Endpoints

### Get Configuration

```bash
GET /api/config
```

Returns current configuration settings.

### Update Configuration

```bash
POST /api/config
Content-Type: application/json

{
  "price_threshold_percentage": 20,
  "monitored_models": ["Honda Civic", "BMW 3 Series"],
  "scraping_interval_minutes": 10
}
```

### Reset to Defaults

```bash
POST /api/config/reset
```

Resets all settings to default values.

## 📱 Usage Examples

### Example 1: High-End Car Monitoring

```json
{
  "price_threshold_percentage": 25,
  "monitored_models": [
    "BMW 3 Series",
    "Mercedes C-Class",
    "Audi A4",
    "Lexus IS"
  ],
  "scraping_interval_minutes": 3
}
```

### Example 2: Budget Car Monitoring

```json
{
  "price_threshold_percentage": 10,
  "monitored_models": [
    "Suzuki Alto",
    "Toyota Vitz",
    "Honda City",
    "Nissan Sunny"
  ],
  "scraping_interval_minutes": 15
}
```

### Example 3: Luxury Car Monitoring

```json
{
  "price_threshold_percentage": 30,
  "monitored_models": [
    "BMW 5 Series",
    "Mercedes E-Class",
    "Audi A6",
    "Lexus ES"
  ],
  "scraping_interval_minutes": 2
}
```

## 🎯 Benefits

### For Users

- **Customizable**: Set your own price thresholds and car preferences
- **Real-time**: Changes take effect immediately
- **User-friendly**: Simple web interface with validation
- **Persistent**: Settings saved across restarts

### For System

- **Flexible**: Adapt to different user needs
- **Scalable**: Easy to add new configuration options
- **Maintainable**: Centralized configuration management
- **Robust**: Input validation and error handling

## 🔄 Configuration Flow

1. **User opens web interface** → http://localhost:8000
2. **Clicks "⚙️ Configuration"** → Opens configuration modal
3. **Modifies settings** → Updates form fields
4. **Clicks "💾 Save Configuration"** → Sends API request
5. **System validates input** → Checks ranges and formats
6. **Updates configuration** → Saves to config.json
7. **Applies changes** → Updates environment variables
8. **Refreshes display** → Shows new values on dashboard

## 🛠️ Technical Implementation

### Configuration Manager

- **File**: `src/config_manager.py`
- **Storage**: JSON file (`config.json`)
- **Validation**: Input range and format checking
- **Persistence**: Automatic save/load functionality

### API Integration

- **Endpoints**: `/api/config` (GET/POST), `/api/config/reset` (POST)
- **Validation**: Server-side input validation
- **Error Handling**: Comprehensive error messages
- **Response Format**: JSON with success/error status

### Web Interface

- **Modal**: Responsive configuration dialog
- **Forms**: Input fields with validation
- **Real-time**: Live updates to dashboard
- **User Experience**: Intuitive interface with feedback

## 🎉 Success!

The AutoSniper system now supports **fully dynamic configuration**! Users can:

✅ **Set custom price thresholds** (0-100%)  
✅ **Choose monitored car models** (any car make/model)  
✅ **Adjust scraping intervals** (1-60 minutes)  
✅ **Save settings permanently** (persists across restarts)  
✅ **Reset to defaults** (one-click restore)  
✅ **Real-time updates** (no restart required)

The system is now **fully customizable** and **user-friendly**! 🚗🤖
