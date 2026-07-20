"""
Interaction Logger Lambda
---------------------------
A small, ZIP-deployable Lambda (no container image / no ECR needed) that
receives a record of an agent interaction (from the EC2-hosted Universal AI
Assistant) and stores it in S3 as the agent's persistent memory/log.

Only dependency: boto3, which is already built into the Lambda Python
runtime — so this needs NO extra layers, NO Docker, NO ECR. Deploy as a
plain .zip (or paste directly into the Lambda console code editor).

Called by API Gateway -> POST /log
"""

import boto3
import json
import os
import uuid
from datetime import datetime, timezone

s3_client = boto3.client("s3")
LOG_BUCKET = os.environ.get("LOG_BUCKET", "universal-ai-assistant-logs")


def build_response(status_code, body_dict):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": json.dumps(body_dict)
    }


def lambda_handler(event, context):
    # ------------------------------------------------------------------
    # STEP 1: Parse and validate input
    # ------------------------------------------------------------------
    try:
        raw_body = event.get("body", event)
        body = json.loads(raw_body) if isinstance(raw_body, str) else raw_body
    except (json.JSONDecodeError, TypeError):
        return build_response(400, {"status": "error", "message": "Invalid JSON in request body."})

    conversation_id = body.get("conversation_id")
    user_message = body.get("user_message")
    assistant_response = body.get("assistant_response")

    if not user_message or not assistant_response:
        return build_response(400, {
            "status": "error",
            "message": "Request must include 'user_message' and 'assistant_response'."
        })

    # ------------------------------------------------------------------
    # STEP 2: Build the log record
    # ------------------------------------------------------------------
    record = {
        "log_id": str(uuid.uuid4()),
        "conversation_id": conversation_id or "unknown",
        "user_message": user_message,
        "assistant_response": assistant_response,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    # ------------------------------------------------------------------
    # STEP 3: Write to S3 (the agent's memory)
    # ------------------------------------------------------------------
    try:
        key = f"logs/{record['conversation_id']}/{record['log_id']}.json"
        s3_client.put_object(
            Bucket=LOG_BUCKET,
            Key=key,
            Body=json.dumps(record),
            ContentType="application/json"
        )
    except Exception as e:
        print(f"S3 write error: {str(e)}")
        return build_response(500, {"status": "error", "message": "Failed to write log to S3."})

    return build_response(200, {"status": "success", "log_id": record["log_id"]})
