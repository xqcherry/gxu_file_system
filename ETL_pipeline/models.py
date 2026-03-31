from sqlalchemy import Column, String, Text, Date, Boolean, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class FilesSystem(Base):
    __tablename__ = 'files_system'

    fid = Column(String(20), primary_key=True)
    title = Column(Text, nullable=False)
    category = Column(String(50))
    publish_date = Column(Date)
    content_md = Column(Text)
    content_text = Column(Text)
    has_attachment = Column(Boolean, default=False)
    attachment_info = Column(JSONB)
    raw_html_path = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())