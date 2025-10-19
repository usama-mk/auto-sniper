-- AutoSniper Database Schema for Supabase
-- Run these SQL commands in your Supabase SQL editor

-- Create car_listings table
CREATE TABLE IF NOT EXISTS car_listings (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    title TEXT NOT NULL,
    make TEXT NOT NULL,
    model TEXT NOT NULL,
    year INTEGER NOT NULL,
    price DECIMAL(15,2) NOT NULL,
    mileage INTEGER,
    condition TEXT DEFAULT 'used' CHECK (condition IN ('used', 'new', 'refurbished')),
    location TEXT NOT NULL,
    url TEXT UNIQUE NOT NULL,
    image_url TEXT,
    description TEXT,
    phone_number TEXT,
    posted_date TIMESTAMP WITH TIME ZONE,
    is_scam BOOLEAN DEFAULT FALSE,
    market_price DECIMAL(15,2),
    price_difference_percentage DECIMAL(5,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create price_baselines table
CREATE TABLE IF NOT EXISTS price_baselines (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    make TEXT NOT NULL,
    model TEXT NOT NULL,
    year INTEGER NOT NULL,
    average_price DECIMAL(15,2) NOT NULL,
    min_price DECIMAL(15,2) NOT NULL,
    max_price DECIMAL(15,2) NOT NULL,
    sample_size INTEGER NOT NULL,
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(make, model, year)
);

-- Create alerts table
CREATE TABLE IF NOT EXISTS alerts (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    listing_id UUID REFERENCES car_listings(id) ON DELETE CASCADE,
    message TEXT NOT NULL,
    sent_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    whatsapp_sent BOOLEAN DEFAULT FALSE
);

-- Create scraping_sessions table
CREATE TABLE IF NOT EXISTS scraping_sessions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    ended_at TIMESTAMP WITH TIME ZONE,
    listings_found INTEGER DEFAULT 0,
    alerts_sent INTEGER DEFAULT 0,
    errors TEXT[]
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_car_listings_make_model_year ON car_listings(make, model, year);
CREATE INDEX IF NOT EXISTS idx_car_listings_created_at ON car_listings(created_at);
CREATE INDEX IF NOT EXISTS idx_car_listings_price ON car_listings(price);
CREATE INDEX IF NOT EXISTS idx_car_listings_url ON car_listings(url);
CREATE INDEX IF NOT EXISTS idx_price_baselines_make_model_year ON price_baselines(make, model, year);
CREATE INDEX IF NOT EXISTS idx_alerts_sent_at ON alerts(sent_at);
CREATE INDEX IF NOT EXISTS idx_scraping_sessions_started_at ON scraping_sessions(started_at);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger for car_listings table
CREATE TRIGGER update_car_listings_updated_at 
    BEFORE UPDATE ON car_listings 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Create views for analytics
CREATE OR REPLACE VIEW daily_stats AS
SELECT 
    DATE(created_at) as date,
    COUNT(*) as total_listings,
    COUNT(CASE WHEN price_difference_percentage >= 15 THEN 1 END) as good_deals,
    AVG(price) as avg_price,
    MIN(price) as min_price,
    MAX(price) as max_price
FROM car_listings
GROUP BY DATE(created_at)
ORDER BY date DESC;

CREATE OR REPLACE VIEW model_stats AS
SELECT 
    make,
    model,
    year,
    COUNT(*) as listing_count,
    AVG(price) as avg_price,
    MIN(price) as min_price,
    MAX(price) as max_price,
    AVG(price_difference_percentage) as avg_discount
FROM car_listings
WHERE created_at >= NOW() - INTERVAL '30 days'
GROUP BY make, model, year
ORDER BY listing_count DESC;

-- Enable Row Level Security (RLS) if needed
-- ALTER TABLE car_listings ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE price_baselines ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE alerts ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE scraping_sessions ENABLE ROW LEVEL SECURITY;

-- Create policies (uncomment if using RLS)
-- CREATE POLICY "Allow all operations" ON car_listings FOR ALL USING (true);
-- CREATE POLICY "Allow all operations" ON price_baselines FOR ALL USING (true);
-- CREATE POLICY "Allow all operations" ON alerts FOR ALL USING (true);
-- CREATE POLICY "Allow all operations" ON scraping_sessions FOR ALL USING (true);
