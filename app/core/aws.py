import boto3

from app.core.config import get_settings


def get_boto_session() -> boto3.Session:
    settings = get_settings()
    return boto3.Session(region_name=settings.aws_region)


def get_dynamo_resource():
    return get_boto_session().resource("dynamodb")


def get_sagemaker_runtime():
    return get_boto_session().client("sagemaker-runtime")


def get_s3_client():
    return get_boto_session().client("s3")
