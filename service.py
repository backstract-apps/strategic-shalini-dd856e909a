from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path
from resources import ResourceManager

import httpx


def convert_to_datetime(date_string):
    if date_string is None:
        return None
    from fastapi import HTTPException

    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                raise HTTPException(
                    status_code=422,
                    detail=f"Improper format in datetime: {date_string}",
                )
    else:
        try:
            return datetime.strptime(date_string, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(
                status_code=422, detail=f"Improper format in datetime: {date_string}"
            )


async def post_students(
    db: Session, resources: ResourceManager, raw_data: schemas.PostStudents
):
    name: str = raw_data.name
    email: str = raw_data.email
    age: int = raw_data.age
    course_id: int = raw_data.course_id
    created_at: datetime.datetime = raw_data.created_at

    record_to_be_added = {
        "age": age,
        "name": name,
        "email": email,
        "course_id": course_id,
        "created_at": created_at,
    }
    new_students = models.Students(**record_to_be_added)
    db.add(new_students)
    db.commit()
    db.refresh(new_students)
    students_inserted_record = new_students.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"students_inserted_record": students_inserted_record},
    }
    return res


async def post_image_upload(db: Session, resources: ResourceManager, image: UploadFile):

    # S3 Upload Operation - Platform Provisioned
    resource_id, resource_type = resources.get_resource_info(
        "resource_storage_a3bb9ecd8ae146e69c766882fd117f62"
    )
    api_base_path = resources.get_api_base_path(resource_type)

    # Stream file without loading into memory
    await image.seek(0)  # Reset file pointer
    async with httpx.AsyncClient() as client:
        upload_params = {}
        upload_params["object_key"] = f"image/{image.filename}"

        upload_response = await client.post(
            f"{resources.platform_base_url}{api_base_path}/{resource_id}/files",
            headers=await resources.get_platform_auth_headers(),
            files={
                "file": (
                    upload_params.get("object_key", image.filename),
                    image.file,
                    image.content_type,
                )
            },
            params=upload_params,
        )
        response_data = upload_response.json()
    image_upload_url = response_data.get("value", response_data)

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"file_upload_url": image_upload_url},
    }
    return res


async def post_upload_file(
    db: Session, resources: ResourceManager, file_upload: UploadFile
):

    # S3 Upload Operation - Platform Provisioned
    resource_id, resource_type = resources.get_resource_info(
        "resource_storage_a3bb9ecd8ae146e69c766882fd117f62"
    )
    api_base_path = resources.get_api_base_path(resource_type)

    # Stream file without loading into memory
    await file_upload.seek(0)  # Reset file pointer
    async with httpx.AsyncClient() as client:
        upload_params = {}
        upload_params["object_key"] = f"file/{file_upload.filename}"

        upload_response = await client.post(
            f"{resources.platform_base_url}{api_base_path}/{resource_id}/files",
            headers=await resources.get_platform_auth_headers(),
            files={
                "file": (
                    upload_params.get("object_key", file_upload.filename),
                    file_upload.file,
                    file_upload.content_type,
                )
            },
            params=upload_params,
        )
        response_data = upload_response.json()
    file_upload_url_1 = response_data.get("value", response_data)

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"file_upload_url_1": file_upload_url_1},
    }
    return res
