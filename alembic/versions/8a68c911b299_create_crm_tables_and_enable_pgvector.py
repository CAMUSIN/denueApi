"""create_crm_tables_and_enable_pgvector

Revision ID: 8a68c911b299
Revises: 
Create Date: 2025-12-17 22:03:03.950507

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB


# revision identifiers, used by Alembic.
revision: str = '8a68c911b299'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Enable extensions
    # op.execute('CREATE EXTENSION IF NOT EXISTS vector')  # Skip for now - requires pgvector image
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
    
    # Users table
    op.create_table(
        'users',
        sa.Column('id', UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('email', sa.String(255), unique=True, nullable=False),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('full_name', sa.String(255)),
        sa.Column('is_active', sa.Boolean(), server_default='true'),
        sa.Column('is_superuser', sa.Boolean(), server_default='false'),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP, server_default=sa.text('NOW()'))
    )
    op.create_index('idx_users_email', 'users', ['email'])
    
    # CRM Leads table (FK to denue_establecimiento will be added later when data is loaded)
    op.create_table(
        'crm_leads',
        sa.Column('id', UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('establecimiento_id', sa.String(50)),  # FK removed for now
        sa.Column('user_id', UUID(as_uuid=True), sa.ForeignKey('users.id')),
        sa.Column('status', sa.String(50), server_default='new'),
        sa.Column('priority', sa.String(20), server_default='medium'),
        sa.Column('tags', ARRAY(sa.Text)),
        sa.Column('notes', sa.Text),
        sa.Column('assigned_to', UUID(as_uuid=True), sa.ForeignKey('users.id')),
        sa.Column('last_contact_date', sa.TIMESTAMP),
        sa.Column('next_followup_date', sa.TIMESTAMP),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP, server_default=sa.text('NOW()'))
    )
    op.create_index('idx_crm_leads_user', 'crm_leads', ['user_id'])
    op.create_index('idx_crm_leads_status', 'crm_leads', ['status'])
    op.create_index('idx_crm_leads_establecimiento', 'crm_leads', ['establecimiento_id'])
    
    # Scraped websites table (FK to denue_establecimiento will be added later)
    op.create_table(
        'scraped_websites',
        sa.Column('id', UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('establecimiento_id', sa.String(50)),  # FK removed for now
        sa.Column('url', sa.Text, nullable=False),
        sa.Column('scrape_date', sa.TIMESTAMP, server_default=sa.text('NOW()')),
        sa.Column('status', sa.String(50), server_default='pending'),
        
        # Content
        sa.Column('title', sa.Text),
        sa.Column('description', sa.Text),
        sa.Column('content_markdown', sa.Text),
        sa.Column('meta_keywords', ARRAY(sa.Text)),
        
        # AI extracted
        sa.Column('ai_extracted_services', ARRAY(sa.Text)),
        sa.Column('ai_business_description', sa.Text),
        sa.Column('ai_target_market', sa.Text),
        sa.Column('ai_pain_points', ARRAY(sa.Text)),
        sa.Column('ai_tech_stack', ARRAY(sa.Text)),
        sa.Column('ai_competitors', ARRAY(sa.Text)),
        
        # Contacts
        sa.Column('found_emails', ARRAY(sa.Text)),
        sa.Column('found_phones', ARRAY(sa.Text)),
        sa.Column('social_media_links', JSONB),
        
        # Technical
        sa.Column('has_ecommerce', sa.Boolean),
        sa.Column('cms_detected', sa.String(100)),
        sa.Column('ssl_enabled', sa.Boolean),
        sa.Column('mobile_friendly', sa.Boolean),
        sa.Column('page_load_time_ms', sa.Integer),
        
        # Vector embedding - will be added later when pgvector is available
        # sa.Column('content_embedding', sa.String),
        
        sa.Column('error_message', sa.Text),
        sa.Column('retry_count', sa.Integer, server_default='0'),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP, server_default=sa.text('NOW()'))
    )
    op.create_index('idx_scraped_websites_establecimiento', 'scraped_websites', ['establecimiento_id'])
    op.create_index('idx_scraped_websites_status', 'scraped_websites', ['status'])
    
    # Add vector column and index using raw SQL - SKIP FOR NOW (requires pgvector extension)
    # op.execute('ALTER TABLE scraped_websites ALTER COLUMN content_embedding TYPE vector(1536) USING content_embedding::vector(1536)')
    # op.execute('CREATE INDEX idx_scraped_websites_embedding ON scraped_websites USING ivfflat (content_embedding vector_cosine_ops) WITH (lists = 100)')
    
    # AI interactions log
    op.create_table(
        'ai_interactions',
        sa.Column('id', UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('user_id', UUID(as_uuid=True), sa.ForeignKey('users.id')),
        sa.Column('establecimiento_id', sa.String(50)),
        sa.Column('interaction_type', sa.String(50)),
        sa.Column('provider', sa.String(50)),
        sa.Column('model', sa.String(100)),
        sa.Column('prompt_text', sa.Text),
        sa.Column('response_text', sa.Text),
        sa.Column('prompt_tokens', sa.Integer),
        sa.Column('completion_tokens', sa.Integer),
        sa.Column('total_cost', sa.Numeric(10, 6)),
        sa.Column('success', sa.Boolean, server_default='true'),
        sa.Column('error_message', sa.Text),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.text('NOW()'))
    )
    op.create_index('idx_ai_interactions_user', 'ai_interactions', ['user_id'])
    op.create_index('idx_ai_interactions_type', 'ai_interactions', ['interaction_type'])
    op.create_index('idx_ai_interactions_date', 'ai_interactions', ['created_at'])
    
    # Email campaigns
    op.create_table(
        'email_campaigns',
        sa.Column('id', UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('user_id', UUID(as_uuid=True), sa.ForeignKey('users.id')),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('subject_template', sa.Text),
        sa.Column('body_template', sa.Text),
        sa.Column('status', sa.String(50), server_default='draft'),
        sa.Column('target_filters', JSONB),
        sa.Column('total_recipients', sa.Integer, server_default='0'),
        sa.Column('emails_sent', sa.Integer, server_default='0'),
        sa.Column('emails_opened', sa.Integer, server_default='0'),
        sa.Column('emails_clicked', sa.Integer, server_default='0'),
        sa.Column('scheduled_at', sa.TIMESTAMP),
        sa.Column('started_at', sa.TIMESTAMP),
        sa.Column('completed_at', sa.TIMESTAMP),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP, server_default=sa.text('NOW()'))
    )
    
    # Campaign recipients (FK to denue_establecimiento will be added later)
    op.create_table(
        'campaign_recipients',
        sa.Column('id', UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('campaign_id', UUID(as_uuid=True), sa.ForeignKey('email_campaigns.id', ondelete='CASCADE')),
        sa.Column('establecimiento_id', sa.String(50)),  # FK removed for now
        sa.Column('email', sa.String(255)),
        sa.Column('personalized_subject', sa.Text),
        sa.Column('personalized_body', sa.Text),
        sa.Column('status', sa.String(50), server_default='pending'),
        sa.Column('sent_at', sa.TIMESTAMP),
        sa.Column('opened_at', sa.TIMESTAMP),
        sa.Column('clicked_at', sa.TIMESTAMP),
        sa.Column('error_message', sa.Text),
        sa.Column('created_at', sa.TIMESTAMP, server_default=sa.text('NOW()'))
    )
    op.create_index('idx_campaign_recipients_campaign', 'campaign_recipients', ['campaign_id'])
    op.create_index('idx_campaign_recipients_status', 'campaign_recipients', ['status'])
    
    # Scraping jobs queue
    op.create_table(
        'scraping_jobs',
        sa.Column('id', UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('user_id', UUID(as_uuid=True), sa.ForeignKey('users.id')),
        sa.Column('establecimiento_id', sa.String(50)),
        sa.Column('url', sa.Text, nullable=False),
        sa.Column('priority', sa.Integer, server_default='5'),
        sa.Column('status', sa.String(50), server_default='queued'),
        sa.Column('job_type', sa.String(50)),
        sa.Column('config', JSONB),
        sa.Column('result_id', UUID(as_uuid=True), sa.ForeignKey('scraped_websites.id')),
        sa.Column('error_message', sa.Text),
        sa.Column('queued_at', sa.TIMESTAMP, server_default=sa.text('NOW()')),
        sa.Column('started_at', sa.TIMESTAMP),
        sa.Column('completed_at', sa.TIMESTAMP),
        sa.Column('retry_count', sa.Integer, server_default='0')
    )
    op.create_index('idx_scraping_jobs_status', 'scraping_jobs', ['status'])
    op.create_index('idx_scraping_jobs_priority', 'scraping_jobs', ['priority'], postgresql_using='btree')


def downgrade() -> None:
    """Downgrade schema."""
    # Drop tables in reverse order
    op.drop_index('idx_scraping_jobs_priority')
    op.drop_index('idx_scraping_jobs_status')
    op.drop_table('scraping_jobs')
    
    op.drop_index('idx_campaign_recipients_status')
    op.drop_index('idx_campaign_recipients_campaign')
    op.drop_table('campaign_recipients')
    op.drop_table('email_campaigns')
    
    op.drop_index('idx_ai_interactions_date')
    op.drop_index('idx_ai_interactions_type')
    op.drop_index('idx_ai_interactions_user')
    op.drop_table('ai_interactions')
    
    op.execute('DROP INDEX IF EXISTS idx_scraped_websites_embedding')
    op.drop_index('idx_scraped_websites_status')
    op.drop_index('idx_scraped_websites_establecimiento')
    op.drop_table('scraped_websites')
    
    op.drop_index('idx_crm_leads_establecimiento')
    op.drop_index('idx_crm_leads_status')
    op.drop_index('idx_crm_leads_user')
    op.drop_table('crm_leads')
    
    op.drop_index('idx_users_email')
    op.drop_table('users')

