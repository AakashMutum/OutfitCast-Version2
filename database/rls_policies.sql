-- OutfitCast Row Level Security Policies
-- Execute this in Supabase SQL Editor AFTER schema.sql

-- Enable RLS on all tables
ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE wardrobe_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE outfit_recommendations ENABLE ROW LEVEL SECURITY;
ALTER TABLE feedback ENABLE ROW LEVEL SECURITY;

-- user_profiles policies
CREATE POLICY "Users can view their own profile"
    ON user_profiles FOR SELECT
    USING (auth.uid() = id);

CREATE POLICY "Users can insert their own profile"
    ON user_profiles FOR INSERT
    WITH CHECK (auth.uid() = id);

CREATE POLICY "Users can update their own profile"
    ON user_profiles FOR UPDATE
    USING (auth.uid() = id)
    WITH CHECK (auth.uid() = id);

CREATE POLICY "Users can delete their own profile"
    ON user_profiles FOR DELETE
    USING (auth.uid() = id);

-- wardrobe_items policies
CREATE POLICY "Users can view their own wardrobe items"
    ON wardrobe_items FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert their own wardrobe items"
    ON wardrobe_items FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update their own wardrobe items"
    ON wardrobe_items FOR UPDATE
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can delete their own wardrobe items"
    ON wardrobe_items FOR DELETE
    USING (auth.uid() = user_id);

-- outfit_recommendations policies
CREATE POLICY "Users can view their own recommendations"
    ON outfit_recommendations FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert their own recommendations"
    ON outfit_recommendations FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can delete their own recommendations"
    ON outfit_recommendations FOR DELETE
    USING (auth.uid() = user_id);

-- feedback policies
CREATE POLICY "Users can view their own feedback"
    ON feedback FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert their own feedback"
    ON feedback FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update their own feedback"
    ON feedback FOR UPDATE
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can delete their own feedback"
    ON feedback FOR DELETE
    USING (auth.uid() = user_id);

-- Note: Backend service role bypasses RLS automatically
COMMENT ON TABLE user_profiles IS 'RLS enabled: users can only access their own data';
COMMENT ON TABLE wardrobe_items IS 'RLS enabled: users can only access their own data';
COMMENT ON TABLE outfit_recommendations IS 'RLS enabled: users can only access their own data';
COMMENT ON TABLE feedback IS 'RLS enabled: users can only access their own data';
