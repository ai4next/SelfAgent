"""Alembic 迁移脚本模板"""
"""initial database schema

Revision ID: 001
Revises:
Create Date: 2026-05-10
"""
from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB, DECIMAL

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("open_id", sa.String(128), unique=True),
        sa.Column("union_id", sa.String(128)),
        sa.Column("nickname", sa.String(64), nullable=False),
        sa.Column("avatar_url", sa.String(512)),
        sa.Column("phone", sa.String(20)),
        sa.Column("role", sa.String(20), server_default="user"),
        sa.Column("real_name", sa.String(32)),
        sa.Column("id_card_encrypted", sa.String(255)),
        sa.Column("bio", sa.Text),
        sa.Column("expertise_tags", JSONB, server_default="[]"),
        sa.Column("verified_status", sa.String(20), server_default="pending"),
        sa.Column("verified_at", sa.DateTime(timezone=True)),
        sa.Column("balance", DECIMAL(12, 2), server_default="0"),
        sa.Column("total_income", DECIMAL(12, 2), server_default="0"),
        sa.Column("status", sa.String(20), server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "avatars",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("owner_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("name", sa.String(64), nullable=False),
        sa.Column("avatar_url", sa.String(512)),
        sa.Column("greeting", sa.Text),
        sa.Column("description", sa.Text),
        sa.Column("status", sa.String(20), server_default="building"),
        sa.Column("visibility", sa.String(20), server_default="public"),
        sa.Column("style_profile", JSONB),
        sa.Column("knowledge_stats", JSONB, server_default="{}"),
        sa.Column("pricing_config", JSONB, server_default="{}"),
        sa.Column("stats", JSONB, server_default="{}"),
        sa.Column("system_prompt", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "content_sources",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("avatar_id", UUID(as_uuid=True), sa.ForeignKey("avatars.id"), nullable=False),
        sa.Column("source_type", sa.String(20), nullable=False),
        sa.Column("source_url", sa.String(1024)),
        sa.Column("file_path", sa.String(1024)),
        sa.Column("original_text", sa.Text),
        sa.Column("word_count", sa.Integer),
        sa.Column("duration_secs", sa.Integer),
        sa.Column("metadata", JSONB),
        sa.Column("process_status", sa.String(20), server_default="pending"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "knowledge_chunks",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("avatar_id", UUID(as_uuid=True), sa.ForeignKey("avatars.id"), nullable=False),
        sa.Column("source_id", UUID(as_uuid=True), sa.ForeignKey("content_sources.id")),
        sa.Column("chunk_index", sa.Integer, nullable=False),
        sa.Column("chunk_text", sa.Text, nullable=False),
        sa.Column("token_count", sa.Integer),
        sa.Column("embedding_id", sa.String(64)),
        sa.Column("content_type", sa.String(20)),
        sa.Column("topic_tags", JSONB, server_default="[]"),
        sa.Column("quality_score", sa.Float, server_default="1.0"),
        sa.Column("usage_count", sa.Integer, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "conversations",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("avatar_id", UUID(as_uuid=True), sa.ForeignKey("avatars.id"), nullable=False),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("session_id", sa.String(64), nullable=False),
        sa.Column("user_message", sa.Text, nullable=False),
        sa.Column("ai_response", sa.Text),
        sa.Column("intent", sa.String(32)),
        sa.Column("retrieval_used", sa.Boolean, server_default="false"),
        sa.Column("consistency_score", sa.Float),
        sa.Column("style_deviation", sa.Boolean, server_default="false"),
        sa.Column("needs_review", sa.Boolean, server_default="false"),
        sa.Column("is_paid", sa.Boolean, server_default="false"),
        sa.Column("order_id", UUID(as_uuid=True)),
        sa.Column("user_rating", sa.Integer),
        sa.Column("user_feedback", sa.Text),
        sa.Column("token_usage", JSONB),
        sa.Column("latency_ms", sa.Integer),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "orders",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("order_no", sa.String(32), unique=True, nullable=False),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("avatar_id", UUID(as_uuid=True), sa.ForeignKey("avatars.id"), nullable=False),
        sa.Column("product_type", sa.String(20), nullable=False),
        sa.Column("product_id", UUID(as_uuid=True)),
        sa.Column("product_name", sa.String(128)),
        sa.Column("amount", DECIMAL(10, 2), nullable=False),
        sa.Column("pay_channel", sa.String(20)),
        sa.Column("pay_status", sa.String(20), server_default="pending"),
        sa.Column("pay_time", sa.DateTime(timezone=True)),
        sa.Column("transaction_id", sa.String(64)),
        sa.Column("split_ratio", JSONB, server_default='{"platform": 30, "ip_owner": 70}'),
        sa.Column("split_status", sa.String(20), server_default="pending"),
        sa.Column("split_amount", DECIMAL(10, 2)),
        sa.Column("metadata", JSONB),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "subscriptions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("avatar_id", UUID(as_uuid=True), sa.ForeignKey("avatars.id"), nullable=False),
        sa.Column("plan_type", sa.String(20), nullable=False),
        sa.Column("status", sa.String(20), server_default="active"),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("auto_renew", sa.Boolean, server_default="false"),
        sa.Column("order_id", UUID(as_uuid=True), sa.ForeignKey("orders.id")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("subscriptions")
    op.drop_table("orders")
    op.drop_table("conversations")
    op.drop_table("knowledge_chunks")
    op.drop_table("content_sources")
    op.drop_table("avatars")
    op.drop_table("users")