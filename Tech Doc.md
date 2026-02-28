# **🧱 OutfitCast --- Technical Stack & System Specification**

**Purpose:** Authoritative implementation guide for an AI agent\
**Constraints:**

-   Production-ready

-   100% free tools/APIs

-   No paid tiers, no trials, no credits

-   Scalable and maintainable

-   Correct architecture only

## **1. System Architecture Overview**

### **Architecture Pattern**

**Client--Server Architecture with API backend**

Frontend (Next.js)

\|

\| HTTPS (REST)

\|

Backend API (FastAPI)

\|

\|

Supabase (PostgreSQL + Auth)

\|

External APIs (Open-Meteo)

### **Explicit Rules**

-   Business logic MUST NOT live in frontend

-   Recommendation logic MUST live in backend

-   Database access MUST go through backend or Supabase SDK

-   Weather data MUST come from Open-Meteo only

-   All persistence MUST be handled by Supabase

## **2. Frontend Stack (Client)**

### **2.1 Framework**

**Next.js (React)\
** Version: Latest stable

#### **Why**

-   Server-side rendering

-   SEO ready

-   PWA capable

-   Free deployment

#### **Mandatory Usage Rules**

-   Use **App Router\
    > **

-   Use **functional components\
    > **

-   Use **TypeScript** (mandatory)

### **2.2 Styling**

**Tailwind CSS**

#### **Rules**

-   No inline styles

-   No CSS frameworks other than Tailwind

-   Dark mode via Tailwind theme toggle

-   Mobile-first responsive design

### **2.3 UI Libraries**

  -----------------------------------------------------------------------
  **Purpose**              **Tool**
  ------------------------ ----------------------------------------------
  Components               Headless UI

  Icons                    HeroIcons

  Animations               Framer Motion (optional)
  -----------------------------------------------------------------------

### **2.4 Frontend Responsibilities**

The frontend MUST:

-   Handle user interaction

-   Display weather summaries

-   Display outfit cards

-   Manage auth state

-   Send requests to backend API

-   NEVER compute outfit logic

## **3. Backend Stack (API Layer)**

### **3.1 Framework**

**FastAPI (Python)**

#### **Mandatory**

-   Async endpoints

-   Pydantic models

-   OpenAPI auto-docs enabled

### **3.2 Backend Responsibilities**

The backend MUST:

-   Fetch weather data

-   Process recommendation logic

-   Apply personalization rules

-   Read/write Supabase data

-   Return clean JSON responses

### **3.3 Backend Folder Structure**

backend/

├── main.py

├── api/

│ ├── weather.py

│ ├── recommendations.py

│ ├── feedback.py

│ └── users.py

├── core/

│ ├── config.py

│ ├── security.py

├── logic/

│ ├── weather_engine.py

│ ├── outfit_rules.py

│ ├── scoring.py

│ └── explanation_engine.py

├── db/

│ ├── supabase.py

│ └── models.py

## **4. Database Stack (Supabase)**

### **4.1 Database**

**Supabase PostgreSQL**

#### **Why**

-   Free tier

-   Managed Postgres

-   Row Level Security

-   Built-in Auth

-   REST & GraphQL APIs

### **4.2 Authentication**

**Supabase Auth**

#### **Allowed Auth Methods**

-   Email + password

-   Magic link

-   OAuth (Google, GitHub)

#### **Rules**

-   Auth handled ONLY by Supabase

-   Frontend uses Supabase client

-   Backend validates JWT tokens

### **4.3 Database Schema (MANDATORY)**

#### **users (auto-managed by Supabase)**

auth.users

#### **user_profiles**

id UUID PRIMARY KEY REFERENCES auth.users(id)

comfort_style_ratio FLOAT DEFAULT 0.5

heat_tolerance INTEGER DEFAULT 5

sweat_sensitivity INTEGER DEFAULT 5

preferred_occasions TEXT\[\]

created_at TIMESTAMP

#### **wardrobe_items**

id UUID PRIMARY KEY

user_id UUID REFERENCES auth.users(id)

category TEXT

fabric TEXT

fit TEXT

waterproof BOOLEAN

created_at TIMESTAMP

#### **outfit_recommendations**

id UUID PRIMARY KEY

user_id UUID REFERENCES auth.users(id)

weather_snapshot JSONB

outfit_data JSONB

comfort_score FLOAT

style_score FLOAT

weather_score FLOAT

created_at TIMESTAMP

#### **feedback**

id UUID PRIMARY KEY

outfit_id UUID REFERENCES outfit_recommendations(id)

user_id UUID REFERENCES auth.users(id)

rating INTEGER

created_at TIMESTAMP

### **4.4 Security**

-   Enable Row Level Security on ALL tables

-   Policies:

    -   Users can read/write only their own data

    -   Backend service role bypasses RLS

## **5. Weather Data Stack**

### **5.1 Weather API**

**Open-Meteo API**

#### **Why**

-   Free forever

-   No API key

-   Accurate hourly forecasts

#### **Used Endpoints**

-   Current weather

-   Hourly forecast

-   Apparent temperature

-   Humidity

-   Wind speed

-   Rain probability

### **5.2 Weather Engine Rules**

-   Always compute "feels-like" temperature

-   Normalize weather values

-   Convert raw values to context flags:

    -   hot

    -   humid

    -   rainy

    -   windy

## **6. Recommendation Engine (Core Logic)**

### **6.1 Type**

**Rule-based engine with weighted scoring**

NO machine learning initially.

### **6.2 Inputs**

-   Weather context

-   Time of day

-   User preferences

-   Wardrobe items

### **6.3 Outputs**

-   Primary outfit

-   Alternate outfits

-   Scores

-   Explanation text

### **6.4 Scoring System**

Each outfit MUST have:

-   Comfort score

-   Style score

-   Weather suitability score

Final score = weighted sum based on user preference

## **7. Learning & Feedback (Free)**

### **7.1 Feedback Collection**

-   Like (+1)

-   Dislike (-1)

Stored in feedback table.

### **7.2 Learning Logic**

-   Adjust weights locally

-   No external ML services

-   Optional Scikit-learn later

## **8. Notifications (Optional, Free)**

### **Email**

-   EmailJS OR Supabase Edge Functions

### **Push**

-   Native Web Push API

## **9. Deployment Stack (Free Only)**

### **Frontend**

**Vercel**

-   Free tier

-   Auto CI/CD

### **Backend**

**Render**

-   Free web service

-   FastAPI supported

### **Database**

**Supabase**

-   Free tier

## **10. Environment Variables (MANDATORY)**

Frontend:

NEXT_PUBLIC_SUPABASE_URL

NEXT_PUBLIC_SUPABASE_ANON_KEY

Backend:

SUPABASE_URL

SUPABASE_SERVICE_ROLE_KEY

OPEN_METEO_BASE_URL

## **11. Explicitly Forbidden Tools (DO NOT USE)**

-   Firebase

-   Auth0

-   Paid weather APIs

-   OpenAI API (optional only for explanations)

-   AWS services

-   Proprietary ML platforms

## **12. Testing Stack**

  -----------------------------------------------------------------------
  **Layer**                        **Tool**
  -------------------------------- --------------------------------------
  Backend                          PyTest

  API                              Postman

  Frontend                         Playwright

  Load                             Locust
  -----------------------------------------------------------------------

## **13. Non-Functional Requirements**

-   API response \< 300ms

-   Stateless backend

-   Horizontal scalability

-   Graceful API failures

-   Clear error messages

## **14. Summary for AI Agent**

**You are building:**

-   Next.js frontend

-   FastAPI backend

-   Supabase database + auth

-   Open-Meteo weather integration

-   Rule-based outfit recommender

**You are NOT building:**

-   Paid services

-   ML models initially

-   E-commerce

-   Social features
