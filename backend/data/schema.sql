-- Super Vedic Astrology - PostgreSQL Schema
-- Migrated from SQLite to PostgreSQL

-- Users table (Firebase Auth integration)
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    firebase_uid VARCHAR(128) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE,
    display_name VARCHAR(255),
    photo_url TEXT,
    role VARCHAR(50) DEFAULT 'customer', -- customer, expert, admin, master_admin
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Birth profiles
CREATE TABLE IF NOT EXISTS birth_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id UUID REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    birth_date DATE NOT NULL,
    birth_time TIME NOT NULL,
    birth_location VARCHAR(255),
    latitude DECIMAL(10, 7) NOT NULL,
    longitude DECIMAL(10, 7) NOT NULL,
    tz_offset DECIMAL(4, 1) DEFAULT -3.0,
    notes TEXT,
    is_primary BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Chart calculations cache
CREATE TABLE IF NOT EXISTS chart_calculations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID REFERENCES birth_profiles(id) ON DELETE CASCADE,
    calculation_type VARCHAR(50) NOT NULL, -- 'd1', 'd9', 'd10', 'transit', etc.
    ayanamsa DECIMAL(10, 7),
    ascendant_data JSONB NOT NULL,
    planets_data JSONB NOT NULL,
    house_cusps JSONB,
    calculated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Dasha periods
CREATE TABLE IF NOT EXISTS dasha_periods (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID REFERENCES birth_profiles(id) ON DELETE CASCADE,
    dasha_type VARCHAR(50) NOT NULL, -- 'vimshottari', 'chara', etc.
    mahadasha_lord VARCHAR(50) NOT NULL,
    antardasha_lord VARCHAR(50),
    pratyantardasha_lord VARCHAR(50),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    is_current BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Yoga detections
CREATE TABLE IF NOT EXISTS yoga_detections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID REFERENCES birth_profiles(id) ON DELETE CASCADE,
    yoga_name VARCHAR(255) NOT NULL,
    yoga_type VARCHAR(100), -- 'raja', 'dhana', 'yogakaraka', etc.
    planets_involved JSONB,
    houses_involved JSONB,
    strength DECIMAL(3, 2), -- 0.00 to 1.00
    interpretation TEXT,
    detected_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Dosha detections
CREATE TABLE IF NOT EXISTS dosha_detections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID REFERENCES birth_profiles(id) ON DELETE CASCADE,
    dosha_name VARCHAR(255) NOT NULL,
    severity VARCHAR(50), -- 'mild', 'moderate', 'severe'
    planets_involved JSONB,
    remedies TEXT,
    detected_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- AI readings
CREATE TABLE IF NOT EXISTS readings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID REFERENCES birth_profiles(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    reading_type VARCHAR(50) NOT NULL, -- 'life_map', 'career', 'health', etc.
    status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'generating', 'complete', 'failed'
    chart_snapshot JSONB NOT NULL,
    reading_content JSONB,
    reading_markdown TEXT,
    agent_dialogue JSONB, -- Multi-agent conversation history
    model_used VARCHAR(100),
    tokens_used INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE
);

-- Follow-up questions
CREATE TABLE IF NOT EXISTS followup_questions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    reading_id UUID REFERENCES readings(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    question TEXT NOT NULL,
    answer TEXT,
    agent_used VARCHAR(100),
    tokens_used INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    answered_at TIMESTAMP WITH TIME ZONE
);

-- Orders (for paid readings)
CREATE TABLE IF NOT EXISTS orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    reading_id UUID REFERENCES readings(id),
    product_code VARCHAR(100) NOT NULL, -- 'life_map', 'career', etc.
    amount INTEGER NOT NULL, -- in cents
    currency VARCHAR(3) DEFAULT 'BRL',
    status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'paid', 'generating', 'complete', 'failed'
    stripe_session_id VARCHAR(255),
    stripe_payment_intent VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    paid_at TIMESTAMP WITH TIME ZONE
);

-- Reading products
CREATE TABLE IF NOT EXISTS reading_products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(100) UNIQUE NOT NULL,
    name_en VARCHAR(255) NOT NULL,
    name_pt VARCHAR(255) NOT NULL,
    description_en TEXT,
    description_pt TEXT,
    price_cents INTEGER NOT NULL,
    currency VARCHAR(3) DEFAULT 'BRL',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Agent conversation logs (for learning)
CREATE TABLE IF NOT EXISTS agent_conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    reading_id UUID REFERENCES readings(id) ON DELETE CASCADE,
    round_number INTEGER NOT NULL, -- 1, 2, 3, 4
    agent_name VARCHAR(100) NOT NULL,
    agent_role VARCHAR(100),
    input_data JSONB,
    output_data JSONB,
    tokens_used INTEGER,
    model_used VARCHAR(100),
    duration_ms INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- User feedback (for learning system)
CREATE TABLE IF NOT EXISTS reading_feedback (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    reading_id UUID REFERENCES readings(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    feedback_text TEXT,
    specific_section VARCHAR(100), -- which section feedback is about
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX idx_birth_profiles_owner ON birth_profiles(owner_id);
CREATE INDEX idx_chart_calculations_profile ON chart_calculations(profile_id);
CREATE INDEX idx_readings_user ON readings(user_id);
CREATE INDEX idx_readings_profile ON readings(profile_id);
CREATE INDEX idx_orders_user ON orders(user_id);
CREATE INDEX idx_followup_reading ON followup_questions(reading_id);
CREATE INDEX idx_agent_conversations_reading ON agent_conversations(reading_id);

-- Seed data: Reading products
INSERT INTO reading_products (code, name_en, name_pt, description_en, description_pt, price_cents, currency) VALUES
('life_map', 'Life Map Reading', 'Mapa de Vida Védico', 'Complete life analysis with timing and predictions', 'Análise completa da vida com previsões e timing', 9999, 'BRL'),
('career', 'Career Analysis', 'Análise de Carreira', 'Deep dive into professional life and purpose', 'Análise profunda da vida profissional e propósito', 7999, 'BRL'),
('relationship', 'Relationship Analysis', 'Análise de Relacionamento', 'Compatibility and partnership insights', 'Insights sobre compatibilidade e parcerias', 7999, 'BRL'),
('health', 'Health Analysis', 'Análise de Saúde', 'Constitution and health timing', 'Constituição e timing de saúde', 5999, 'BRL')
ON CONFLICT (code) DO NOTHING;
