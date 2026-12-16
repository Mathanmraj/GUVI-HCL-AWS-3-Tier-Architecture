# GUVI HCL – AWS 3-Tier Architecture

## Project
**Building Scalable, Secure, and High-Performance Web Applications using AWS 3-Tier Architecture**

Historical AWS Region: **Asia Pacific (Mumbai), `ap-south-1`**.

## Current repository contents
This repository currently contains a starter Flask backend (`Application/backend/app.py`), Python dependencies (`requirements.txt`), and this README. The current Flask source exposes `/` and `/health`. It does not currently contain the historical RDS feedback API implementation.

## Historical AWS implementation
The training-lab implementation used:
- Amazon VPC with public, private application and private database subnets across two Availability Zones.
- Internet Gateway and one NAT Gateway with Elastic IP.
- Amazon EC2 running Nginx in the web tier.
- Public and internal Application Load Balancers.
- Private EC2 running Flask/Gunicorn in the application tier.
- Amazon RDS for MySQL in private database subnets.
- Tier-specific security groups and SSH ProxyCommand through the Web EC2 for temporary private-instance administration.

**Important:** The training lab automatically removed AWS resources after the allocated lab time expired. The implementation and validation results are historical; no live application endpoint is currently guaranteed.

## Recorded traffic flow
Internet → Public ALB (HTTP 80) → Nginx Web EC2 (HTTP 80) → Internal ALB (HTTP 80) → Flask/Gunicorn App EC2 (TCP 5000) → RDS MySQL (TCP 3306).

The recorded deployment had one active Web EC2 and one active App EC2, both in `ap-south-1a`. The deployment was not fully highly available. RDS Multi-AZ was disabled and one NAT Gateway was used.

## Current Flask starter application
- `GET /` – project metadata as JSON.
- `GET /health` – simple health status.
- Direct execution binds the Flask development server to `127.0.0.1:5000`.

## Local development
```bash
python -m venv .venv
source .venv/bin/activate        # Linux / WSL
# .venv\Scripts\Activate.ps1  # Windows PowerShell
pip install -r requirements.txt
python Application/backend/app.py
```

Test:
```bash
curl http://127.0.0.1:5000/
curl http://127.0.0.1:5000/health
```

## Security and production considerations
- Never commit `.env` files, passwords, tokens, private keys or database credentials.
- Do not use the RDS master account from application code.
- Restrict database ingress to the application security group.
- For production, use a production WSGI server, trusted HTTPS certificates, multi-AZ compute and database design, monitoring/alarms and managed secret rotation.
- The historical lab used HTTP ALB listeners and one NAT Gateway; these are documented limitations, not production recommendations.

## Evidence disclaimer
AWS configuration and test outcomes in the implementation report are historical, sourced from the captured lab report and screenshots. The original lab resources have been removed.

