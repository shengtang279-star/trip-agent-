# FastAPI ORM 使用说明

本文档根据 B 站课程 `BV1zV2QBtE39` 的 ORM 章节整理，严格按第 17-29 节的讲解顺序组织：

| 分 P | 标题 |
| --- | --- |
| 17 | FastAPI进阶-ORM简介及安装 |
| 18 | FastAPI进阶-ORM-建表 |
| 19 | FastAPI进阶-ORM-在路由中使用ORM |
| 20 | FastAPI进阶-ORM操作数据-查询数据 |
| 21 | FastAPI进阶-ORM操作数据-条件查询-比较判断 |
| 22 | FastAPI进阶-ORM操作数据-条件查询-模糊&与非&包含 |
| 23 | FastAPI进阶-ORM操作数据-聚合查询 |
| 24 | FastAPI进阶-ORM操作数据-分页查询 |
| 25 | FastAPI进阶-ORM操作数据-查询总结 |
| 26 | FastAPI进阶-ORM操作数据-新增数据 |
| 27 | FastAPI进阶-ORM操作数据-更新数据 |
| 28 | FastAPI进阶-ORM操作数据-删除数据 |
| 29 | FastAPI进阶-ORM总结 |

说明：课程使用 SQLAlchemy ORM 思路讲解。本文档的代码示例按你当前项目结构调整到 `backend_ts/app/orm/` 目录下，便于后续直接接入注册功能。

---

## 17. ORM 简介及安装

ORM 是 `Object Relational Mapping`，对象关系映射。

在数据库里，数据以“表、行、列”的方式存在。在 Python 代码里，数据通常以“类、对象、属性”的方式存在。ORM 的作用就是把这两者对应起来。

例如数据库有一张用户表：

```text
user
id | email          | password
1  | test@qq.com    | xxxxxx
```

在 Python 里可以对应成：

```py
user = User(id=1, email="test@qq.com", password="xxxxxx")
```

ORM 的好处是：你可以通过 Python 对象去操作数据库，减少手写 SQL。

### 安装依赖

课程 ORM 主线需要 SQLAlchemy。你当前如果连接 MySQL，还需要 MySQL 驱动。

```bash
pip install sqlalchemy pymysql
```

如果后续要做数据库迁移，再安装：

```bash
pip install alembic
```

---

## 18. ORM 建表

建表主要包含三步：

1. 创建数据库连接 `engine`
2. 定义 ORM 基类 `Base`
3. 定义模型类并调用 `create_all`

你当前已经在写：

[database.py](F:/智能旅行助手/helloagents-trip-planner/backend_ts/app/orm/database.py)

[model.py](F:/智能旅行助手/helloagents-trip-planner/backend_ts/app/orm/model.py)

建议结构如下。

### database.py

```py
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username="root",
    password="你的密码",
    host="127.0.0.1",
    port=3306,
    database="User",
)

engine = create_engine(DATABASE_URL, echo=True)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
)
```

关键点：

- `URL.create()` 用来拼接数据库连接地址。
- `create_engine()` 创建数据库引擎。
- `echo=True` 会把 SQL 打印出来，适合学习阶段观察 ORM 到底执行了什么 SQL。
- `SessionLocal` 用来创建数据库会话，后续查询、新增、更新、删除都要用它。

### model.py

SQLAlchemy 2.x 推荐写法：

```py
from sqlalchemy import String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
```

字段说明：

- `__tablename__ = "user"`：数据库表名。
- `id`：自增主键。
- `email`：邮箱，唯一且不能为空。
- `password`：密码字段。实际项目建议存 `password_hash`，不要存明文密码。

### 创建表

可以在一个临时脚本或启动阶段调用：

```py
from app.orm.database import engine
from app.orm.model import Base

Base.metadata.create_all(bind=engine)
```

这句会根据 ORM 模型创建数据库表。

注意：必须先导入模型类，否则 SQLAlchemy 不知道有哪些表需要创建。

---

## 19. 在路由中使用 ORM

课程这一节的核心是：在 FastAPI 路由中拿到数据库 Session，然后用 Session 操作 ORM 模型。

建议先封装一个获取 Session 的依赖。

### database.py 增加 get_db

```py
from typing import Generator
from sqlalchemy.orm import Session


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### 在路由中使用

```py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.orm.database import get_db
from app.orm.model import User

router = APIRouter()


@router.get("/users")
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users
```

这里的重点是：

- `Depends(get_db)` 会让 FastAPI 自动创建并关闭 Session。
- `db.query(User)` 表示查询 `User` 这张表。
- `.all()` 表示查询全部数据。

---

## 20. 查询数据

最基础的查询就是查全部、查一个。

### 查询全部

```py
users = db.query(User).all()
```

返回一个列表。

### 查询第一条

```py
user = db.query(User).first()
```

如果表里没有数据，返回 `None`。

### 按主键查询

```py
user = db.query(User).get(1)
```

如果 `id=1` 存在，返回一个 `User` 对象；不存在则返回 `None`。

实际项目中更常见的是用条件查询：

```py
user = db.query(User).filter(User.email == "test@qq.com").first()
```

---

## 21. 条件查询：比较判断

这一节主要是 `filter()` 的比较条件。

### 等于

```py
user = db.query(User).filter(User.email == "test@qq.com").first()
```

### 不等于

```py
users = db.query(User).filter(User.email != "test@qq.com").all()
```

### 大于

```py
users = db.query(User).filter(User.id > 10).all()
```

### 大于等于

```py
users = db.query(User).filter(User.id >= 10).all()
```

### 小于

```py
users = db.query(User).filter(User.id < 10).all()
```

### 小于等于

```py
users = db.query(User).filter(User.id <= 10).all()
```

这些查询最终都会被 ORM 翻译成 SQL 的 `WHERE` 条件。

---

## 22. 条件查询：模糊、与非、包含

这一节主要是更复杂的条件表达式。

### 模糊查询 like

```py
users = db.query(User).filter(User.email.like("%qq.com%")).all()
```

含义：查询邮箱里包含 `qq.com` 的用户。

### 以某个内容开头

```py
users = db.query(User).filter(User.email.like("test%")).all()
```

### 以某个内容结尾

```py
users = db.query(User).filter(User.email.like("%@qq.com")).all()
```

### and 条件

方式一：连续写多个条件。

```py
users = db.query(User).filter(
    User.id > 1,
    User.email.like("%qq.com%"),
).all()
```

方式二：使用 `and_`。

```py
from sqlalchemy import and_

users = db.query(User).filter(
    and_(User.id > 1, User.email.like("%qq.com%"))
).all()
```

### or 条件

```py
from sqlalchemy import or_

users = db.query(User).filter(
    or_(User.email.like("%qq.com%"), User.email.like("%gmail.com%"))
).all()
```

### not 条件

```py
from sqlalchemy import not_

users = db.query(User).filter(
    not_(User.email.like("%qq.com%"))
).all()
```

### in 包含查询

```py
users = db.query(User).filter(User.id.in_([1, 2, 3])).all()
```

对应 SQL 中的：

```sql
WHERE id IN (1, 2, 3)
```

---

## 23. 聚合查询

聚合查询用于统计数据，例如数量、最大值、最小值、平均值。

### count 统计数量

```py
count = db.query(User).count()
```

### 使用 func

```py
from sqlalchemy import func

count = db.query(func.count(User.id)).scalar()
```

### 最大 id

```py
max_id = db.query(func.max(User.id)).scalar()
```

### 最小 id

```py
min_id = db.query(func.min(User.id)).scalar()
```

### 统计示例路由

```py
@router.get("/users/count")
def count_users(db: Session = Depends(get_db)):
    count = db.query(User).count()
    return {"count": count}
```

---

## 24. 分页查询

分页查询的核心是：

- `offset()` 跳过多少条
- `limit()` 取多少条

### 基础分页

```py
page = 1
page_size = 10

users = db.query(User).offset((page - 1) * page_size).limit(page_size).all()
```

第 1 页：

```py
offset(0).limit(10)
```

第 2 页：

```py
offset(10).limit(10)
```

第 3 页：

```py
offset(20).limit(10)
```

### FastAPI 路由示例

```py
@router.get("/users/page")
def page_users(page: int = 1, page_size: int = 10, db: Session = Depends(get_db)):
    users = db.query(User).offset((page - 1) * page_size).limit(page_size).all()
    total = db.query(User).count()

    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "items": users,
    }
```

实际项目里要注意限制 `page_size`，避免一次查太多。

---

## 25. 查询总结

ORM 查询的核心链路可以记成：

```py
db.query(模型类).filter(条件).offset(跳过数量).limit(取出数量).all()
```

常见结尾方法：

| 方法 | 含义 |
| --- | --- |
| `all()` | 返回列表 |
| `first()` | 返回第一条或 None |
| `count()` | 返回数量 |
| `scalar()` | 返回单个值 |

常见条件：

| 写法 | 含义 |
| --- | --- |
| `User.id == 1` | 等于 |
| `User.id > 1` | 大于 |
| `User.email.like("%qq%")` | 模糊查询 |
| `User.id.in_([1, 2, 3])` | 包含 |
| `and_(...)` | 并且 |
| `or_(...)` | 或者 |
| `not_(...)` | 非 |

---

## 26. 新增数据

新增数据的核心是：

1. 创建 ORM 对象
2. `db.add()`
3. `db.commit()`
4. `db.refresh()`

### 示例

```py
new_user = User(
    email="new@qq.com",
    password="123456"
)

db.add(new_user)
db.commit()
db.refresh(new_user)
```

### 注册接口中的新增

```py
@router.post("/register")
def register(email: str, password: str, db: Session = Depends(get_db)):
    user = User(email=email, password=password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
```

你的项目里注册接口已经有 `RegisterData`，所以实际更适合这样：

```py
@register_route.post("/register")
def register(user_data: RegisterData, db: Session = Depends(get_db)):
    user = User(
        email=user_data.email.strip().lower(),
        password=user_data.password,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {
        "success": True,
        "message": "注册成功",
        "data": {"id": user.id, "email": user.email},
    }
```

注意：上面为了贴合课程演示写了 `password`。实际项目中建议改成 `password_hash`。

---

## 27. 更新数据

更新数据的核心是：

1. 先查询对象
2. 修改对象属性
3. `db.commit()`
4. 必要时 `db.refresh()`

### 示例

```py
user = db.query(User).filter(User.id == 1).first()

if user:
    user.email = "updated@qq.com"
    db.commit()
    db.refresh(user)
```

### 更新密码示例

```py
user = db.query(User).filter(User.email == "test@qq.com").first()

if user:
    user.password = "new_password"
    db.commit()
    db.refresh(user)
```

如果查不到对象，应该返回错误响应。

---

## 28. 删除数据

删除数据的核心是：

1. 先查询对象
2. `db.delete()`
3. `db.commit()`

### 示例

```py
user = db.query(User).filter(User.id == 1).first()

if user:
    db.delete(user)
    db.commit()
```

### 删除接口示例

```py
@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"success": False, "message": "用户不存在"}

    db.delete(user)
    db.commit()
    return {"success": True, "message": "删除成功"}
```

---

## 29. ORM 总结

按照课程第 17-29 节，ORM 主线可以总结为：

1. 安装 ORM 库。
2. 配置数据库连接。
3. 定义模型类。
4. 根据模型建表。
5. 在路由中通过 Session 使用 ORM。
6. 掌握查询、条件查询、聚合查询、分页查询。
7. 掌握新增、更新、删除。

对你当前项目来说，下一步最适合落地的是注册用户表：

```text
backend_ts/app/orm/database.py
backend_ts/app/orm/model.py
backend_ts/app/api/routes/register.py
```

建议你当前先实现这条最小链路：

1. `model.py` 定义 `User` 表。
2. `database.py` 创建 `engine` 和 `SessionLocal`。
3. 调用 `Base.metadata.create_all(bind=engine)` 创建表。
4. 在 `/register` 路由中注入 `db: Session = Depends(get_db)`。
5. 查询邮箱是否已存在。
6. 不存在则新增用户并提交。

核心代码流程是：

```py
existing_user = db.query(User).filter(User.email == user_data.email).first()
if existing_user:
    return RegisterResponse(success=False, message="邮箱已注册", data=None)

user = User(email=user_data.email, password=user_data.password)
db.add(user)
db.commit()
db.refresh(user)

return RegisterResponse(success=True, message="注册成功", data={"id": user.id})
```

学习阶段可以先按课程演示把 CRUD 跑通。项目继续往前推进时，建议尽快把 `password` 改成 `password_hash`，避免保存明文密码。
