"""Lambda handler for the private, single-club edition."""
import json
import os
import hmac
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parent / "docs"
END = datetime(2026, 12, 16, 18, 30, tzinfo=timezone.utc)
LIMITS = {"title": 100, "event": 80, "lesson": 1500, "advice": 1500}

def role_for(header):
    for role, key in [("lead", "LEAD_KEY"), ("volunteer", "MEMBER_KEY")]:
        secret = os.environ.get(key)
        if secret and hmac.compare_digest(header.encode(), ("Bearer " + secret).encode()):
            return role
    return None

def validate(data):
    return (isinstance(data, dict) and data.get("audience") in ("team", "lead")
            and all(isinstance(data.get(k), str) and data[k].strip() and len(data[k]) <= cap for k, cap in LIMITS.items()))

def visible_notes(client, bucket, role):
    notes = json.loads((ROOT / "seeds.json").read_text())
    notes = [n for n in notes if role == "lead" or n["audience"] == "team"]
    for audience in (["team", "lead"] if role == "lead" else ["team"]):
        for page in client.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=f"handovers/{audience}/"):
            for item in page.get("Contents", []):
                if item["Key"].endswith(".json"):
                    obj = client.get_object(Bucket=bucket, Key=item["Key"])
                    note = json.loads(obj["Body"].read())
                    if validate(note) and note["audience"] == audience:
                        notes.append(note)
    return notes

def response(code, data, mime="application/json"):
    return {"statusCode": code, "headers": {"Content-Type": mime, "Cache-Control": "no-store",
            "X-Content-Type-Options":"nosniff"}, "body":json.dumps(data) if mime=="application/json" else data}

def handler(event, context):
    if datetime.now(timezone.utc) >= END:
        return response(410, "Demo closed")
    path = event.get("rawPath", "/")
    method = event["requestContext"]["http"]["method"]
    if method == "GET" and path in ("/", "/search.mjs"):
        if path == "/":
            html = (ROOT/"index.html").read_text().replace('<html lang="en">','<html lang="en" data-mode="aws">',1)
            return response(200,html,"text/html; charset=utf-8")
        return response(200,(ROOT/"search.mjs").read_text(),"text/javascript")
    if path != "/api/notes":
        return response(404,"Missing route")
    role = role_for((event.get("headers") or {}).get("authorization",""))
    if not role or (method=="POST" and role!="lead"):
        return response(403,"Access denied")
    import boto3
    s3 = boto3.client("s3")
    bucket = os.environ["NOTES_BUCKET"]
    if method == "GET":
        return response(200, {"role":role,"notes":visible_notes(s3,bucket,role)})
    if method == "POST":
        try:
            data = json.loads(event.get("body") or "")
        except ValueError:
            return response(400,"Invalid JSON")
        if not validate(data):
            return response(400,"Invalid note")
        note = {k:data[k].strip() for k in LIMITS}
        note.update(id=uuid4().hex, audience=data["audience"])
        s3.put_object(Bucket=bucket,Key=f"handovers/{note['audience']}/{note['id']}.json",
                      Body=json.dumps(note).encode(),ContentType="application/json")
        return response(201,{"id":note["id"]})
    return response(405,"Unsupported method")
