# AI-Powered PDF Chatbot Using LangGraph and RAG

## 📌 Project Overview

This project focuses on building an AI-powered conversational chatbot using LangGraph, LangChain, and Retrieval-Augmented Generation (RAG).

The primary objective is to provide users with an intelligent chatbot capable of answering general questions, retrieving information from uploaded PDF documents, performing calculations, searching the web, and fetching stock market prices.

The application uses a graph-based workflow to manage conversations, execute tools dynamically, and maintain conversation history across multiple chat sessions.

---

## ⚙️ Key Features

- **PDF-Based Question Answering:** Upload PDF documents and ask questions based on their content using RAG.
- **Conversational Memory:** Maintain conversation history across multiple chat sessions using LangGraph checkpointing.
- **Web Search:** Retrieve relevant information from the internet using DuckDuckGo Search.
- **Calculator Tool:** Perform basic arithmetic operations through LLM tool calling.
- **Stock Price Retrieval:** Fetch stock market information using the Alpha Vantage API.
- **Multiple Chat Sessions:** Create new conversations and revisit previous chat histories.
- **Streaming Responses:** Display AI-generated responses incrementally using Streamlit.
- **Persistent Storage:** Store conversation checkpoints using SQLite, with optional Turso database support.

---

## 🛠️ Technologies Used

- Python
- LangChain
- LangGraph
- OpenRouter API
- OpenAI-compatible LLMs
- OpenAI Embeddings
- FAISS
- Streamlit
- SQLite3
- Turso (libSQL)
- AioSQLite
- PyPDF
- DuckDuckGo Search
- Alpha Vantage API
- Python-dotenv

---

## 🔍 Project Workflow

1. User Interaction Through Streamlit
2. Chat Session and Thread Initialization
3. User Query Processing
4. LangGraph State Management
5. LLM Response Generation
6. Dynamic Tool Selection Through Tool Calling
7. Tool Execution (RAG, Web Search, Calculator, Stock Price)
8. Tool Response Processing
9. Context-Aware Response Generation
10. Streaming AI Responses to the Frontend
11. Conversation Checkpointing and Persistence

---

## 🧠 Retrieval-Augmented Generation (RAG)

The project implements a PDF-based RAG pipeline to enable document-specific question answering.

### RAG Workflow:

1. PDF Upload
2. PDF Text Extraction using PyPDFLoader
3. Text Splitting using RecursiveCharacterTextSplitter
4. Text Chunking (1000 characters with 200 overlap)
5. Embedding Generation using OpenAI-compatible Embeddings
6. Vector Store Creation using FAISS
7. Similarity-Based Retrieval (Top 4 Chunks)
8. Retrieved Context Passed to the LLM
9. Context-Aware Answer Generation

The FAISS retriever and document metadata are maintained separately for individual chat threads during application runtime.

---

## 🤖 LangGraph Architecture

LangGraph is used to build and manage the chatbot's execution workflow.

### Graph Components:

- **Chat Node:** Processes user messages and generates responses or tool calls.
- **Tool Node:** Executes the selected tools.
- **Conditional Edges:** Determine whether the LLM should respond directly or execute a tool.
- **State Management:** Maintains conversation messages using LangGraph's message state.
- **Checkpointer:** Persists conversation states using SQLite-based checkpointing.

### Available Tools:

- **RAG Tool:** Retrieves relevant information from uploaded PDF documents.
- **DuckDuckGo Search:** Performs web searches.
- **Calculator:** Performs addition, subtraction, multiplication, and division.
- **Stock Price Tool:** Retrieves stock market information using Alpha Vantage.

---

## 💾 Database and Conversation Management

The project uses SQLite and LangGraph checkpointing to maintain persistent conversation history.

### Database Features:

- Stores conversation states and message history.
- Maintains separate conversations using unique Thread IDs.
- Allows users to retrieve previous conversations.
- Supports persistent storage through SQLite.
- Provides optional remote database connectivity using Turso (libSQL).

The database configuration is handled separately through `db_config.py`, supporting both local SQLite and remote Turso connections.

---

## 📈 Streaming and Frontend

Streamlit is used to develop the chatbot's interactive frontend.

### Frontend Features:

- Chat-based user interface.
- PDF upload functionality.
- Sidebar for managing conversations.
- New Chat functionality.
- Previous conversation retrieval.
- Real-time incremental AI response rendering.
- Tool execution status indicators.
- Document indexing information.

---

## 🔧 LLM and Embedding Configuration

The project uses OpenRouter as the API provider for accessing LLM and embedding models.

- **LLM:** OpenAI GPT-4o-mini (default configured model).
- **Embedding Model:** OpenAI text-embedding-3-small (default configured model).
- **API Integration:** LangChain OpenAI-compatible interfaces.
- **Configuration:** Environment variables managed using Python-dotenv.

The model configuration can be changed through environment variables without modifying the main chatbot workflow.

---

## 📁 Project Structure

```text
LangGraph-ChatBot/
│
├── streamlit_rag_frontend.py
│
├── langraph_rag_backend.py
│
├── db_config.py
│
├── openrouter_config.py
│
├── chatbot.db
│
├── requirements.txt
│
├── .env
│
└── README.md
```

---

## 🚀 Installation and Execution

### 1. Clone the Repository

```bash
git clone <repository-url>
cd LangGraph-ChatBot
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Environment

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file and configure the following:

```env
OPENROUTER_API_KEY=your_api_key
OPENROUTER_MODEL=openai/gpt-4o-mini
OPENROUTER_EMBEDDING_MODEL=openai/text-embedding-3-small

# Optional: Turso Database
TURSO_DATABASE_URL=your_database_url
TURSO_AUTH_TOKEN=your_auth_token
```

### 6. Run the Application

```bash
streamlit run streamlit_rag_frontend.py
```

---

## 🔮 Future Improvements

- Implement persistent vector storage for uploaded PDF documents.
- Introduce document management and deletion functionality.
- Add support for multiple document uploads.
- Implement hybrid search and advanced retrieval techniques.
- Improve RAG performance using reranking.
- Add authentication and user-specific conversation management.
- Implement more advanced AI agents and tools.
- Deploy the application using Streamlit Cloud or other cloud platforms.
- Improve error handling, logging, and API security.

---
