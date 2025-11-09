# AI Research Agent 🤖

A sophisticated research agent built with FastAPI that integrates with local LLMs (Ollama) and academic search APIs to generate comprehensive research reports on any topic.

## 🌟 Features

- **🔍 Intelligent Research Workflow**: Enter a topic and get clarification questions from the AI
- **📚 Academic Literature Search**: Integrates with arXiv, PubMed, and Crossref APIs
- **🤖 Local LLM Integration**: Uses Ollama for privacy-preserving, offline AI processing
- **📝 Structured Report Generation**: Creates professional 5-15 page research reports with citations
- **🔗 Modular Architecture**: Clean, scalable FastAPI backend with organized modules
- **⚡ MCP Integration**: Model Context Protocol for enhanced capabilities
- **📊 Interactive API Documentation**: Auto-generated OpenAPI docs at `/docs`

## 🏗️ Architecture

```
app/
├── api/                    # FastAPI endpoints
│   ├── research.py        # Research session management
│   └── reports.py         # Report generation endpoints
├── core/                  # Configuration and settings
│   └── config.py         # Environment and service configuration
├── database/              # Database layer
│   └── engine.py         # SQLite database setup
├── models/               # Data models and schemas
│   ├── database.py       # SQLAlchemy models
│   └── schemas.py        # Pydantic schemas
├── services/             # Business logic
│   ├── llm/             # LLM integration
│   │   └── ollama_client.py
│   └── search/          # Academic search services
│       ├── academic_search.py
│       ├── web_search.py
│       └── sample_data.py
└── main.py              # FastAPI application entry point
```

## 🚀 Quick Start

### Prerequisites

- Python 3.14.0+
- Ollama server running locally
- Node.js (for MCP server)
- Git

### Step 1: Install Ollama and Download Models

```bash
# Install Ollama (if not already installed)
curl -fsSL https://ollama.ai/install.sh | sh

# Start Ollama server
ollama serve

# Download the required model
ollama pull gemma3:4b
```

### Step 2: Clone and Setup the Project

```bash
# Clone the repository
git clone <your-repo-url>
cd research-agent

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Start the Services

```bash
# Start the FastAPI application
uvicorn app.main:app --reload

# The API will be available at http://localhost:8000
```

### Step 4: Verify Installation

Open your browser and navigate to:
- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/api/research/health

## 📖 Detailed Usage Guide

### Using the Interactive API (Recommended)

1. **Open API Documentation**: Go to http://localhost:8000/docs
2. **Start a Research Session**:
   - Use the `POST /api/research/start` endpoint
   - Enter your research topic and description
3. **Get Clarification Questions**:
   - Use `GET /api/research/clarify/{session_id}`
   - The AI will suggest questions to refine your research
4. **Perform Academic Search**:
   - Use `POST /api/research/search/{session_id}`
   - The system searches arXiv, PubMed, and other academic sources
5. **Generate Report**:
   - Use `GET /api/reports/generate/{session_id}`
   - Receive a comprehensive research report with citations

### Using the Demo Script

```bash
# Run the client demonstration script
python demo_for_client.py
```

This script demonstrates all core functionality and is perfect for testing the complete workflow.

### Using Individual Test Scripts

```bash
# Test basic Ollama integration
python test.py

# Test MCP web search functionality
python mcpTest.py
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Ollama Configuration
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=gemma3:4b

# MCP Server Configuration (optional)
MCP_SERVER_PATH=/home/terry/mcp/web-search-mcp-0.3.2/dist/index.js

# Academic Search API Keys (optional for enhanced search)
CROSSREF_API_EMAIL=your-email@example.com
```

### Customizing the LLM

Edit `app/core/config.py` to change the default model:

```python
OLLAMA_MODEL = "gemma3:4b"    # Default model for all operations
```

## 🛠️ Development

### Running Tests

```bash
# Run all tests
python -m pytest

# Run specific test modules
python -m pytest tests/test_ollama.py
python -m pytest tests/test_search.py
```

### Code Structure

- **API Layer**: FastAPI routes in `app/api/`
- **Service Layer**: Business logic in `app/services/`
- **Data Layer**: Models and database in `app/models/` and `app/database/`
- **Configuration**: Settings management in `app/core/`

### Adding New Features

1. **New API Endpoints**: Add to `app/api/`
2. **New Services**: Add to `app/services/`
3. **New Models**: Add to `app/models/`
4. **Configuration**: Update `app/core/config.py`

## 📊 API Endpoints

### Research Management

- `POST /api/research/start` - Create new research session
- `GET /api/research/clarify/{session_id}` - Generate clarification questions
- `POST /api/research/search/{session_id}` - Perform academic search
- `GET /api/research/session/{session_id}` - Get session details
- `GET /api/research/health` - Health check and system status

### Report Generation

- `GET /api/reports/generate/{session_id}` - Generate research report
- `GET /api/reports/{session_id}` - Get generated report
- `GET /api/reports/export/{session_id}` - Export report in different formats

## 🔧 Troubleshooting

### Common Issues

1. **Ollama Connection Failed**:
   ```bash
   # Ensure Ollama is running
   ollama serve

   # Check if models are downloaded
   ollama list

   # Download required models
   ollama pull gemma3:4b
   ```

2. **Database Connection Issues**:
   ```bash
   # The app will create the database automatically
   # If issues persist, delete research_agent.db and restart
   ```

3. **API Not Responding**:
   ```bash
   # Check if the server is running
   curl http://localhost:8000/api/research/health

   # Restart the server
   uvicorn app.main:app --reload
   ```

4. **Academic Search Not Working**:
   - Check internet connection
   - Some academic APIs may have rate limits
   - The system includes sample data as fallback

### Debug Mode

Enable debug logging:

```python
# In app/core/config.py
DEBUG = True

# Or run with logging
uvicorn app.main:app --reload --log-level debug
```

## 📈 Performance Optimization

### For Large Research Projects

1. **Use a more powerful LLM**:
   ```bash
   ollama pull llama2:13b
   # Update OLLAMA_MODEL in config.py
   ```

2. **Configure timeouts** in `app/core/config.py`:
   ```python
   SEARCH_TIMEOUT = 60  # seconds
   LLM_TIMEOUT = 120    # seconds
   ```

3. **Batch processing**: The system automatically processes search results in batches.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and add tests
4. Commit your changes: `git commit -m 'Add feature'`
5. Push to the branch: `git push origin feature-name`
6. Submit a pull request

### Code Style

- Follow PEP 8 for Python code
- Use type hints where possible
- Add docstrings to all functions
- Include tests for new features

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙋‍♂️ Support

If you encounter any issues or have questions:

1. Check the troubleshooting section above
2. Look at existing GitHub issues
3. Create a new issue with detailed information about your problem
4. Include error logs and system information

## 🎯 Roadmap

- [ ] Frontend web interface
- [ ] Export to PDF and Word formats
- [ ] Multi-language support
- [ ] Additional academic database integrations
- [ ] Real-time collaboration features
- [ ] Advanced filtering and search options
- [ ] Citation management integration (Zotero, Mendeley)

## 🏆 Acknowledgments

- **Ollama** - For providing local LLM capabilities
- **FastAPI** - For the high-performance API framework
- **arXiv, PubMed, Crossref** - For providing academic search APIs
- **Model Context Protocol (MCP)** - For enhanced AI capabilities

---

**Built with ❤️ for researchers and academics**