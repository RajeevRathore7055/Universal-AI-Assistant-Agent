# lambda_functions/

Small, ZIP-deployable Lambda functions used alongside the EC2-hosted main app.
These are separate from the main FastAPI backend — they're lightweight
(boto3 only, no heavy ML deps), so they deploy as plain `.zip` files with
**no Docker, no ECR, no container image** required.

## interaction_logger/

Receives a record of one chat exchange (from the EC2-hosted app) and writes
it to S3 as a JSON log — this is the AI agent's persistent memory of its
decisions/interactions.

**Deploy:** Lambda console → Create function → "Author from scratch" (zip-based,
NOT container image) → paste `lambda_logger.py`'s content into the code editor,
or zip it and upload. See `DEPLOY_AWS.md` in the project root for the full
S3 + IAM + Lambda + API Gateway walkthrough.

**Required environment variable:** `LOG_BUCKET` — the S3 bucket name to log into.

**Called via:** API Gateway → POST `/log`, from the EC2 app after each chat reply
(or directly from a client, if you want to log interactions independently).
