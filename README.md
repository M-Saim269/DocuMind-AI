# 📚 DocuMind AI

**An AI-powered PDF assistant built with Streamlit and Amazon Bedrock, deployed on AWS EC2.**

DocuMind AI allows users to upload PDF documents, generate AI-powered summaries, and ask questions about their document content using Amazon Bedrock foundation models.

## 🚀 Live Demo

**Application:** http://32.236.227.28

> **Note:** The live demo uses HTTP. Avoid uploading sensitive or confidential documents.

## 📸 Project Screenshots

### Home Interface
![DocuMind AI Home](assets/home.png)

### PDF Upload & Document Processing
![Document Processing](assets/document-processing.png)

### AI-Generated Document Summary
![AI Summary](assets/ai-summary.png)

## ✨ Features

- Upload and process PDF documents.
- Extract text from PDF files using PyMuPDF.
- Generate AI-powered document summaries.
- Ask questions based on uploaded document content.
- Semantic search using Amazon Titan Text Embeddings.
- Context-aware responses powered by Amazon Nova Lite.
- Interactive Streamlit interface.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | User interface |
| PyMuPDF | PDF text extraction |
| Amazon Bedrock | AI model inference |
| Amazon Nova Lite | Summarization and Q&A |
| Amazon Titan Embeddings V2 | Semantic search |
| Boto3 | AWS service integration |
| Git & GitHub | Version control |

## ☁️ AWS Cloud Infrastructure

The application is deployed on Amazon EC2 using Ubuntu Server.

**AWS services and components:**

- **Amazon EC2:** Hosts the DocuMind AI application.
- **AWS IAM Role:** Provides secure permissions for Amazon Bedrock access without storing AWS access keys on the server.
- **Amazon Bedrock:** Provides foundation models for AI-powered document processing.
- **Nginx:** Configured as a reverse proxy to forward HTTP requests to the Streamlit application.
- **Linux (Ubuntu):** Server operating system.
- **systemd:** Keeps the Streamlit application running as a background service.

## 🏗️ Deployment Architecture

1. Users access the application through the EC2 public IP.
2. Nginx receives incoming HTTP requests on port 80.
3. Nginx forwards requests to the Streamlit application running on port 8501.
4. The application extracts and processes uploaded PDF documents.
5. Amazon Bedrock processes document content and generates responses.
6. The results are displayed in the Streamlit interface.

## 💻 Local Setup

### Prerequisites

- Python 3.10 or later
- AWS account
- Amazon Bedrock model access
- AWS credentials configured locally

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/M-Saim269/DocuMind-AI.git
cd DocuMind-AI
```

**2. Create a virtual environment**

```bash
python -m venv venv
```

**3. Activate the environment**

Windows:

```bash
venv\Scripts\activate
```

Linux:

```bash
source venv/bin/activate
```

**4. Install dependencies**

```bash
pip install -r requirements.txt
```

**5. Configure AWS region**

Configure your AWS credentials using the AWS CLI or another supported secure credential method.

Set the `AWS_REGION` environment variable to `ap-southeast-2` or your configured Bedrock region.

**6. Run the application**

```bash
streamlit run app.py
```

## 👨‍💻 My Contribution & AI Assistance

DocuMind AI was developed with the assistance of ChatGPT for application coding and implementation guidance.

My primary contribution was independently handling the AWS cloud infrastructure and deployment process, including:

- Setting up and configuring the Amazon EC2 instance.
- Installing and configuring the Ubuntu server environment.
- Creating and attaching an IAM role for secure Amazon Bedrock access.
- Configuring AWS Security Groups and network access.
- Deploying the application on EC2.
- Configuring Nginx as a reverse proxy.
- Setting up systemd to keep the application running.
- Troubleshooting deployment and server configuration issues.
- Testing the deployed application, including large PDF uploads.

This project helped me gain practical experience with AWS cloud hosting, Linux server administration, IAM permissions, networking, and application deployment.

## 👤 Author

**Muhammad Saim**

GitHub: [M-Saim269](https://github.com/M-Saim269)

---

*Built as a practical cloud deployment and learning project.*