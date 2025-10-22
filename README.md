# FreedomAtRandom

吃饭自由 - 一个随机餐厅推荐系统

## 项目介绍

这是一个基于用户偏好和实时天气的随机餐厅推荐系统。用户可以设置自己的饮食偏好，系统会根据偏好和当前天气情况推荐合适的餐厅。

## 技术栈

- 后端：FastAPI + SQLAlchemy + PostgreSQL
- 前端：微信小程序
- 部署：Docker + Docker Compose

## 项目结构

```
.
├── backend              # 后端代码
│   ├── app              # 应用核心代码
│   │   ├── api          # API路由
│   │   ├── core         # 核心配置和工具
│   │   ├── models       # 数据模型
│   │   ├── schemas      # 数据验证模型
│   │   └── services     # 业务逻辑
│   ├── alembic          # 数据库迁移
│   └── scripts          # 脚本文件
├── frontend             # 前端代码（微信小程序）
└── docs                 # 文档
```

## 开发环境搭建

1. 克隆项目：
   ```bash
   git clone <项目地址>
   ```

2. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```

3. 配置环境变量：
   ```bash
   cp .env.example .env
   # 修改 .env 文件中的配置
   ```

## Docker部署

使用Docker Compose一键部署：

```bash
docker-compose up --build
```

首次部署需要初始化数据库：

```bash
# 进入后端容器
docker-compose exec backend bash

# 执行数据库初始化脚本
python backend/scripts/init_db_docker.py
```

或者使用Alembic进行数据库迁移：

```bash
# 进入后端容器
docker-compose exec backend bash

# 执行Alembic升级
alembic upgrade head
```

## API文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 开发规范

1. 代码风格遵循PEP8
2. 数据库变更需要通过Alembic进行迁移
3. API接口需要有完整的文档说明
4. 重要业务逻辑需要有单元测试

## 目录说明

- [backend](file:///Users/yuanlw/PycharmProjects/FreedomAtRandom/backend): 后端服务
- [frontend](file:///Users/yuanlw/PycharmProjects/FreedomAtRandom/frontend): 微信小程序前端
- [docs](file:///Users/yuanlw/PycharmProjects/FreedomAtRandom/docs): 项目文档

## Features

- **Single User Decision Making**
  - Quick restaurant recommendations based on location
  - Personalized preferences and restrictions
  - Roulette wheel feature for random selection
  - History tracking of past decisions

- **Group Decision Making**
  - Create decision rooms for group voting
  - Real-time voting system
  - Consensus-based recommendations
  - Room expiration after 24 hours

- **Location Services**
  - Automatic location detection
  - Manual location selection
  - Distance-based filtering
  - Nearby restaurant search

## Tech Stack

- **Backend**
  - FastAPI
  - SQLAlchemy
  - PostgreSQL
  - Redis (for caching)
  - Google Maps API

- **Frontend**
  - WeChat Mini Program
  - React (for web version)
  - Redux for state management

## Setup

### Using Docker (Recommended)

1. Clone the repository
2. Run with Docker Compose:
   ```bash
   docker-compose up --build
   ```
   
3. Initialize the database (first time only):
   ```bash
   docker-compose exec backend python backend/scripts/init_db.py
   ```

### Manual Setup

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. Initialize the database:
   ```bash
   alembic upgrade head
   ```

6. Initialize the database (first time only):
   ```bash
   python backend/scripts/init_db.py
   ```

7. Run the development server:
   ```bash
   uvicorn app.main:app --reload
   ```

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Development

- Follow PEP 8 style guidelines
- Use type hints for all function parameters and return values
- Write docstrings for all public functions and classes
- Run tests before committing:
  ```bash
  pytest
  ```

## Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_file.py

# Run with coverage
pytest --cov=app
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

MIT License