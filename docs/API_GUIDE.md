# API Usage Guide

## Quick Start

1. **Start the server**
   ```bash
   python -m uvicorn app.main:app --reload
   ```

2. **Access API documentation**
   - Interactive docs: http://localhost:8000/docs
   - Alternative docs: http://localhost:8000/redoc

## Authentication

Currently, the API does not require authentication. For production deployment, implement API keys or OAuth2.

## Rate Limits

No rate limits are currently enforced. Consider implementing rate limiting for production.

## Endpoints

### 1. Create Story Template (Admin)

**Endpoint:** `POST /api/v1/admin/create-story-template`

**Description:** Create a reusable story template

**Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/admin/create-story-template" \
  -H "Content-Type: multipart/form-data" \
  -F "age=5" \
  -F "direction=Adventure in the enchanted forest" \
  -F "photo=@child_photo.jpg"
```

**Parameters:**
- `age` (int, required): Target age (2-12)
- `direction` (string, required): Story theme (5-200 chars)
- `photo` (file, required): Child photo (JPEG/PNG, max 10MB)

**Response:**
```json
{
  "template_id": "550e8400-e29b-41d4-a716-446655440000",
  "pdf_url": "storage/pdfs/story_20260205_120000_abc123.pdf",
  "created_at": "2026-02-05T12:00:00Z",
  "status": "success"
}
```

### 2. Customize Story (User)

**Endpoint:** `POST /api/v1/user/customize-story`

**Description:** Personalize a story template for a specific child

**Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/user/customize-story" \
  -H "Content-Type: multipart/form-data" \
  -F "template_id=550e8400-e29b-41d4-a716-446655440000" \
  -F "child_name=Emma" \
  -F "photo=@emma_photo.jpg"
```

**Parameters:**
- `template_id` (string, required): Template ID from creation
- `child_name` (string, required): Child's name (1-50 chars)
- `photo` (file, required): Child photo (JPEG/PNG, max 10MB)

**Response:**
```json
{
  "template_id": "550e8400-e29b-41d4-a716-446655440000",
  "pdf_url": "storage/pdfs/story_20260205_120500_def456.pdf",
  "created_at": "2026-02-05T12:05:00Z",
  "status": "success"
}
```

### 3. List Templates (Admin)

**Endpoint:** `GET /api/v1/admin/templates`

**Description:** List all available story templates

**Request:**
```bash
curl "http://localhost:8000/api/v1/admin/templates?limit=50"
```

**Response:**
```json
{
  "templates": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "age": 5,
      "direction": "Adventure in the enchanted forest",
      "pages": [...],
      "created_at": "2026-02-05T12:00:00Z"
    }
  ],
  "count": 1
}
```

### 4. Get Template Details (User)

**Endpoint:** `GET /api/v1/user/template/{template_id}`

**Description:** Get details of a specific template

**Request:**
```bash
curl "http://localhost:8000/api/v1/user/template/550e8400-e29b-41d4-a716-446655440000"
```

### 5. Health Check

**Endpoint:** `GET /api/v1/health`

**Description:** Check service health status

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2026-02-05T12:00:00Z",
  "checks": {
    "api": true,
    "storage": true,
    "gemini_config": true
  }
}
```

## Error Responses

All errors follow this format:

```json
{
  "error": "ValidationError",
  "message": "Human-readable error message",
  "details": {
    "field": "Additional error context"
  },
  "timestamp": "2026-02-05T12:00:00Z"
}
```

**Common Error Codes:**
- `400` - Bad Request
- `404` - Template Not Found
- `422` - Validation Error
- `500` - Internal Server Error
- `502` - External API Error

## Python Client Example

```python
import httpx

# Create story template
async with httpx.AsyncClient() as client:
    with open("photo.jpg", "rb") as photo:
        response = await client.post(
            "http://localhost:8000/api/v1/admin/create-story-template",
            files={"photo": photo},
            data={
                "age": 5,
                "direction": "Space adventure"
            }
        )
    template = response.json()
    template_id = template["template_id"]
    
    # Customize story
    with open("child_photo.jpg", "rb") as photo:
        response = await client.post(
            "http://localhost:8000/api/v1/user/customize-story",
            files={"photo": photo},
            data={
                "template_id": template_id,
                "child_name": "Emma"
            }
        )
    result = response.json()
    pdf_path = result["pdf_url"]
```

## Request Headers

The API returns these custom headers:
- `X-Request-ID`: Unique request identifier
- `X-Process-Time`: Processing time in seconds

## Best Practices

1. **Error Handling**: Always check response status codes
2. **File Size**: Keep images under 10MB
3. **Image Format**: Use JPEG or PNG
4. **Child Name**: Use only letters, spaces, hyphens, apostrophes
5. **Age Range**: Stories work best for ages 2-12
6. **Theme Length**: Keep themes concise (5-200 characters)

## Troubleshooting

### Issue: "GEMINI_API_KEY environment variable not set"
**Solution**: Ensure `.env` file exists with valid API key

### Issue: "Template not found"
**Solution**: Verify template_id from creation response

### Issue: "File too large"
**Solution**: Compress image or reduce resolution

### Issue: "Failed to generate story"
**Solution**: Check Gemini API quota and network connection
