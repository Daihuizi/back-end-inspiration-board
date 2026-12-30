from flask import abort, make_response
import os
import uuid
import boto3

ALLOWED_TYPES = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
}

def upload_image(file, card_id):
    """Upload the file to S3 and return its public link.
    Stops with 400 if the file is missing or the wrong type."""
    if not file:
        abort(make_response({"message": "image is required"}, 400))
    extension = ALLOWED_TYPES.get(file.mimetype)
    if not extension:
        abort(make_response(
    {"message": "image must be a JPG, PNG or WebP"}, 400))

    bucket = os.environ["S3_BUCKET_NAME"]
    region = os.environ["AWS_DEFAULT_REGION"]
    key = f"cards/{card_id}/{uuid.uuid4()}.{extension}"

    s3 = boto3.client("s3")
    s3.put_object(
        Bucket=bucket,
        Key=key,
        Body=file.read(),
        ContentType=file.mimetype,
    )
    return f"https://{bucket}.s3.{region}.amazonaws.com/{key}"


def delete_image(image_url):
    """Delete the image behind this link from S3."""
    if not image_url:
        return
    bucket = os.environ["S3_BUCKET_NAME"]
    key = image_url.split(".amazonaws.com/")[1]

    s3 = boto3.client("s3")
    s3.delete_object(Bucket=bucket, Key=key)