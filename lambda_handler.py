"""
AWS Lambda Handler
------------------
Wraps the FastAPI app for deployment on AWS Lambda using Mangum.
Mangum translates Lambda events into ASGI requests that FastAPI understands.

Deploy steps:
  1. pip install -r requirements.txt -t package/
  2. cp -r app package/
  3. cd package && zip -r ../lambda.zip .
  4. Upload lambda.zip to AWS Lambda
  5. Set handler to: lambda_handler.handler
  6. Set environment variables: ANTHROPIC_API_KEY, DATABASE_URL
"""

from mangum import Mangum
from app.main import app

# Mangum wraps FastAPI for Lambda
handler = Mangum(app, lifespan="off")
