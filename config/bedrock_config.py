
import os
import boto3
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# AWS Configuration
AWS_REGION = os.getenv("AWS_REGION", "ap-southeast-2")

# Amazon Nova Lite Model
MODEL_ID = "apac.amazon.nova-lite-v1:0"
EMBEDDING_MODEL_ID = "amazon.titan-embed-text-v2:0"


def get_bedrock_client():
    """
    Create and return AWS Bedrock Runtime client.
    """

    return boto3.client(
        service_name="bedrock-runtime",
        region_name=AWS_REGION
    )
