# GUVI HCL – AWS Three-Tier Architecture

A hands-on implementation of a three-tier feedback application on Amazon Web Services (AWS), completed as part of the GUVI HCL Cloud/DevOps project.

The design separates the presentation, application, and database responsibilities. Nginx serves the frontend and reverse-proxies API requests, a Python Flask application handles application logic, and Amazon RDS for MySQL stores feedback.

> **Lab environment:** This repository documents a learning-lab deployment. Resources may be stopped or removed when the lab ends, so the public endpoint is not guaranteed to remain available.

## Objectives

- Create a custom VPC with public, private application, and private database subnets.
- Expose the web tier through an internet-facing Application Load Balancer (ALB).
- Serve frontend content through Nginx on a public-subnet EC2 instance.
- Route API requests through an internal ALB to Flask on a private EC2 instance.
- Store feedback in a private Amazon RDS for MySQL database.
- Restrict tier-to-tier communication using security groups.
- Capture implementation and verification evidence.

## Architecture

```text
                         Internet
                            |
                            v
              Internet-facing Public ALB
                       HTTP : 80
                            |
                            v
                 Web EC2 – Nginx
                 Public subnet
                 Frontend content
                            |
                    /api/* reverse proxy
                            |
                            v
                   Internal ALB
                       HTTP : 80
                            |
                            v
                 App EC2 – Flask/Gunicorn
                 Private application subnet
                       TCP : 5000
                            |
                            v
                 Amazon RDS for MySQL
                 Private database subnets
                       TCP : 3306
```

The browser-facing page is served by Nginx. Requests under `/api/` are proxied to the internal ALB. Flask processes the API requests and connects to RDS using TLS certificate verification.

## Deployed AWS environment

| Component | Recorded configuration |
|---|---|
| Region | `ap-south-1` (Mumbai) |
| VPC CIDR | `10.0.0.0/16` |
| Public subnets | `10.0.0.0/23`, `10.0.2.0/23` |
| Private application subnets | `10.0.10.0/23`, `10.0.12.0/23` |
| Private database subnets | `10.0.20.0/23`, `10.0.22.0/23` |
| Web tier | Ubuntu EC2, Nginx |
| Application tier | Ubuntu EC2, Python Flask, Gunicorn |
| Load balancing | Public and internal Application Load Balancers |
| Database | Amazon RDS for MySQL 8.4.13 |
| RDS storage | 20 GiB gp3, encrypted |
| Database access | Private; TCP 3306 allowed from the application security group |

The six subnets span `ap-south-1a` and `ap-south-1b`. The verified lab deployment used one web EC2 instance, one application EC2 instance, and a single-AZ RDS instance.

## Application endpoint

Public ALB DNS recorded during verification:

```text
GUVI-Public-ALB-1845182965.ap-south-1.elb.amazonaws.com
```

Application URL:

```text
http://GUVI-Public-ALB-1845182965.ap-south-1.elb.amazonaws.com/
```

| Route | Purpose |
|---|---|
| `/` | Feedback frontend |
| `/api/health` | Backend health check |
| `/api/ready` | Backend and database readiness check |
| `/api/submit` | Feedback submission endpoint |

Use fictional test data when testing the feedback form. Do not submit real personal information.

## Security design

- The application EC2 instance has no public IPv4 address.
- The RDS instance is not publicly accessible.
- The database security group allows TCP 3306 from the application security group only.
- The application security group permits Flask traffic from the internal ALB security group.
- The internal ALB accepts traffic from the web-tier security group.
- The web instance accepts HTTP traffic from the public ALB security group.
- The Flask application uses parameterized SQL statements.
- Database credentials are supplied through a protected environment file on the application host and must not be committed to Git.
- The application-to-RDS connection uses the AWS RDS CA bundle and TLS certificate verification.

## Verified limitations

This deployment must not be described as fully highly available or production-ready:

- **HTTPS:** The public ALB was verified with an HTTP listener on port 80. A trusted HTTPS listener and certificate were not configured.
- **RDS Multi-AZ:** Multi-AZ is disabled; the database is single-AZ.
- **Compute redundancy:** One web EC2 instance and one application EC2 instance were verified. Auto Scaling Groups were not implemented in the verified deployment.
- **Deletion protection:** RDS deletion protection is disabled.
- **Backup retention:** RDS backup retention is one day.

Production improvements include HTTPS with a suitable domain and ACM certificate, RDS Multi-AZ, redundant application capacity and Auto Scaling, deletion protection, an appropriate backup policy, monitoring, and managed secret storage.

## Python dependencies

Pinned backend dependencies are listed in [`requirements.txt`](requirements.txt):

- Flask
- Gunicorn
- PyMySQL
- python-dotenv

The deployed environment also used `cryptography` for TLS-related support and the AWS RDS CA bundle for database certificate verification.

## Repository structure

```text
.
├── Application/
│   ├── backend/
│   │   └── app.py
│   └── frontend/
│       ├── css/
│       └── js/
├── AWS/
│   ├── Architecture/
│   ├── EC2/
│   ├── Load-Balancers/
│   ├── Networking/
│   └── RDS/
├── Documentation/
├── Evidence/
│   ├── AWS/
│   │   ├── 01-AWS-Networking-Verification.txt
│   │   ├── 02-EC2-Verification.txt
│   │   ├── 03-Load-Balancer-Verification.txt
│   │   └── 04-RDS-Verification.txt
│   ├── Application-Testing/
│   │   └── 05-Application-End-to-End-Verification.txt
│   └── Screenshots/
├── Infrastructure/
│   └── Terraform/
├── .gitignore
├── README.md
└── requirements.txt
```

Some folders are reserved for future implementation or additional evidence. Their presence does not imply that Terraform automation or optional features have been completed.

## Local Python environment (Windows PowerShell)

These steps are for local development only; they do not deploy or modify AWS infrastructure.

Prerequisites: Python 3.12 and Git.

```powershell
# Run from the repository root
py -3.12 -m venv .venv

# Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# Install pinned dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Configure development database settings using local environment variables or a local `.env` file if the application source uses `python-dotenv`. The `.env` file is ignored by Git. Never place lab or production credentials in the repository.

For local testing, follow the entry point and configuration in `Application/backend/app.py`. The deployed service uses Gunicorn managed by systemd; Flask's development server is not intended for production.

## Verification evidence

The `Evidence/` directory contains AWS CLI verification reports and screenshots collected during the lab.

The recorded application checks confirmed:

- Frontend returned HTTP 200.
- Flask health endpoint returned HTTP 200.
- Readiness endpoint returned HTTP 200.
- The readiness response reported database connectivity and TLS enabled.

The RDS report records the database engine, instance class, storage encryption, public accessibility, Multi-AZ setting, subnet group, and database security-group ingress.

Evidence reflects the state at collection time. AWS resource state can change.

## Cost and cleanup

NAT Gateways, EC2 instances, Application Load Balancers, and RDS instances can incur charges while running. Review the training-lab policy and AWS billing information before continuing to run resources.

When the lab is complete, follow the lab's approved cleanup procedure. Retain required evidence and documentation before resource removal. Do not remove resources while the project is still being assessed.

## Project information

- **Project:** GUVI HCL – AWS Three-Tier Architecture
- **Repository:** https://github.com/Mathanmraj/GUVI-HCL-AWS-3-Tier-Architecture
- **AWS Region:** Asia Pacific (Mumbai), `ap-south-1`
