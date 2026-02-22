from __future__ import annotations

import json
from datetime import datetime, timezone

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from app.core.config import settings


class S3ReportStorage:
    def __init__(self):
        self.bucket = settings.aws_s3_report_bucket
        self.enabled = bool(self.bucket)
        self.s3 = boto3.client("s3", region_name=settings.aws_region) if self.enabled else None

    def upload_report(self, report_id: str, payload: dict) -> str | None:
        if not self.enabled or self.s3 is None:
            return None

        key = f"reports/{datetime.now(timezone.utc).date().isoformat()}/{report_id}.json"
        body = json.dumps(payload, ensure_ascii=True).encode("utf-8")
        try:
            self.s3.put_object(Bucket=self.bucket, Key=key, Body=body, ContentType="application/json")
            return f"s3://{self.bucket}/{key}"
        except (BotoCoreError, ClientError):
            return None
