# AI Chatbot with RAG, Django & JWT Authentication

This project is a **Retrieval-Augmented Generation (RAG) based chatbot** built with **Django REST Framework**.  
It integrates **OpenAI GPT models** with a **vector database** to provide contextual, accurate responses.  
The system includes **JWT authentication**, **chat history management**, and **background tasks** for cleanup.  

---

## Project Overview

### Description
The chatbot allows registered users to interact with an AI assistant that uses both **pre-trained language models** and **document retrieval** for more reliable answers.  
It stores user chat history, supports multiple sessions, and includes background tasks for automatic cleanup of old records.

### Features
- **User Authentication**
  - JWT-based login, registration, and token refresh
  - Secure password hashing with bcrypt
- **Chatbot (RAG Pipeline)**
  - Converts user query into embeddings
  - Retrieves relevant documents from vector DB 
  - Augments query with retrieved docs before sending to GPT-3
  - Stores complete chat history by session
- **Database**
  - PostgreSQL for user, session, and message management
- **Background Tasks**
  - Automated cleanup of chat history older than 30 days
- **Testing**
  - Unit tests for authentication and chatbot flow
  - Integration and load testing

---

## Technologies Used

- **Frameworks & Libraries**
  - Django 4.x
  - Django REST Framework
  - djangorestframework-simplejwt (JWT Authentication)
  - Celery + Redis (background tasks)
  - bcrypt / argon2 (password hashing)

- **AI & Retrieval**
  - OpenAI GPT-3 
  - FAISS 
  - SentenceTransformers

- **Database**
  - SQLite ( By default DB )
  - PostPostgreSQL ( I prefer it when we deploy )


- **Deployment & Tools**
  - Git & GitHub
  - dotenv for environment variables

---

## API Endpoints

| Method | Endpoint                | Description                       |
|--------|------------------------|-----------------------------------|
| POST   | /api/auth/register         | create account, triggers verification email |
| POST   | /api/auth/token/         | get JWT (SimpleJWT TokenObtainPair) |
| POST   | /api/auth/token/refresh/             |refresh JWT |
| GET    | /api/chats/            | list chat sessions (latest first) |
| POST    | /api/chats/ | create a new chat session {title?} |
| GET     | /api/chats/{id}/messages/ | list messages for a session |
| POST     | /api/chats/{id}/messages/  | send a user message, returns bot response |


## API Endpoints Postman Success Screenshot

- <img src="./static/signup.png" alt="Signup" width="400">
- <img src="./static/create_token.png" alt="Create token" width="400">
- <img src="./static/create_chat.png" alt="Create chat.png" width="400">
- <img src="./static/chat_history.png" alt="Chat history.png" width="400">


## Setup Instructions

1. **Clone the repository**
    ```bash
    git clone https://github.com/thezahidul/aichatbot.git
    cd aichatbot
    ```

2. **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    # On Windows
    venv\Scripts\activate
    # On macOS/Linux
    source venv/bin/activate
    ```

3. **Install dependencies**
    ```bash
    pip install -r requirements.txt
    ```


4. **Create a superuser (As admin login -Optional)**
    ```bash
    python manage.py createsuperuser
    ```


5. **Create a superuser (As admin login -Optional)**
Create .env file:
    ```bash
    SECRET_KEY=your_secret_key
    DEBUG=True
    OPENAI_API_KEY=your_openai_api_key

    ```



5. **Apply migrations**
    ```bash
    python manage.py migrate
    ```

6. **Run the server**
    ```bash
    python manage.py runserver
    ```

7. **Access the project:**
    Open your browser and go to `http://127.0.0.1:8000/`<br>

---

## Require Question Answer
### RAG Pipeline
I used embeddings with a vector DB to retrieve relevant documents, then passed them into GPT-3 for grounded responses. Retrieval ensures accuracy and reduces hallucination.

### Database & Models
PostgreSQL with normalized models: **User**, **ChatSession**, **Message**. This keeps history organized and scalable.

### Authentication (JWT)
JWT for login, with access + refresh tokens. Passwords hashed with **bcrypt**, tokens secured with expiry, rotation, and **HTTP-only cookies**.

### Response Generation
Retrieved docs are injected into the GPT-3 prompt, and the model generates context-aware answers, stored in DB.

### Background Tasks
Used **Celery/Redis** to clean old chat history daily, keeping DB light.

### Testing
- Unit tests for auth  
- Integration tests for chat flow  
- Load tests for performance  
- Security checks for token tampering  

### External Services
Integrated **GPT-3 API**, **PostgreSQL**, and a vector DB (**FAISS/Pinecone**). Configured with **Docker** and **env vars**.

### Future Expansion
- Real-time knowledge updates  
- Multi-user sessions with **WebSockets**  
- Live data integrations  
