-- OutfitCast Database Schema
-- Execute this in Supabase SQL Editor

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- user_profiles table
CREATE TABLE IF NOT EXISTS user_profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    comfort_style_ratio FLOAT DEFAULT 0.5 CHECK (comfort_style_ratio >= 0 AND comfort_style_ratio <= 1),
    heat_tolerance INTEGER DEFAULT 5 CHECK (heat_tolerance >= 1 AND heat_tolerance <= 10),
    sweat_sensitivity INTEGER DEFAULT 5 CHECK (sweat_sensitivity >= 1 AND sweat_sensitivity <= 10),
    preferred_occasions TEXT[] DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- wardrobe_items table
CREATE TABLE IF NOT EXISTS wardrobe_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    category TEXT NOT NULL CHECK (category IN ('tops', 'bottoms', 'outerwear', 'footwear', 'accessories')),
    name TEXT NOT NULL,
    fabric TEXT,
    fit TEXT CHECK (fit IN ('loose', 'regular', 'fitted')),
    waterproof BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- outfit_recommendations table
CREATE TABLE IF NOT EXISTS outfit_recommendations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    weather_snapshot JSONB NOT NULL,
    outfit_data JSONB NOT NULL,
    comfort_score FLOAT CHECK (comfort_score >= 0 AND comfort_score <= 100),
    style_score FLOAT CHECK (style_score >= 0 AND style_score <= 100),
    weather_score FLOAT CHECK (weather_score >= 0 AND weather_score <= 100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- feedback table
CREATE TABLE IF NOT EXISTS feedback (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outfit_id UUID NOT NULL REFERENCES outfit_recommendations(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    rating INTEGER NOT NULL CHECK (rating IN (-1, 1)),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_wardrobe_user_id ON wardrobe_items(user_id);
CREATE INDEX IF NOT EXISTS idx_wardrobe_category ON wardrobe_items(category);
CREATE INDEX IF NOT EXISTS idx_recommendations_user_id ON outfit_recommendations(user_id);
CREATE INDEX IF NOT EXISTS idx_recommendations_created_at ON outfit_recommendations(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_feedback_outfit_id ON feedback(outfit_id);
CREATE INDEX IF NOT EXISTS idx_feedback_user_id ON feedback(user_id);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Add trigger to user_profiles
CREATE TRIGGER update_user_profiles_updated_at
    BEFORE UPDATE ON user_profiles
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

COMMENT ON TABLE user_profiles IS 'User preference profiles for outfit recommendations';
COMMENT ON TABLE wardrobe_items IS 'User wardrobe items for filtering recommendations';
COMMENT ON TABLE outfit_recommendations IS 'Generated outfit recommendations with scores';
COMMENT ON TABLE feedback IS 'User feedback on outfit recommendations';
