# Deploying Universal AI Assistant to AWS

Uses: **EC2 + S3 + Lambda + API Gateway + IAM + VPC**. No ECR, no Docker
required on AWS (Docker is optional for local dev only — see root `README.md`).

---

## Why this architecture

- **EC2** hosts the main FastAPI app directly (Python venv + Uvicorn, or
  Docker if you prefer — see `README.md`). EC2 has no size limits, so the
  heavier ML dependencies (`transformers`, `sentence-transformers`) run
  without any container-image/ECR complexity.
- **Lambda** (in `lambda_functions/interaction_logger/`) is a small,
  ZIP-deployable function — boto3 only, no heavy libraries — that logs each
  chat interaction to S3. It's intentionally separate from the main app so
  it never needs a container image.
- **API Gateway** exposes that Lambda as a public HTTPS endpoint.
- **S3** stores the interaction logs (the agent's persistent memory).
- **IAM** — two separate least-privilege roles: one for EC2, one for Lambda.
- **VPC** — EC2 launches into a VPC (default VPC is fine) with a security
  group allowing SSH (22) and HTTP (80).

```
Browser
   |
   v
EC2 (public IP, port 80)
  - FastAPI app (Groq + HuggingFace)
  - IAM role: ec2-app-role
  - Security group: SSH (22) + HTTP (80)
   |
   | after each reply, optionally POSTs to:
   v
API Gateway --> Lambda (interaction_logger, plain zip)
                   |
                   v
               Amazon S3 (chat logs / agent memory)
```

---

## Step 1 — Networking (VPC + Security Group)

1. Confirm you have a **default VPC** (Console → VPC — almost every account has one)
2. EC2 → **Security Groups** → Create security group
   - Name: `universal-ai-sg`
   - VPC: default
   - Inbound: SSH (22) from My IP, HTTP (80) from Anywhere (0.0.0.0/0)
3. Create

## Step 2 — S3 bucket (agent logs)

1. S3 → Create bucket → `universal-ai-logs-<yourname>123` → keep private → Create

## Step 3 — IAM Roles

**EC2 role** (IAM → Roles → Create role → AWS service → EC2 → skip managed policies → name `ec2-app-role`)

**Lambda role** (IAM → Roles → Create role → AWS service → Lambda → attach
`AWSLambdaBasicExecutionRole` → name `lambda-logger-role`), then add an
inline policy:
```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": "s3:PutObject",
    "Resource": "arn:aws:s3:::universal-ai-logs-<yourname>123/logs/*"
  }]
}
```

## Step 4 — Launch EC2

1. EC2 → Launch instance → name `universal-ai-server`
2. AMI: Ubuntu Server 24.04 LTS
3. Instance type: `t2.medium` recommended (embeddings/ML deps need memory)
4. Key pair: create new, download the `.pem`
5. Network settings → Edit → **Auto-assign public IP: Enable** (easy to miss —
   causes "connection timed out" later if skipped) → security group: `universal-ai-sg`
6. Advanced details → IAM instance profile → `ec2-app-role`
7. Launch instance, note the **Public IPv4 address**

## Step 5 — Connect and deploy the app

```bash
ssh -i your-key.pem ubuntu@<public-ip>

sudo apt update
sudo apt install -y python3-pip python3-venv git

git clone https://github.com/<your-username>/universal-ai-assistant.git
cd universal-ai-assistant

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
nano .env   # fill in GROQ_API_KEY, HUGGINGFACE_API_KEY, etc.
```

Run it persistently with systemd:
```bash
sudo nano /etc/systemd/system/universal-ai.service
```
```ini
[Unit]
Description=Universal AI Assistant
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/universal-ai-assistant
ExecStart=/home/ubuntu/universal-ai-assistant/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 80
Restart=always

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl daemon-reload
sudo systemctl enable universal-ai
sudo systemctl start universal-ai
sudo systemctl status universal-ai   # should show "active (running)"
```

Test: open `http://<public-ip>` in a browser.

## Step 6 — Lambda + API Gateway (interaction logger)

1. Lambda → Create function → **Author from scratch** (NOT container image)
2. Name: `interactionLogger`, runtime Python 3.13, execution role: `lambda-logger-role`
3. Paste the contents of `lambda_functions/interaction_logger/lambda_logger.py`
   into the code editor → Deploy
4. Environment variables → `LOG_BUCKET` = `universal-ai-logs-<yourname>123`
5. API Gateway → Create API → HTTP API → Build → Lambda integration →
   `interactionLogger` → route **POST /log** → Deploy → stage `prod`
6. Note the Invoke URL

## Step 7 — Test end-to-end

```bash
curl http://<ec2-public-ip>/health

curl -X POST https://<api-gateway-url>/prod/log \
  -H "Content-Type: application/json" \
  -d '{"conversation_id":"t1","user_message":"hi","assistant_response":"hello"}'
```

---

## Updating the app after a `git push`

Since this is EC2 (not Lambda container + CI/CD), redeploying a code change is:
```bash
ssh -i your-key.pem ubuntu@<public-ip>
cd universal-ai-assistant
git pull
sudo systemctl restart universal-ai
```
See `.github/workflows/ci.yml` for the automated syntax/import check that
runs on every push — it doesn't deploy anything, just catches broken code
before you pull it onto the server.

---

## Debugging

| Symptom | Likely cause |
|---|---|
| SSH "Connection timed out" | Security group missing port 22, or "Auto-assign public IP" was off at launch |
| App unreachable on port 80 | Security group missing port 80, or systemd service not running (`systemctl status universal-ai`) |
| `systemctl status` shows "failed" | Check `journalctl -u universal-ai -n 50` for the actual Python traceback |
| Lambda `/log` returns 500 | Check the IAM inline policy's bucket ARN matches your actual bucket name |
| Slow first response | Normal — embedding model loads on first use; subsequent requests are faster |

## Cost Notes

- EC2 `t2.medium`: not in the always-free tier — stop the instance when not
  in use to avoid charges (Instance state → Stop, not Terminate, to keep it
  for later — note the public IP will change on restart unless you attach
  an Elastic IP)
- Lambda + API Gateway: free tier covers this project's usage easily
- S3: negligible for log storage
- Groq API: usage-based, outside AWS billing — check console.groq.com
