-- 002_seed_thakar_rasoi.sql: Seed Thakar Rasoi brand, catalog, context & 5 family members

INSERT OR IGNORE INTO brand_profiles (
    id, name, handle, tagline, phone_cta, location,
    delivery_zones_json, colors_json, logo_asset_id, updated_at
) VALUES (
    'brand-thakar-rasoi',
    'Thakar Rasoi',
    '@thakar_rasoi',
    'ghar se dil tak',
    '9265832715',
    'Ahmedabad, Gujarat',
    '["Iscon","Bopal","Thaltej","Vastrapur","Jodhpur","Shyamal","Navrangpura","Sindhu Bhavan","Bodakdev","Satellite"]',
    '{"bg_cream":"#FBF6EC","primary_green":"#1E4D2B","accent_terracotta":"#B84A2F","earth_brown":"#5C3D2E","gold":"#D4A037"}',
    NULL,
    '2027-01-01T00:00:00Z'
);

INSERT OR IGNORE INTO product_items (
    id, brand_id, name, category, description_en, description_gu, description_hi,
    price_label, selling_points_json, primary_asset_id, is_active, created_at, updated_at
) VALUES
(
    'prod-thali',
    'brand-thakar-rasoi',
    'Customizable Daily Thali',
    'Daily Thali',
    'Build your perfect homemade Gujarati & Kathiyawadi thali with monthly subscription discounts.',
    'ઘર જેવો શુદ્ધ ગુજરાતી અને કાઠિયાવાડી સ્વાદ — રોજ નવી થાળી.',
    'Ghar jaisa swaad, ab har din! Aapki pasand, aapki thali!',
    'Starting ₹69 | Regular ₹80 | Classic ₹110 | Premium ₹110 | Deluxe ₹150',
    '["Homemade Gujarati & Kathiyawadi taste","Monthly tiffin subscription discounts","Fresh daily menu across Ahmedabad"]',
    NULL, 1, '2027-01-01T00:00:00Z', '2027-01-01T00:00:00Z'
),
(
    'prod-bhakhri',
    'brand-thakar-rasoi',
    'Kathiyawadi Bhakhri',
    'Kathiyawadi Staples',
    'Crisp handmade Kathiyawadi Bhakhri served with Aachar / Aathela Marcha.',
    'દેશી કાઠિયાવાડી ભાખરી અને આથેલા મરચાનો અસલી સ્વાદ.',
    'Crispy homemade Kathiyawadi Bhakhri with spicy Aathela Marcha.',
    '₹20 (1 Bhakhri + Aachar / Aathela Marcha)',
    '["Special discounts on daily & bulk orders","Authentic Kathiyawadi crunch","Freshly prepared to order"]',
    NULL, 1, '2027-01-01T00:00:00Z', '2027-01-01T00:00:00Z'
),
(
    'prod-thepla',
    'brand-thakar-rasoi',
    'Kathiyawadi Thepla',
    'Kathiyawadi Staples',
    'Soft, flavorful homemade Methi & Masala Thepla with pure ingredients.',
    'શુદ્ધ ઘરે બનાવેલા કાઠિયાવાડી થેપલા — મુસાફરી અને રોજિંદા નાસ્તા માટે શ્રેષ્ઠ.',
    'Ghar ke bane narm aur swadisht Kathiyawadi Thepla.',
    '₹15 / piece | ₹500 / 1 kg',
    '["Pure ingredients, zero preservatives","Travel-friendly & tiffin favorite","Available per piece or 1 kg pack"]',
    NULL, 1, '2027-01-01T00:00:00Z', '2027-01-01T00:00:00Z'
),
(
    'prod-farsan',
    'brand-thakar-rasoi',
    'Pure Groundnut Oil Farsan',
    'Farsan',
    'Papdi Gathiya, Bhavnagri Gathiya, Champakali Gathiya, Tikha Gathiya & Sev in pure groundnut oil.',
    'શુદ્ધ મગફળીના તેલમાં બનાવેલ પાપડી ગાંઠિયા, ભાવનગરી ગાંઠિયા, ચંપાકલી, તીખા ગાંઠિયા અને સેવ.',
    'Shuddh moongfali ke tel mein bana taaza Gujarati Farsan.',
    '₹400 / kg',
    '["100% pure groundnut oil","5 classic Gujarati varieties","Fresh small-batch preparation"]',
    NULL, 1, '2027-01-01T00:00:00Z', '2027-01-01T00:00:00Z'
),
(
    'prod-chhas',
    'brand-thakar-rasoi',
    'Kathiyawadi Masala Chhas',
    'Beverages',
    'Refreshing spiced buttermilk served in traditional kulhad style.',
    'દેશી સ્વાદ, દેશી તાજગી — માટીના કુલડમાં કાઠિયાવાડી મસાલા છાશ.',
    'Desi Swad, Desi Tazaagi — thandi Kathiyawadi Masala Chhas.',
    '₹10',
    '["Desi Swad, Desi Tazaagi","Traditional cooling spices","Pocket-friendly ₹10 add-on"]',
    NULL, 1, '2027-01-01T00:00:00Z', '2027-01-01T00:00:00Z'
);

INSERT OR IGNORE INTO context_profiles (
    id, brand_id, title, profile_type, continuity_notes, reference_asset_id, created_at
) VALUES
(
    'ctx-home-kitchen',
    'brand-thakar-rasoi',
    'Warm Gujarati Home Kitchen',
    'scene',
    'Warm natural morning sunlight, clean brass/steel/earthenware utensils, wooden serving board, cream and earthy tones, authentic Indian home kitchen without clutter.',
    NULL,
    '2027-01-01T00:00:00Z'
),
(
    'ctx-family-chef',
    'brand-thakar-rasoi',
    'Thakar Rasoi Home Chef',
    'character',
    'Smiling Indian home chef in clean traditional cotton apron over warm cream/green attire, gentle natural hand gestures while plating or serving food.',
    NULL,
    '2027-01-01T00:00:00Z'
),
(
    'ctx-brand-visual',
    'brand-thakar-rasoi',
    'Thakar Rasoi Visual Style',
    'style',
    'Appetizing close-up food lighting, steam rising gently, natural textures, warm cream/forest-green/terracotta accents, crisp focus on dish.',
    NULL,
    '2027-01-01T00:00:00Z'
);

INSERT OR IGNORE INTO family_members (id, name, account_label, color_tag, is_active) VALUES
('member-1', 'Member 1', 'Google Flow #1', '#1E4D2B', 1),
('member-2', 'Member 2', 'Google Flow #2', '#B84A2F', 1),
('member-3', 'Member 3', 'Google Flow #3', '#5C3D2E', 1),
('member-4', 'Member 4', 'Google Flow #4', '#2563EB', 1),
('member-5', 'Member 5', 'Google Flow #5', '#9333EA', 1);
