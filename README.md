# GUVI HCL – AWS Three-Tier Architecture

A hands-on implementation of a three-tier feedback application on Amazon Web Services (AWS), completed as part of the GUVI HCL Cloud/DevOps project.

The project demonstrates a segmented cloud architecture consisting of three layers:

- **Presentation Tier:** Nginx running on an Ubuntu EC2 instance.
- **Application Tier:** Python Flask application served through Gunicorn.
- **Database Tier:** Amazon RDS for MySQL.

Public and internal Application Load Balancers route traffic between the tiers. Security groups restrict communication between infrastructure components.

> **Project status:** This repository contains application source code, AWS implementation documentation, verification records, screenshots, and final submission reports. The AWS infrastructure was created in a learning-lab environment and may have been removed under the lab cleanup policy. The recorded public endpoint is not guaranteed to remain available.

---

## 1. Project Objectives

- Build a custom Amazon VPC.
- Configure public, private application, and private database subnets.
- Deploy an internet-facing Application Load Balancer.
- Configure an Nginx-based web tier.
- Deploy a Python Flask application in the private application tier.
- Configure an internal Application Load Balancer.
- Deploy Amazon RDS for MySQL in private database subnets.
- Implement security-group-based communication restrictions.
- Configure EC2 Launch Templates and Auto Scaling Groups.
- Validate application health, database connectivity, and feedback submission.
- Capture implementation and verification evidence.

---

## 2. AWS Three-Tier Architecture

The architecture separates presentation, application processing, and database responsibilities.

![Corrected AWS Three-Tier Architecture](Evidence/Final-Submission/08-Architecture-Overview/Corrected-AWS-Three-Tier-Architecture.png)

### Application Traffic Flow

1. A user accesses the application through the internet-facing ALB.
2. The public ALB forwards HTTP traffic to the web-tier target group.
3. Nginx serves the frontend application.
4. Requests under `/api/` are reverse-proxied to the internal ALB.
5. The internal ALB forwards requests to the Flask application.
6. Flask processes application requests and communicates with Amazon RDS.
7. RDS stores feedback records in the private database tier.

### Architecture Components

| Tier | Component | Responsibility |
|---|---|---|
| Presentation | Public Application Load Balancer | Internet-facing HTTP entry point |
| Presentation | Web EC2 / Nginx | Frontend delivery and API reverse proxy |
| Application | Internal Application Load Balancer | Private application traffic distribution |
| Application | App EC2 / Flask / Gunicorn | Backend application processing |
| Database | Amazon RDS for MySQL | Persistent feedback storage |

---

## 3. AWS Infrastructure Configuration

### AWS Environment

| Component | Recorded Configuration |
|---|---|
| AWS Region | Asia Pacific (Mumbai), `ap-south-1` |
| VPC | `GUVI-ThreeTier-VPC` |
| VPC CIDR | `10.0.0.0/16` |
| Availability Zones | `ap-south-1a`, `ap-south-1b` |
| Public Subnets | `10.0.0.0/23`, `10.0.2.0/23` |
| Private Application Subnets | `10.0.10.0/23`, `10.0.12.0/23` |
| Private Database Subnets | `10.0.20.0/23`, `10.0.22.0/23` |
| Internet Connectivity | Internet Gateway |
| Private Subnet Egress | NAT Gateway |

### Load Balancing

| Component | Configuration |
|---|---|
| Public ALB | Internet-facing |
| Public ALB Listener | HTTP : 80 |
| Internal ALB | Internal |
| Internal ALB Listener | HTTP : 80 |
| Web Target Group | Port 80 |
| Application Target Group | Port 5000 |
| Application Health Check | `/health` |

### Compute

| Component | Configuration |
|---|---|
| Operating System | Ubuntu |
| Web Server | Nginx |
| Backend Runtime | Python |
| Application Framework | Flask |
| Application Server | Gunicorn |
| Web Launch Template | `GUVI-Web-LT` |
| Application Launch Template | `GUVI-App-LT` |
| Instance Type | `t3.micro` |

### Database

| Component | Configuration |
|---|---|
| Service | Amazon RDS |
| Engine | MySQL 8.4.13 |
| Instance Class | `db.t3.micro` |
| Database Name | `feedbackdb` |
| Storage | 20 GiB gp3 |
| Storage Encryption | Enabled |
| Public Accessibility | Disabled |
| Multi-AZ | Disabled |
| Backup Retention | 1 day |
| Database Port | TCP 3306 |

The RDS database is deployed in private database subnets and accepts MySQL connections from the application security group.

---

## 4. Auto Scaling Configuration

The project includes Web and App Auto Scaling Groups.

| Setting | Recorded Configuration |
|---|---|
| Web Auto Scaling Group | `GUVI-Web-ASG` |
| Application Auto Scaling Group | `GUVI-App-ASG` |
| Minimum Capacity | 1 |
| Desired Capacity | 1 |
| Maximum Capacity | 2 |
| Scaling Policy | Target Tracking |
| CPU Utilization Target | 50% |
| Instance Warm-up | 180 seconds |

Launch Templates were configured for both web and application tiers.

**Verification limitation:** Auto Scaling Groups and CPU target-tracking policies were configured. However, CPU-triggered automatic scale-out and scale-in were not demonstrated during the recorded validation. Manually initiated instance launches should not be interpreted as proof of automatic scaling.

Refer to `Evidence/Final-Submission/07-Auto-Scaling/` for the configuration screenshots.

---

## 5. Application Components

### Backend

The backend application is located at:

`Application/backend/app.py`

The application uses:

- Flask for HTTP routes and application logic.
- Gunicorn as the production WSGI server.
- PyMySQL for MySQL connectivity.
- python-dotenv for environment-based configuration.

### API Endpoints

| Endpoint | Purpose |
|---|---|
| `/` | Feedback application frontend |
| `/api/health` | Backend health check |
| `/api/ready` | Backend and database readiness check |
| `/api/submit` | Feedback submission |

### Python Dependencies

Pinned dependencies are maintained in `requirements.txt`.

```text
Flask==3.1.2
gunicorn==23.0.0
PyMySQL==1.1.2
python-dotenv==1.2.1
```

---

## 6. Security Implementation

The project uses security groups to restrict communication between infrastructure tiers.

| Component | Security Approach |
|---|---|
| Public ALB | Internet-facing HTTP entry point |
| Web EC2 | HTTP access from the public ALB security group |
| Internal ALB | Access restricted to the web tier |
| Application EC2 | Flask traffic restricted to the internal ALB |
| RDS | MySQL traffic restricted to the application security group |

Additional security measures:

- Application EC2 does not require a public IPv4 address.
- RDS is not publicly accessible.
- Database credentials are supplied through a protected environment file.
- Credentials and private keys must never be committed to Git.
- Application SQL queries use parameterized statements.
- Application-to-RDS connectivity uses TLS certificate verification.
- The AWS RDS CA bundle is used for database certificate validation.

---

## 7. Application and Infrastructure Validation

The recorded verification activities include:

| Validation | Recorded Result |
|---|---|
| Application home page | HTTP 200 |
| Backend health endpoint | HTTP 200 |
| Database readiness endpoint | HTTP 200 |
| Database connectivity | Confirmed by readiness response |
| Database TLS | Reported enabled |
| Feedback submission | Successfully tested |
| ALB target health | Healthy targets recorded |
| RDS connectivity | Verified during lab testing |

Example readiness response:

```json
{
  "database": "connected",
  "status": "ready",
  "tls": "enabled"
}
```

The evidence represents the state observed during the lab sessions. It does not guarantee that the AWS infrastructure remains active.

---

## 8. Known Limitations and Production Improvements

This implementation is a learning project and should not be represented as a fully production-ready, highly available architecture.

| Area | Recorded Limitation | Recommended Improvement |
|---|---|---|
| HTTPS | Public ALB HTTP listener only | Configure HTTPS with ACM |
| RDS Availability | Single-AZ | Evaluate Multi-AZ |
| Compute Availability | Dynamic scaling not demonstrated | Validate automatic scaling |
| RDS Deletion Protection | Disabled | Enable deletion protection |
| Backup Retention | One day | Define an appropriate retention policy |
| Monitoring | Lab-level validation | Implement CloudWatch monitoring and alarms |
| Secrets | Protected host environment file | Evaluate AWS Secrets Manager |

These improvements are recommendations, not completed implementation claims.

---

## 9. Repository Structure

The following structure reflects the tracked project files.

```text
GUVI-HCL-AWS-3-Tier-Architecture/
│
├── Application/
│   ├── backend/
│   │   └── app.py
│   └── frontend/
│
├── Documentation/
│   ├── Final-Submission/
│   │   ├── Project-01_AWS_Three-Tier_Architecture_Final_Report_With_Evidence.docx
│   │   └── Project-01_AWS_Three-Tier_Architecture_Final_Report_With_Evidence.pdf
│   └── Project-01-Final-Report.docx
│
├── Evidence/
│   ├── AWS/
│   │   ├── 01-AWS-Networking-Verification.txt
│   │   ├── 02-EC2-Verification.txt
│   │   ├── 03-Load-Balancer-Verification.txt
│   │   └── 04-RDS-Verification.txt
│   │
│   ├── Application-Testing/
│   │   └── 05-Application-End-to-End-Verification.txt
│   │
│   ├── Final-Submission/
│   │   ├── 01-Networking/
│   │   ├── 02-Security/
│   │   ├── 03-Compute/
│   │   ├── 04-Load-Balancing/
│   │   ├── 05-Database/
│   │   ├── 06-Application-Validation/
│   │   ├── 07-Auto-Scaling/
│   │   └── 08-Architecture-Overview/
│   │
│   ├── Screenshots/
│   └── SQL/
│       └── feedback-query-output.txt
│
├── Infrastructure/
│   └── Terraform/
│
├── .gitattributes
├── .gitignore
├── README.md
└── requirements.txt
```

The `Infrastructure/Terraform/` directory is reserved for infrastructure automation. Its presence does not indicate that Terraform configurations have been implemented.

---

## 10. Local Development Setup

### Prerequisites

- Windows PowerShell
- Python 3.12
- Git

### Create a Virtual Environment

Run from the repository root:

```powershell
py -3.12 -m venv .venv
```

### Activate the Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Run the Application

Review the configuration and entry point in:

`Application/backend/app.py`

Configure the required database environment variables locally before starting the application.

Never commit `.env` files, database passwords, access keys, private keys, or other credentials.

The deployed application used Gunicorn managed through systemd. Flask's development server is intended for local development, not production deployment.

---

## 11. Final Submission Documents

The final project reports are available in the repository.

- [Final Project Report – PDF](Documentation/Final-Submission/Project-01_AWS_Three-Tier_Architecture_Final_Report_With_Evidence.pdf)
- [Final Project Report – Word](Documentation/Final-Submission/Project-01_AWS_Three-Tier_Architecture_Final_Report_With_Evidence.docx)
- [Corrected AWS Three-Tier Architecture Diagram](Evidence/Final-Submission/08-Architecture-Overview/Corrected-AWS-Three-Tier-Architecture.png)

The `Evidence/Final-Submission/` directory contains categorized screenshots covering networking, security, compute, load balancing, database, application validation, Auto Scaling configuration, and architecture overview.

---

## 12. Cost Considerations and Cleanup

AWS resources such as EC2 instances, NAT Gateways, Application Load Balancers, EBS volumes, and RDS instances can incur charges.

Before running or recreating the infrastructure:

1. Review the AWS training-lab usage policy.
2. Check the AWS Billing and Cost Management dashboard.
3. Identify resources that are no longer required.
4. Retain required project evidence before cleanup.
5. Follow the approved lab resource-removal procedure.

This repository preserves project documentation and evidence independently of the lifecycle of AWS lab resources.

---

## 13. Project Information

| Property | Value |
|---|---|
| Project | GUVI HCL – AWS Three-Tier Architecture |
| Domain | AWS Cloud Computing / DevOps |
| AWS Region | Asia Pacific (Mumbai) |
| Region Code | `ap-south-1` |
| Repository | GUVI-HCL-AWS-3-Tier-Architecture |
| Primary Deliverable | AWS Three-Tier Feedback Application |
| Documentation | Final Word and PDF reports |

---

**Project documentation and evidence are maintained for learning, technical review, and final project assessment.**