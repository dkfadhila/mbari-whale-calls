"""Anonymous access to the public MBARI Pacific Sound buckets (AWS Open Data)."""
import os
import boto3
from botocore import UNSIGNED
from botocore.config import Config
from config import REGION


def client():
    return boto3.client(
        "s3", region_name=REGION,
        config=Config(signature_version=UNSIGNED, retries={"max_attempts": 8, "mode": "standard"}),
    )


def list_keys(bucket, prefix):
    c = client()
    out = []
    for page in c.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=prefix):
        for o in page.get("Contents", []):
            out.append(o["Key"])
    return out


def fetch(bucket, key, dst_dir):
    os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, os.path.basename(key))
    client().download_file(bucket, key, dst)
    return dst
