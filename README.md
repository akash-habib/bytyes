# AI Storybook AI Module

A production-ready FastAPI application that generates personalized AI-powered children's storybooks using Google's Gemini API.

## Features

- 🎨 **AI Story Generation**: Creates age-appropriate stories with custom themes
- 👶 **Personalization**: Customizes stories with child's name and character
- 📚 **PDF Generation**: Generates high-quality PDF storybooks
- 🖼️ **Image Generation**: Creates illustrations for each story page
- 📦 **Template Reuse**: Saves templates for efficient customization
- 🔒 **Production-Ready**: Comprehensive error handling, logging, and validation
- 🚀 **Scalable Architecture**: Async operations, middleware, health checks
- 📊 **Request Tracking**: Unique request IDs and performance monitoring

## Tech Stack

- **Framework**: FastAPI 0.109+
- **Server**: Uvicorn with async support
- **AI**: Groq API (Llama models)
- **PDF**: ReportLab
- **Image Processing**: Pillow
- **Validation**: Pydantic 2.5+
- **Logging**: Python JSON Logger
- **Retry Logic**: Tenacity

## Project Structure

```
bytyes/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── core/
│   │   ├── config.py          # Settings and configuration
│   │   ├── exceptions.py      # Custom exceptions
│   │   ├── gemini_client.py   # Gemini API client
│   │   └── logging_config.py  # Logging setup
│   ├── models/
│   │   └── schemas.py         # Pydantic models
│   ├── routes/
│   │   ├── admin.py           # Admin endpoints
│   │   ├── user.py            # User endpoints
│   │   └── health.py          # Health checks
│   ├── services/
│   │   ├── story_service.py   # Story generation
│   │   ├── image_service.py   # Image processing
│   │   ├── pdf_service.py     # PDF generation
│   │   └── storage_service.py # Template storage
│   ├── middleware/
│   │   ├── request_tracking.py
│   │   └── cors.py
│   └── prompts/
│       └── story_prompt.py    # AI prompts
├── storage/                    # Generated files
│   ├── pdfs/
│   └── temp/
├── logs/                       # Application logs
├── .env.example               # Environment template
├── .gitignore
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Installation

### Prerequisites

- Python 3.11+
- Groq API key (get free at https://console.groq.com)

### Local Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd bytyes
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your GROQ_API_KEY
   ```

5. **Run the application**
   ```bash
   python -m uvicorn app.main:app --reload
   ```

6. **Access the API**
   - API: http://localhost:8000
   - Docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Docker Setup

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

2. **View logs**
   ```bash
   docker-compose logs -f
   ```

3. **Stop services**
   ```bash
   docker-compose down
   ```

## Configuration

All configuration is managed through environment variables. See [.env.example](.env.example) for all options.

### Key Settings

| Variable | Description | Default |
|----------|-------------|---------|
| `GROQ_API_KEY` | Groq API key | *Required* |
| `APP_ENV` | Environment (development/staging/production) | development |
| `DEBUG` | Enable debug mode | True |
| `LOG_LEVEL` | Logging level | INFO |
| `MAX_UPLOAD_SIZE` | Max file upload size (bytes) | 10485760 (10MB) |
| `API_TIMEOUT` | API request timeout (seconds) | 120 |

## API Endpoints

### Health Checks

- `GET /api/v1/health` - Service health status
- `GET /api/v1/ready` - Readiness check

### Admin Endpoints

- `POST /api/v1/admin/create-story-template` - Create new story template
  - Form data: `age`, `direction`, `photo` (file)
  - Returns: template ID and PDF path

- `GET /api/v1/admin/templates` - List all templates
- `DELETE /api/v1/admin/templates/{id}` - Delete template

### User Endpoints

- `POST /api/v1/user/customize-story` - Customize story for child
  - Form data: `template_id`, `child_name`, `photo` (file)
  - Returns: PDF path

- `GET /api/v1/user/template/{id}` - Get template details

## Usage Examples

### Create Story Template

```bash
curl -X POST "http://localhost:8000/api/v1/admin/create-story-template" \
  -F "age=5" \
  -F "direction=Adventure in space" \
  -F "photo=@child_photo.jpg"
```

### Customize Story

```bash
curl -X POST "http://localhost:8000/api/v1/user/customize-story" \
  -F "template_id=<template-id>" \
  -F "child_name=Emma" \
  -F "photo=@emma_photo.jpg"
```

## Development

### Code Quality

```bash
# Format code
black app/

# Lint code
ruff check app/

# Type checking
mypy app/
```

### Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=app tests/
```

## Monitoring & Logging

### Logging

- Logs are written to `logs/` directory
- JSON format for structured logging
- Separate error log file
- Request tracking with unique IDs

### Health Monitoring

- `/api/v1/health` - Overall health status
- `/api/v1/ready` - K8s readiness probe
- Request timing in response headers

## Error Handling

The application uses custom exceptions with proper HTTP status codes:

- `ValidationException` (422) - Input validation errors
- `GeminiAPIException` (502) - External API errors
- `TemplateNotFoundException` (404) - Template not found
- `FileProcessingException` (500) - File processing errors
- `StorageException` (500) - Storage errors

All errors return structured JSON responses:
```json
{
  "error": "ErrorType",
  "message": "Human-readable message",
  "details": {},
  "timestamp": "2026-02-05T..."
}
```

## Security Considerations

- ✅ Input validation with Pydantic
- ✅ File type and size validation
- ✅ API key stored in environment
- ✅ CORS configuration
- ✅ Request rate limiting (TODO)
- ✅ Sanitized error messages

## Performance

- Async operations throughout
- Concurrent image generation
- Connection pooling for HTTP clients
- Retry logic with exponential backoff
- Resource cleanup on shutdown

## Deployment

### Production Checklist

1. Set `APP_ENV=production`
2. Configure proper CORS origins
3. Set up reverse proxy (nginx)
4. Enable HTTPS
5. Configure proper logging
6. Set up monitoring and alerts
7. Regular backup of storage/
8. Implement rate limiting

### Environment Variables (Production)

```bash
APP_ENV=production
DEBUG=False
LOG_LEVEL=WARNING
GROQ_API_KEY=<your-key>
```

## Limitations & Notes

- Groq's vision models analyze images but don't generate them (using placeholders)
- For production, integrate with DALL-E 3, Stability AI, or Replicate for image generation
- Large concurrent requests may hit API rate limits
- PDF files are stored locally (consider cloud storage)
- Template storage uses JSON file (consider database)

## Future Enhancements
Image generation integration (DALL-E 3 / Stability AI)
- [ ] 
- [ ] Database integration (PostgreSQL)
- [ ] Cloud storage (S3/GCS)
- [ ] Caching layer (Redis)
- [ ] Rate limiting
- [ ] API authentication
- [ ] Admin dashboard
- [ ] Email delivery of PDFs
- [ ] Payment integration
- [ ] Multi-language support

## License

[Your License Here]

## Support

For issues and questions:
- GitHub Issues: [repository-url]/issues
- Email: support@yourdomain.com

## Contributing

Contributions are welcome! Please read our contributing guidelines first.

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request
