from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase, relationship

class Base(DeclarativeBase):
    create_time: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)
    update_time: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)

class User(Base):
    __tablename__ = "register"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    # 一个用户可以有多条会话，设置级联删除，当用户被删除时相关会话也会被自动删除。
    # 这里的引号是因为 RagConversation 类还没完全定义完，属于前向引用
    # 这行代码不是建表字段，而是在 Python 对象上加一个“关联属性”
    rag_conversations: Mapped[list["RagConversation"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )


class RagConversation(Base):
    __tablename__ = "rag_conversations"

    # 一条会话属于一个用户，会挂很多条消息。
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    # 外键关联到用户表，nullable=False 保证每条会话都必须关联一个用户，index=True 提升查询性能。
    user_id: Mapped[int] = mapped_column(ForeignKey("register.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, default="新建对话")
    # 当消息很多时，前面的内容可以压缩成摘要，后面继续对话时就不用把全部历史都塞给模型
    conversation_summary: Mapped[str] = mapped_column(Text, nullable=False, default="")
    # 摘要的最后更新时间，方便前端判断是否需要更新显示的摘要内容。
    summary_updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    user: Mapped["User"] = relationship(back_populates="rag_conversations")
    messages: Mapped[list["RagMessage"]] = relationship(
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="RagMessage.create_time",
    )


class RagMessage(Base):
    __tablename__ = "rag_messages"

    # 每条消息都归属于某个会话，role 用来区分 user / assistant。
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    conversation_id: Mapped[str] = mapped_column(
        ForeignKey("rag_conversations.id"),
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False, default="")
    references_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    conversation: Mapped["RagConversation"] = relationship(back_populates="messages")
