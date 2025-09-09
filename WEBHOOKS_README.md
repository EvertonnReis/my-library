# Webhooks, Logging, and Observability Setup

This document explains how to test the webhooks, logging, and observability features implemented in the application.

## Prerequisites

1. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Ensure your environment variables are properly set in a `.env` file (copy from `.env.example` if needed).

## Testing Webhooks

### 1. Start the Application

```bash
python wsgi.py
```

### 2. Test Webhook Endpoints

#### List Available Endpoints
```bash
curl http://localhost:5000/webhooks/
```

#### List Available Event Types
```bash
curl http://localhost:5000/webhooks/events
```

#### Register a New Webhook
```bash
curl -X POST http://localhost:5000/webhooks/register \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/webhook", "event_type": "book_added"}'
```

#### Test a Webhook Event
```bash
curl -X POST http://localhost:5000/webhooks/test/book_added \
  -H "Content-Type: application/json" \
  -d '{"book_id": 1, "title": "Sample Book"}'
```

## Testing Logging

Logs are automatically generated and stored in the following locations:

1. **Console Output**: All log messages are printed to the console.
2. **File Logs**: Logs are saved to `logs/app.log` in JSON format.

### Viewing Logs

#### Console
All log messages will appear in the console where the application is running.

#### Log Files
```bash
# View the latest logs
tail -f logs/app.log

# Search for specific logs
grep "ERROR" logs/app.log
```

## Testing Observability (Prometheus Metrics)

### 1. Access Metrics Endpoint

Prometheus metrics are available at:
```
http://localhost:5000/metrics
```

### 2. Set Up Prometheus and Grafana (Optional)

1. **Install Prometheus** and configure it to scrape metrics from `http://localhost:5000/metrics`
2. **Install Grafana** and import a dashboard to visualize the metrics

### Available Metrics

- `http_requests_total`: Total HTTP requests
- `http_request_duration_seconds`: Request duration in seconds
- `database_queries_total`: Total database queries
- `exceptions_total`: Total exceptions
- `system_cpu_usage_percent`: System CPU usage
- `system_memory_usage_bytes`: System memory usage
- `process_memory_usage_bytes`: Process memory usage
- `application_uptime_seconds`: Application uptime

## Example Webhook Handlers

Example webhook handlers are implemented in `app/services/example_webhook_handler.py`. These demonstrate how to handle different types of webhook events.

## Testing with Unit Tests

Run the test suite to verify all functionality:

```bash
pytest tests/test_webhooks.py -v
```

## Troubleshooting

1. **Webhooks not triggering**:
   - Check if the event type is correctly registered
   - Verify the webhook URL is accessible
   - Check application logs for errors

2. **Metrics not appearing**:
   - Ensure the application is running
   - Check if the `/metrics` endpoint is accessible
   - Verify Prometheus is configured to scrape the correct endpoint

3. **Logging issues**:
   - Check file permissions for the `logs` directory
   - Verify log level is set appropriately in the configuration
