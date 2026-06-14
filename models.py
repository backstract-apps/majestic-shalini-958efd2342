from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AppSettings(Base):
    __tablename__ = "app_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    ocr_language = Column(String)
    camera_resolution = Column(String)
    auto_capture = Column(Integer)
    default_export_format = Column(String)
    storage_used_bytes = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ContactEmails(Base):
    __tablename__ = "contact_emails"

    id = Column(Integer, primary_key=True, autoincrement=True)
    contact_id = Column(Integer)
    email_address = Column(String)
    label = Column(String, nullable=True)
    sort_order = Column(Integer, nullable=True)


class ContactPhones(Base):
    __tablename__ = "contact_phones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    contact_id = Column(Integer)
    phone_number = Column(String)
    label = Column(String, nullable=True)
    sort_order = Column(Integer, nullable=True)


class Contacts(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    scan_id = Column(Integer, nullable=True)
    first_name = Column(String)
    last_name = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    company = Column(String, nullable=True)
    website = Column(String, nullable=True)
    address = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    card_image_data_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ExportLogs(Base):
    __tablename__ = "export_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    contact_id = Column(Integer, nullable=True)
    export_format = Column(String)
    is_batch = Column(Integer)
    exported_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ScanFieldConfidences(Base):
    __tablename__ = "scan_field_confidences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    scan_id = Column(Integer)
    field_name = Column(String)
    extracted_value = Column(String, nullable=True)
    confidence_score = Column(Integer)


class ScanRecords(Base):
    __tablename__ = "scan_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    image_data_url = Column(String, nullable=True)
    raw_ocr_text = Column(String, nullable=True)
    status = Column(String)
    scanned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


