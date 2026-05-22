![Django REST Framework](https://img.shields.io/badge/Django_REST_Framework-A30000?style=for-the-badge&logo=django&logoColor=white)
![Celery](https://img.shields.io/badge/Celery-37814A?style=for-the-badge&logo=celery&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white)
![Gemma 2B](https://img.shields.io/badge/Gemma_2B-4285F4?style=for-the-badge&logo=google&logoColor=white)

# Django Backend Project with AI Moderation

A Django backend API featuring comprehensive authentication, recipe management, and local AI integration for content generation and moderation.

---

## Features
🔐 Complete Authentication System
  - Custom user model with email verification
  - JWT tokens stored in HttpOnly cookies
  - Smart cooldown system for email resends (1min → 5min → 15min)
  - Async email processing with Celery
  - Admin-only user management endpoints

🍳 Recipes API
  - Browse recipes with pagination
  - Advanced filtering with 17+ filter options
  - Full CRUD operations with proper permissions
  - Rating system, comments, and likes functionality

🤖 Local AI Integration
  - AI recipe generator using Ollama
  - AI-powered comment moderation with Gemma 2B
  - Asynchronous content safety checks
  - Soft deletion for toxic and hate content with user notifications

🛡️ Security Features
  - HttpOnly cookies for token storage
  - Rate limiting on sensitive endpoints
  - Email verification before activation
  - Soft deletion patterns for content moderation

---

## Tech Stack
  - Backend Framework: Django + Django REST Framework
  - Task Queue: Celery
  - Message Broker & Cashing: Redis
  - Database: postgreSQL
  - AI/ML: Ollama + Gemma:2B (local deployment)

## Key Implementation Details

### Authentication Flow
1. User registers → is_active = False
2. Verification email sent via Celery
3. User clicks link → account activated
4. Login sets JWT tokens in HttpOnly cookies
5. Rate limiting on email resends using Redis


### Smart Cooldown System
1. First email resend: 1 minute wait
2. Second resend: 5 minutes wait
3. Third+ resend: 15 minutes wait
4. Implemented using Redis cache with TTL

### AI Comment Moderation
1. User posts comment → saved to database
2. Celery task triggers AI moderation
3. Gemma 2B analyzes comment locally
4. If toxic → soft delete (is_hidden = True)
5. User notified via email

### AI Recipe Generation Flow
1. User provides ingredients, tools, meal type, max time, difficulty, and mode (Strict/Gourmet)
2. Request triggers Celery task generate_recipe_task(data)
3. Task constructs structured prompt with strict JSON format requirements
4. Ollama chat with Gemma 2B processes prompt with format="json" parameter
5. AI returns response → task attempts to parse JSON
6. If JSON valid: returns structured recipe data with name, instructions, macros, ingredients
7. If JSON invalid: returns error object {"error": "AI did not return valid JSON"}
8. Mode enforcement:
   - Strict mode: AI must use ONLY listed ingredients, no additions
   - Gourmet mode: AI uses best combination of listed ingredients, no additions
9. Response returned to client for display or saving

## Getting Started


### Installation


1. **Clone the repository**
     ```
     git clone https://github.com/Senuoy-16/recipes-api.git
     cd recipes-api/src
     ```

2. **Create and activate a virtual environment**
    ```
    python -m venv env
    env\Scripts\activate      # Windows
    source env/bin/activate
    ```


3. **Install dependencies**
    ```
    pip install -r requirements.txt
    ```

4. **Create .env file**
   ```
   DJANGO_SECRET_KEY="django-secret-key"
   
   EMAIL_HOST="smtp.gmail.com"
   EMAIL_HOST_USER="your_email"
   EMAIL_HOST_PASSWORD="your password app"
   EMAIL_PORT=port
   EMAIL_USE_TLS=True
   DEFAULT_FROM_EMAIL = "your email"
   
   DB_NAME="db_nmae"
   DB_USER="db_user"
   DB_PASSWORD="password"
   DB_HOST="host"
   DB_PORT=port
   ```

5. **Setup Ollama**

   ```
    # Install Ollama from https://ollama.ai
    # Pull the Gemma model
    ollama pull gemma:2b
    
    # Start Ollama service
    ollama serve
   ```

6. **Setup Redis**
  ```
   redis-server
  ```


7. **Running Celery**

    Start Celery worker
        ```
        celery -A src worker --loglevel=info --pool=solo
        ```
    Make sure redis is running before starting Celery.

8. **run the migration**
    ```
    bash
    python manage.py makemigrations
    python manage.py migrate
    ```

9. **run the sever**
     ```
     python manage.py runserver
     ```

10. **License**

    MIT License © 2025 Senuoy

