from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AppSettings(BaseModel):
    user_id: int
    ocr_language: str
    camera_resolution: str
    auto_capture: int
    default_export_format: str
    storage_used_bytes: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None


class ReadAppSettings(BaseModel):
    user_id: int
    ocr_language: str
    camera_resolution: str
    auto_capture: int
    default_export_format: str
    storage_used_bytes: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ContactEmails(BaseModel):
    contact_id: int
    email_address: str
    label: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None


class ReadContactEmails(BaseModel):
    contact_id: int
    email_address: str
    label: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class ContactPhones(BaseModel):
    contact_id: int
    phone_number: str
    label: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None


class ReadContactPhones(BaseModel):
    contact_id: int
    phone_number: str
    label: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class Contacts(BaseModel):
    user_id: int
    scan_id: Optional[Union[int, float]]=None
    first_name: str
    last_name: Optional[str]=None
    job_title: Optional[str]=None
    company: Optional[str]=None
    website: Optional[str]=None
    address: Optional[str]=None
    notes: Optional[str]=None
    card_image_data_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadContacts(BaseModel):
    user_id: int
    scan_id: Optional[Union[int, float]]=None
    first_name: str
    last_name: Optional[str]=None
    job_title: Optional[str]=None
    company: Optional[str]=None
    website: Optional[str]=None
    address: Optional[str]=None
    notes: Optional[str]=None
    card_image_data_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ExportLogs(BaseModel):
    user_id: int
    contact_id: Optional[Union[int, float]]=None
    export_format: str
    is_batch: int
    exported_at_dt: Optional[Any]=None


class ReadExportLogs(BaseModel):
    user_id: int
    contact_id: Optional[Union[int, float]]=None
    export_format: str
    is_batch: int
    exported_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ScanFieldConfidences(BaseModel):
    scan_id: int
    field_name: str
    extracted_value: Optional[str]=None
    confidence_score: int


class ReadScanFieldConfidences(BaseModel):
    scan_id: int
    field_name: str
    extracted_value: Optional[str]=None
    confidence_score: int
    class Config:
        from_attributes = True


class ScanRecords(BaseModel):
    user_id: int
    image_data_url: Optional[str]=None
    raw_ocr_text: Optional[str]=None
    status: str
    scanned_at_dt: Optional[Any]=None


class ReadScanRecords(BaseModel):
    user_id: int
    image_data_url: Optional[str]=None
    raw_ocr_text: Optional[str]=None
    status: str
    scanned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostContactPhones(BaseModel):
    contact_id: int = Field(...)
    phone_number: str = Field(..., max_length=50)
    label: Optional[str]=None
    sort_order: Optional[int]=None

    class Config:
        from_attributes = True



class PutContactPhonesId(BaseModel):
    id: str = Field(..., max_length=100)
    contact_id: int = Field(...)
    phone_number: str = Field(..., max_length=50)
    label: Optional[str]=None
    sort_order: Optional[int]=None

    class Config:
        from_attributes = True



class PostContactEmails(BaseModel):
    contact_id: int = Field(...)
    email_address: str = Field(..., max_length=255)
    label: Optional[str]=None
    sort_order: Optional[int]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAppSettings(BaseModel):
    user_id: int = Field(...)
    ocr_language: str = Field(..., max_length=10)
    camera_resolution: str = Field(..., max_length=10)
    auto_capture: int = Field(...)
    default_export_format: str = Field(..., max_length=10)
    storage_used_bytes: Optional[int]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAppSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    ocr_language: str = Field(..., max_length=10)
    camera_resolution: str = Field(..., max_length=10)
    auto_capture: int = Field(...)
    default_export_format: str = Field(..., max_length=10)
    storage_used_bytes: Optional[int]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostContacts(BaseModel):
    user_id: Union[int, float] = Field(...)
    scan_id: Optional[Union[int, float]]=None
    first_name: str = Field(..., max_length=100)
    last_name: Optional[str]=None
    job_title: Optional[str]=None
    company: Optional[str]=None
    website: Optional[str]=None
    address: Optional[str]=None
    notes: Optional[str]=None
    card_image_data_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutContactsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    scan_id: Optional[Union[int, float]]=None
    first_name: str = Field(..., max_length=100)
    last_name: Optional[str]=None
    job_title: Optional[str]=None
    company: Optional[str]=None
    website: Optional[str]=None
    address: Optional[str]=None
    notes: Optional[str]=None
    card_image_data_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutContactEmailsId(BaseModel):
    id: str = Field(..., max_length=100)
    contact_id: Union[int, float] = Field(...)
    email_address: str = Field(..., max_length=255)
    label: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostScanFieldConfidences(BaseModel):
    scan_id: Union[int, float] = Field(...)
    field_name: str = Field(..., max_length=50)
    extracted_value: Optional[str]=None
    confidence_score: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutScanFieldConfidencesId(BaseModel):
    id: str = Field(..., max_length=100)
    scan_id: Union[int, float] = Field(...)
    field_name: str = Field(..., max_length=50)
    extracted_value: Optional[str]=None
    confidence_score: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostExportLogs(BaseModel):
    user_id: Union[int, float] = Field(...)
    contact_id: Optional[Union[int, float]]=None
    export_format: str = Field(..., max_length=10)
    is_batch: Union[int, float] = Field(...)
    exported_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutExportLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    contact_id: Optional[Union[int, float]]=None
    export_format: str = Field(..., max_length=10)
    is_batch: Union[int, float] = Field(...)
    exported_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostScanRecords(BaseModel):
    user_id: Union[int, float] = Field(...)
    image_data_url: Optional[str]=None
    raw_ocr_text: Optional[str]=None
    status: str = Field(..., max_length=20)
    scanned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutScanRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    image_data_url: Optional[str]=None
    raw_ocr_text: Optional[str]=None
    status: str = Field(..., max_length=20)
    scanned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetContactPhonesIdQueryParams(BaseModel):
    """Query parameter validation for get_contact_phones_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExportLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_export_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetContactEmailsIdQueryParams(BaseModel):
    """Query parameter validation for get_contact_emails_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAppSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_app_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAppSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_app_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetContactsIdQueryParams(BaseModel):
    """Query parameter validation for get_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteContactsIdQueryParams(BaseModel):
    """Query parameter validation for delete_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteContactEmailsIdQueryParams(BaseModel):
    """Query parameter validation for delete_contact_emails_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetScanFieldConfidencesIdQueryParams(BaseModel):
    """Query parameter validation for get_scan_field_confidences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteScanFieldConfidencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_scan_field_confidences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExportLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_export_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteContactPhonesIdQueryParams(BaseModel):
    """Query parameter validation for delete_contact_phones_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetScanRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_scan_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteScanRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_scan_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
