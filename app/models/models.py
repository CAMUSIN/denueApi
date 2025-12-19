from sqlalchemy import Column, String, Boolean, TIMESTAMP, ForeignKey, Text, Integer, Numeric, text
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import declarative_base, relationship
import uuid

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("uuid_generate_v4()"))
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    is_active = Column(Boolean, server_default="true", default=True)
    is_superuser = Column(Boolean, server_default="false", default=False)
    created_at = Column(TIMESTAMP, server_default=text("NOW()"))
    updated_at = Column(TIMESTAMP, server_default=text("NOW()"), onupdate=text("NOW()"))

    # Relationships
    leads = relationship("CRMLead", back_populates="user", foreign_keys="CRMLead.user_id")
    assigned_leads = relationship("CRMLead", back_populates="assigned_user", foreign_keys="CRMLead.assigned_to")
    ai_interactions = relationship("AIInteraction", back_populates="user")
    campaigns = relationship("EmailCampaign", back_populates="user")

class Establecimiento(Base):
    __tablename__ = "denue_establecimiento"

    d_llave = Column(String(50), primary_key=True)
    nom_est = Column(String(255))
    raz_soc = Column(String(255))
    cve_scian = Column(String(10))
    desc_scian = Column(Text)
    estr_poc = Column(String(50))
    tam_empresa = Column(String(50))
    tipovial = Column(String(50))
    nomvial = Column(String(255))
    numext = Column(String(50))
    numint = Column(String(50))
    nomb_asent = Column(String(255))
    tipo_asent = Column(String(50))
    cp = Column(String(10))
    nom_loc = Column(String(255))
    nom_mun = Column(String(255))
    nom_ent = Column(String(255))
    cve_loc = Column(String(10))
    cve_mun = Column(String(10))
    cve_ent = Column(String(10))
    tel_1 = Column(String(50))
    dir_elec_1 = Column(String(255))
    sitio_web = Column(String(255))
    # ... other fields can be added as needed

class CRMLead(Base):
    __tablename__ = "crm_leads"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("uuid_generate_v4()"))
    establecimiento_id = Column(String(50), index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), index=True)
    status = Column(String(50), server_default="new", default="new")
    priority = Column(String(20), server_default="medium", default="medium")
    tags = Column(ARRAY(Text))
    notes = Column(Text)
    assigned_to = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    last_contact_date = Column(TIMESTAMP)
    next_followup_date = Column(TIMESTAMP)
    created_at = Column(TIMESTAMP, server_default=text("NOW()"))
    updated_at = Column(TIMESTAMP, server_default=text("NOW()"), onupdate=text("NOW()"))

    # Relationships
    user = relationship("User", back_populates="leads", foreign_keys=[user_id])
    assigned_user = relationship("User", back_populates="assigned_leads", foreign_keys=[assigned_to])

class ScrapedWebsite(Base):
    __tablename__ = "scraped_websites"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("uuid_generate_v4()"))
    establecimiento_id = Column(String(50))
    url = Column(Text, nullable=False)
    scrape_date = Column(TIMESTAMP, server_default=text("NOW()"))
    status = Column(String(50), server_default="pending")
    title = Column(Text)
    description = Column(Text)
    content_markdown = Column(Text)
    meta_keywords = Column(ARRAY(Text))
    ai_extracted_services = Column(ARRAY(Text))
    ai_business_description = Column(Text)
    ai_target_market = Column(Text)
    ai_pain_points = Column(ARRAY(Text))
    ai_tech_stack = Column(ARRAY(Text))
    ai_competitors = Column(ARRAY(Text))
    found_emails = Column(ARRAY(Text))
    found_phones = Column(ARRAY(Text))
    social_media_links = Column(JSONB)
    has_ecommerce = Column(Boolean)
    cms_detected = Column(String(100))
    ssl_enabled = Column(Boolean)
    mobile_friendly = Column(Boolean)
    page_load_time_ms = Column(Integer)
    error_message = Column(Text)

class AIInteraction(Base):
    __tablename__ = "ai_interactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("uuid_generate_v4()"))
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    interaction_type = Column(String(50))
    provider = Column(String(50))
    model = Column(String(100))
    prompt_text = Column(Text)
    response_text = Column(Text)
    prompt_tokens = Column(Integer)
    completion_tokens = Column(Integer)
    total_cost = Column(Numeric(10, 6))
    created_at = Column(TIMESTAMP, server_default=text("NOW()"))

    user = relationship("User", back_populates="ai_interactions")

class EmailCampaign(Base):
    __tablename__ = "email_campaigns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("uuid_generate_v4()"))
    name = Column(String(255), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    subject_template = Column(Text)
    body_template = Column(Text)
    status = Column(String(50), server_default="draft")
    scheduled_for = Column(TIMESTAMP)
    total_recipients = Column(Integer, default=0)
    emails_sent = Column(Integer, default=0)
    emails_opened = Column(Integer, default=0)
    emails_clicked = Column(Integer, default=0)
    created_at = Column(TIMESTAMP, server_default=text("NOW()"))
    updated_at = Column(TIMESTAMP, server_default=text("NOW()"), onupdate=text("NOW()"))

    user = relationship("User", back_populates="campaigns")
    recipients = relationship("CampaignRecipient", back_populates="campaign")

class CampaignRecipient(Base):
    __tablename__ = "campaign_recipients"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("uuid_generate_v4()"))
    campaign_id = Column(UUID(as_uuid=True), ForeignKey("email_campaigns.id"), nullable=False)
    establecimiento_id = Column(String(50), nullable=False)
    personalized_subject = Column(Text)
    personalized_body = Column(Text)
    sent_at = Column(TIMESTAMP)
    opened_at = Column(TIMESTAMP)
    clicked_at = Column(TIMESTAMP)
    status = Column(String(50), server_default="pending")

    campaign = relationship("EmailCampaign", back_populates="recipients")

class ScrapingJob(Base):
    __tablename__ = "scraping_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("uuid_generate_v4()"))
    url = Column(Text, nullable=False)
    priority = Column(Integer, default=0)
    status = Column(String(50), server_default="pending")
    job_type = Column(String(50))
    config = Column(JSONB)
    result = Column(JSONB)
    error_message = Column(Text)
    created_at = Column(TIMESTAMP, server_default=text("NOW()"))
    started_at = Column(TIMESTAMP)
    completed_at = Column(TIMESTAMP)
