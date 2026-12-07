"""create collection and collection dish tables

Revision ID: d312d138a918
Revises: 7d54710399e8
Create Date: 2026-12-03 00:12:25.242873

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# ===== 01 迁移版本标识 =====
# revision：当前迁移编号；down_revision：上一版本编号，用于确定迁移顺序。
revision: str = 'd312d138a918'
down_revision: Union[str, Sequence[str], None] = '7d54710399e8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """升级数据库结构：新增收藏夹表与收藏关联中间表。"""
    # ===== 02 创建收藏夹表 =====
    # op.create_table()：Alembic 操作函数，接收表名、列对象及约束对象。
    op.create_table('collections',
    sa.Column('id', sa.Integer(), nullable=False, comment='收藏夹唯一标识符'),
    sa.Column('name', sa.String(length=255), nullable=False),
    sa.Column('note', sa.Text(), nullable=True),
    sa.Column('user_id', sa.UUID(), nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False, comment='创建时间'),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False, comment='修改时间'),
    sa.ForeignKeyConstraint(['user_id'], ['user.id'], name=op.f('collections_user_id_fkey'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('collections_pkey')),
    # 联合唯一约束：同一用户的收藏夹名称不能重复；不同用户允许同名。
    sa.UniqueConstraint('user_id', 'name', name=op.f('collections_user_id_key'))
    )
    # ===== 03 创建收藏夹与菜品的中间表 =====
    # 每条记录表示一组收藏关系，例如 collection_id=1、dish_id=5。
    # 两个外键均启用 CASCADE；复合主键限制同一组 ID 重复出现。
    op.create_table('collection_dish',
    sa.Column('collection_id', sa.Integer(), nullable=False),
    sa.Column('dish_id', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['collection_id'], ['collections.id'], name=op.f('collection_dish_collection_id_fkey'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['dish_id'], ['dishes.id'], name=op.f('collection_dish_dish_id_fkey'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('collection_id', 'dish_id', name=op.f('collection_dish_pkey')),
    comment='收藏-菜品 中间表'
    )
    # ### end Alembic commands ###


def downgrade() -> None:
    """回退迁移：先删除依赖外键的中间表，再删除收藏夹表。"""
    # op.drop_table()：Alembic 操作函数，按表名删除数据库表及其数据。
    op.drop_table('collection_dish')
    op.drop_table('collections')
    # ### end Alembic commands ###
