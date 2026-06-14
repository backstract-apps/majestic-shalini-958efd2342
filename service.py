from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """Zoab4mecSmjC9XsgoiAsYRyoS2tTcxMowAt29ZdtCn0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_scan_field_confidences(
    request: Request,
    db: Session,
):

    query = db.query(models.ScanFieldConfidences)

    scan_field_confidences_all = query.all()
    scan_field_confidences_all = (
        [new_data.to_dict() for new_data in scan_field_confidences_all]
        if scan_field_confidences_all
        else scan_field_confidences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_field_confidences_all": scan_field_confidences_all},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """Zoab4mecSmjC9XsgoiAsYRyoS2tTcxMowAt29ZdtCn0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_contact_phones(
    request: Request,
    db: Session,
):

    query = db.query(models.ContactPhones)

    contact_phones_all = query.all()
    contact_phones_all = (
        [new_data.to_dict() for new_data in contact_phones_all]
        if contact_phones_all
        else contact_phones_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_phones_all": contact_phones_all},
    }
    return res


async def get_contact_phones_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContactPhones)
    query = query.filter(and_(models.ContactPhones.id == id))

    contact_phones_one = query.first()

    contact_phones_one = (
        (
            contact_phones_one.to_dict()
            if hasattr(contact_phones_one, "to_dict")
            else vars(contact_phones_one)
        )
        if contact_phones_one
        else contact_phones_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_phones_one": contact_phones_one},
    }
    return res


async def post_contact_phones(
    request: Request,
    db: Session,
    raw_data: schemas.PostContactPhones,
):
    contact_id: Union[int, float] = raw_data.contact_id
    phone_number: str = raw_data.phone_number
    label: str = raw_data.label
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "label": label,
        "contact_id": contact_id,
        "sort_order": sort_order,
        "phone_number": phone_number,
    }
    new_contact_phones = models.ContactPhones(**record_to_be_added)
    db.add(new_contact_phones)
    db.commit()
    db.refresh(new_contact_phones)
    contact_phones_inserted_record = new_contact_phones.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_phones_inserted_record": contact_phones_inserted_record},
    }
    return res


async def put_contact_phones_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContactPhonesId,
):
    id: str = raw_data.id
    contact_id: Union[int, float] = raw_data.contact_id
    phone_number: str = raw_data.phone_number
    label: str = raw_data.label
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.ContactPhones)
    query = query.filter(and_(models.ContactPhones.id == id))
    contact_phones_edited_record = query.first()

    if contact_phones_edited_record:
        for key, value in {
            "id": id,
            "label": label,
            "contact_id": contact_id,
            "sort_order": sort_order,
            "phone_number": phone_number,
        }.items():
            setattr(contact_phones_edited_record, key, value)

        db.commit()

        db.refresh(contact_phones_edited_record)

        contact_phones_edited_record = (
            contact_phones_edited_record.to_dict()
            if hasattr(contact_phones_edited_record, "to_dict")
            else vars(contact_phones_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_phones_edited_record": contact_phones_edited_record},
    }
    return res


async def get_app_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.AppSettings)

    app_settings_all = query.all()
    app_settings_all = (
        [new_data.to_dict() for new_data in app_settings_all]
        if app_settings_all
        else app_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_all": app_settings_all},
    }
    return res


async def get_export_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.ExportLogs)

    export_logs_all = query.all()
    export_logs_all = (
        [new_data.to_dict() for new_data in export_logs_all]
        if export_logs_all
        else export_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"export_logs_all": export_logs_all},
    }
    return res


async def get_export_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExportLogs)
    query = query.filter(and_(models.ExportLogs.id == id))

    export_logs_one = query.first()

    export_logs_one = (
        (
            export_logs_one.to_dict()
            if hasattr(export_logs_one, "to_dict")
            else vars(export_logs_one)
        )
        if export_logs_one
        else export_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"export_logs_one": export_logs_one},
    }
    return res


async def get_contact_emails(
    request: Request,
    db: Session,
):

    query = db.query(models.ContactEmails)

    contact_emails_all = query.all()
    contact_emails_all = (
        [new_data.to_dict() for new_data in contact_emails_all]
        if contact_emails_all
        else contact_emails_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_emails_all": contact_emails_all},
    }
    return res


async def get_contact_emails_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContactEmails)
    query = query.filter(and_(models.ContactEmails.id == id))

    contact_emails_one = query.first()

    contact_emails_one = (
        (
            contact_emails_one.to_dict()
            if hasattr(contact_emails_one, "to_dict")
            else vars(contact_emails_one)
        )
        if contact_emails_one
        else contact_emails_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_emails_one": contact_emails_one},
    }
    return res


async def post_contact_emails(
    request: Request,
    db: Session,
    raw_data: schemas.PostContactEmails,
):
    contact_id: Union[int, float] = raw_data.contact_id
    email_address: str = raw_data.email_address
    label: str = raw_data.label
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "label": label,
        "contact_id": contact_id,
        "sort_order": sort_order,
        "email_address": email_address,
    }
    new_contact_emails = models.ContactEmails(**record_to_be_added)
    db.add(new_contact_emails)
    db.commit()
    db.refresh(new_contact_emails)
    contact_emails_inserted_record = new_contact_emails.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_emails_inserted_record": contact_emails_inserted_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_app_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppSettings)
    query = query.filter(and_(models.AppSettings.id == id))

    app_settings_one = query.first()

    app_settings_one = (
        (
            app_settings_one.to_dict()
            if hasattr(app_settings_one, "to_dict")
            else vars(app_settings_one)
        )
        if app_settings_one
        else app_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_one": app_settings_one},
    }
    return res


async def post_app_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostAppSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    ocr_language: str = raw_data.ocr_language
    camera_resolution: str = raw_data.camera_resolution
    auto_capture: Union[int, float] = raw_data.auto_capture
    default_export_format: str = raw_data.default_export_format
    storage_used_bytes: Union[int, float] = raw_data.storage_used_bytes
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "auto_capture": auto_capture,
        "ocr_language": ocr_language,
        "updated_at_dt": updated_at_dt,
        "camera_resolution": camera_resolution,
        "storage_used_bytes": storage_used_bytes,
        "default_export_format": default_export_format,
    }
    new_app_settings = models.AppSettings(**record_to_be_added)
    db.add(new_app_settings)
    db.commit()
    db.refresh(new_app_settings)
    app_settings_inserted_record = new_app_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_inserted_record": app_settings_inserted_record},
    }
    return res


async def put_app_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAppSettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    ocr_language: str = raw_data.ocr_language
    camera_resolution: str = raw_data.camera_resolution
    auto_capture: Union[int, float] = raw_data.auto_capture
    default_export_format: str = raw_data.default_export_format
    storage_used_bytes: Union[int, float] = raw_data.storage_used_bytes
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AppSettings)
    query = query.filter(and_(models.AppSettings.id == id))
    app_settings_edited_record = query.first()

    if app_settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "auto_capture": auto_capture,
            "ocr_language": ocr_language,
            "updated_at_dt": updated_at_dt,
            "camera_resolution": camera_resolution,
            "storage_used_bytes": storage_used_bytes,
            "default_export_format": default_export_format,
        }.items():
            setattr(app_settings_edited_record, key, value)

        db.commit()

        db.refresh(app_settings_edited_record)

        app_settings_edited_record = (
            app_settings_edited_record.to_dict()
            if hasattr(app_settings_edited_record, "to_dict")
            else vars(app_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_edited_record": app_settings_edited_record},
    }
    return res


async def delete_app_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppSettings)
    query = query.filter(and_(models.AppSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        app_settings_deleted = record_to_delete.to_dict()
    else:
        app_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_deleted": app_settings_deleted},
    }
    return res


async def get_contacts(
    request: Request,
    db: Session,
):

    query = db.query(models.Contacts)

    contacts_all = query.all()
    contacts_all = (
        [new_data.to_dict() for new_data in contacts_all]
        if contacts_all
        else contacts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_all": contacts_all},
    }
    return res


async def get_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Contacts)
    query = query.filter(and_(models.Contacts.id == id))

    contacts_one = query.first()

    contacts_one = (
        (
            contacts_one.to_dict()
            if hasattr(contacts_one, "to_dict")
            else vars(contacts_one)
        )
        if contacts_one
        else contacts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_one": contacts_one},
    }
    return res


async def post_contacts(
    request: Request,
    db: Session,
    raw_data: schemas.PostContacts,
):
    user_id: Union[int, float] = raw_data.user_id
    scan_id: Union[int, float] = raw_data.scan_id
    first_name: str = raw_data.first_name
    last_name: str = raw_data.last_name
    job_title: str = raw_data.job_title
    company: str = raw_data.company
    website: str = raw_data.website
    address: str = raw_data.address
    notes: str = raw_data.notes
    card_image_data_url: str = raw_data.card_image_data_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "notes": notes,
        "address": address,
        "company": company,
        "scan_id": scan_id,
        "user_id": user_id,
        "website": website,
        "job_title": job_title,
        "last_name": last_name,
        "first_name": first_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "card_image_data_url": card_image_data_url,
    }
    new_contacts = models.Contacts(**record_to_be_added)
    db.add(new_contacts)
    db.commit()
    db.refresh(new_contacts)
    contacts_inserted_record = new_contacts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_inserted_record": contacts_inserted_record},
    }
    return res


async def put_contacts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContactsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    scan_id: Union[int, float] = raw_data.scan_id
    first_name: str = raw_data.first_name
    last_name: str = raw_data.last_name
    job_title: str = raw_data.job_title
    company: str = raw_data.company
    website: str = raw_data.website
    address: str = raw_data.address
    notes: str = raw_data.notes
    card_image_data_url: str = raw_data.card_image_data_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Contacts)
    query = query.filter(and_(models.Contacts.id == id))
    contacts_edited_record = query.first()

    if contacts_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "address": address,
            "company": company,
            "scan_id": scan_id,
            "user_id": user_id,
            "website": website,
            "job_title": job_title,
            "last_name": last_name,
            "first_name": first_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "card_image_data_url": card_image_data_url,
        }.items():
            setattr(contacts_edited_record, key, value)

        db.commit()

        db.refresh(contacts_edited_record)

        contacts_edited_record = (
            contacts_edited_record.to_dict()
            if hasattr(contacts_edited_record, "to_dict")
            else vars(contacts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_edited_record": contacts_edited_record},
    }
    return res


async def delete_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Contacts)
    query = query.filter(and_(models.Contacts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        contacts_deleted = record_to_delete.to_dict()
    else:
        contacts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_deleted": contacts_deleted},
    }
    return res


async def put_contact_emails_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContactEmailsId,
):
    id: str = raw_data.id
    contact_id: Union[int, float] = raw_data.contact_id
    email_address: str = raw_data.email_address
    label: str = raw_data.label
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.ContactEmails)
    query = query.filter(and_(models.ContactEmails.id == id))
    contact_emails_edited_record = query.first()

    if contact_emails_edited_record:
        for key, value in {
            "id": id,
            "label": label,
            "contact_id": contact_id,
            "sort_order": sort_order,
            "email_address": email_address,
        }.items():
            setattr(contact_emails_edited_record, key, value)

        db.commit()

        db.refresh(contact_emails_edited_record)

        contact_emails_edited_record = (
            contact_emails_edited_record.to_dict()
            if hasattr(contact_emails_edited_record, "to_dict")
            else vars(contact_emails_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_emails_edited_record": contact_emails_edited_record},
    }
    return res


async def delete_contact_emails_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContactEmails)
    query = query.filter(and_(models.ContactEmails.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        contact_emails_deleted = record_to_delete.to_dict()
    else:
        contact_emails_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_emails_deleted": contact_emails_deleted},
    }
    return res


async def get_scan_field_confidences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ScanFieldConfidences)
    query = query.filter(and_(models.ScanFieldConfidences.id == id))

    scan_field_confidences_one = query.first()

    scan_field_confidences_one = (
        (
            scan_field_confidences_one.to_dict()
            if hasattr(scan_field_confidences_one, "to_dict")
            else vars(scan_field_confidences_one)
        )
        if scan_field_confidences_one
        else scan_field_confidences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_field_confidences_one": scan_field_confidences_one},
    }
    return res


async def post_scan_field_confidences(
    request: Request,
    db: Session,
    raw_data: schemas.PostScanFieldConfidences,
):
    scan_id: Union[int, float] = raw_data.scan_id
    field_name: str = raw_data.field_name
    extracted_value: str = raw_data.extracted_value
    confidence_score: Union[int, float] = raw_data.confidence_score

    record_to_be_added = {
        "scan_id": scan_id,
        "field_name": field_name,
        "extracted_value": extracted_value,
        "confidence_score": confidence_score,
    }
    new_scan_field_confidences = models.ScanFieldConfidences(**record_to_be_added)
    db.add(new_scan_field_confidences)
    db.commit()
    db.refresh(new_scan_field_confidences)
    scan_field_confidences_inserted_record = new_scan_field_confidences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "scan_field_confidences_inserted_record": scan_field_confidences_inserted_record
        },
    }
    return res


async def put_scan_field_confidences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutScanFieldConfidencesId,
):
    id: str = raw_data.id
    scan_id: Union[int, float] = raw_data.scan_id
    field_name: str = raw_data.field_name
    extracted_value: str = raw_data.extracted_value
    confidence_score: Union[int, float] = raw_data.confidence_score

    query = db.query(models.ScanFieldConfidences)
    query = query.filter(and_(models.ScanFieldConfidences.id == id))
    scan_field_confidences_edited_record = query.first()

    if scan_field_confidences_edited_record:
        for key, value in {
            "id": id,
            "scan_id": scan_id,
            "field_name": field_name,
            "extracted_value": extracted_value,
            "confidence_score": confidence_score,
        }.items():
            setattr(scan_field_confidences_edited_record, key, value)

        db.commit()

        db.refresh(scan_field_confidences_edited_record)

        scan_field_confidences_edited_record = (
            scan_field_confidences_edited_record.to_dict()
            if hasattr(scan_field_confidences_edited_record, "to_dict")
            else vars(scan_field_confidences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "scan_field_confidences_edited_record": scan_field_confidences_edited_record
        },
    }
    return res


async def delete_scan_field_confidences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ScanFieldConfidences)
    query = query.filter(and_(models.ScanFieldConfidences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        scan_field_confidences_deleted = record_to_delete.to_dict()
    else:
        scan_field_confidences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_field_confidences_deleted": scan_field_confidences_deleted},
    }
    return res


async def post_export_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostExportLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    contact_id: Union[int, float] = raw_data.contact_id
    export_format: str = raw_data.export_format
    is_batch: Union[int, float] = raw_data.is_batch
    exported_at_dt: str = convert_to_datetime(raw_data.exported_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_batch": is_batch,
        "contact_id": contact_id,
        "export_format": export_format,
        "exported_at_dt": exported_at_dt,
    }
    new_export_logs = models.ExportLogs(**record_to_be_added)
    db.add(new_export_logs)
    db.commit()
    db.refresh(new_export_logs)
    export_logs_inserted_record = new_export_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"export_logs_inserted_record": export_logs_inserted_record},
    }
    return res


async def put_export_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExportLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    contact_id: Union[int, float] = raw_data.contact_id
    export_format: str = raw_data.export_format
    is_batch: Union[int, float] = raw_data.is_batch
    exported_at_dt: str = convert_to_datetime(raw_data.exported_at_dt)

    query = db.query(models.ExportLogs)
    query = query.filter(and_(models.ExportLogs.id == id))
    export_logs_edited_record = query.first()

    if export_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_batch": is_batch,
            "contact_id": contact_id,
            "export_format": export_format,
            "exported_at_dt": exported_at_dt,
        }.items():
            setattr(export_logs_edited_record, key, value)

        db.commit()

        db.refresh(export_logs_edited_record)

        export_logs_edited_record = (
            export_logs_edited_record.to_dict()
            if hasattr(export_logs_edited_record, "to_dict")
            else vars(export_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"export_logs_edited_record": export_logs_edited_record},
    }
    return res


async def delete_export_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExportLogs)
    query = query.filter(and_(models.ExportLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        export_logs_deleted = record_to_delete.to_dict()
    else:
        export_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"export_logs_deleted": export_logs_deleted},
    }
    return res


async def delete_contact_phones_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContactPhones)
    query = query.filter(and_(models.ContactPhones.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        contact_phones_deleted = record_to_delete.to_dict()
    else:
        contact_phones_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_phones_deleted": contact_phones_deleted},
    }
    return res


async def get_scan_records(
    request: Request,
    db: Session,
):

    query = db.query(models.ScanRecords)

    scan_records_all = query.all()
    scan_records_all = (
        [new_data.to_dict() for new_data in scan_records_all]
        if scan_records_all
        else scan_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_records_all": scan_records_all},
    }
    return res


async def get_scan_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ScanRecords)
    query = query.filter(and_(models.ScanRecords.id == id))

    scan_records_one = query.first()

    scan_records_one = (
        (
            scan_records_one.to_dict()
            if hasattr(scan_records_one, "to_dict")
            else vars(scan_records_one)
        )
        if scan_records_one
        else scan_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_records_one": scan_records_one},
    }
    return res


async def post_scan_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostScanRecords,
):
    user_id: Union[int, float] = raw_data.user_id
    image_data_url: str = raw_data.image_data_url
    raw_ocr_text: str = raw_data.raw_ocr_text
    status: str = raw_data.status
    scanned_at_dt: str = convert_to_datetime(raw_data.scanned_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "raw_ocr_text": raw_ocr_text,
        "scanned_at_dt": scanned_at_dt,
        "image_data_url": image_data_url,
    }
    new_scan_records = models.ScanRecords(**record_to_be_added)
    db.add(new_scan_records)
    db.commit()
    db.refresh(new_scan_records)
    scan_records_inserted_record = new_scan_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_records_inserted_record": scan_records_inserted_record},
    }
    return res


async def put_scan_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutScanRecordsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    image_data_url: str = raw_data.image_data_url
    raw_ocr_text: str = raw_data.raw_ocr_text
    status: str = raw_data.status
    scanned_at_dt: str = convert_to_datetime(raw_data.scanned_at_dt)

    query = db.query(models.ScanRecords)
    query = query.filter(and_(models.ScanRecords.id == id))
    scan_records_edited_record = query.first()

    if scan_records_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "raw_ocr_text": raw_ocr_text,
            "scanned_at_dt": scanned_at_dt,
            "image_data_url": image_data_url,
        }.items():
            setattr(scan_records_edited_record, key, value)

        db.commit()

        db.refresh(scan_records_edited_record)

        scan_records_edited_record = (
            scan_records_edited_record.to_dict()
            if hasattr(scan_records_edited_record, "to_dict")
            else vars(scan_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_records_edited_record": scan_records_edited_record},
    }
    return res


async def delete_scan_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ScanRecords)
    query = query.filter(and_(models.ScanRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        scan_records_deleted = record_to_delete.to_dict()
    else:
        scan_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_records_deleted": scan_records_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJwbXVuZGF2aXlhQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogImQ1YzFkYTQ1ZWJlOTQ1YzI4Nzk3MmRlMmU1ZmFkMDZhIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIlByYXNoYW50U29uaSIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MjAyNjAyNSwgImV4cGlyeV90aW1lIjogMTc4MjAyNjAyNX0UN7sud72RpmhNaYuNBWNpNnQ5wi5iOD5th4ZqMjRotvomWFSuEulqN_kGx3Wyiz7rg6XaWJByBn6tNmiyxMgA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_aa618df75bf34fbd919b85137e3d616c",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """Zoab4mecSmjC9XsgoiAsYRyoS2tTcxMowAt29ZdtCn0=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
