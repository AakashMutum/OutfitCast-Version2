# OutfitCast

OutfitCast is a weather-aware personal dressing assistant that recommends outfits based on real-time weather conditions and your personal wardrobe.

## Prerequisites

- **Python 3.8+** (for Backend)
- **Node.js 16+** (for Frontend)
- **Supabase Account** (Database & Auth)

## Quick Start

### 1. Environment Setup (CRITICAL)

You need to configure the environment variables for both Backend and Frontend.

**Backend (.env)**
1. Navigate to `backend/`.
2. Copy `.env.example` to `.env`.
   ```bash
   cp backend/.env.example backend/.env
   # OR on Windows
   copy backend\.env.example backend\.env
   ```
3. Open `backend/.env` and fill in:
   - `SUPABASE_URL`: Your project URL.
   - `SUPABASE_SERVICE_ROLE_KEY`: Your **Service Role** key (Found in API Settings).
   - `OPEN_METEO_BASE_URL`: Already set (default is fine).

**Frontend (.env.local)**
1. Navigate to `frontend/`.
2. Copy `.env.local.example` to `.env.local`.
   ```bash
   cp frontend/.env.local.example frontend/.env.local
   # OR on Windows
   copy frontend\.env.local.example frontend\.env.local
   ```
3. Open `frontend/.env.local` and fill in:
   - `NEXT_PUBLIC_SUPABASE_URL`: Your project URL.
   - `NEXT_PUBLIC_SUPABASE_ANON_KEY`: Your **Anon/Public** key.

---

### 2. Run Backend

Current Directory: `backend/`

1. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   # Activate:
   # Windows: venv\Scripts\activate
   # Mac/Linux: source venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the server:
   ```bash
   uvicorn main:app --reload
   ```
   > Server running at: `http://localhost:8000`  
   > Docs: `http://localhost:8000/docs`

---

### 3. Run Frontend

Current Directory: `frontend/`

1. Install dependencies:
   ```bash
   npm install
   ```
2. Start the development server:
   ```bash
   npm run dev
   ```
   > App running at: `http://localhost:3000`

---

## Verifying It Works

1. Open `http://localhost:3000`.
2. Click **Sign Up** to create an account (uses Supabase Auth).
3. Once logged in, you will see the **Dashboard**.
4. The dashboard will automatically fetch "San Francisco" weather and generate an outfit recommendation.
5. Try changing the `Preferences` in the Insights panel or `Dashboard` code to test different scenarios.

## Troubleshooting

- **Supabase Connectivity**: Ensure your keys are correct. If RLS policies block access, check `database/rls_policies.sql`.
- **Weather Data**: If weather shows 0 values, check `OPEN_METEO_BASE_URL` or internet connection.
