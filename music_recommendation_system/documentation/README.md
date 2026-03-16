# 音乐推荐系统

本项目是一个基于Python的音乐推荐系统，融入了可视化分析与音乐数据挖掘功能。

## 技术栈

- **后端**: Python, Flask
- **数据库**: MongoDB
- **前端**: HTML, CSS, JavaScript
- **数据分析**: Pandas, NumPy, Matplotlib, Seaborn
- **推荐算法**: 基于用户行为的协同过滤

## 功能模块

1. **用户行为分析** - 跟踪用户播放、评分、收藏等行为
2. **音乐数据挖掘** - 分析音乐流派、艺术家、流行趋势
3. **推荐算法实现** - 基于协同过滤的个性化推荐
4. **可视化展示** - 数据图表展示分析结果
5. **系统管理** - 用户管理、音乐管理

## 系统角色

- **普通用户**: 可接受音乐推荐，进行音乐播放等操作
- **管理员**: 负责系统维护、数据管理等任务

## 运行环境

- Python 3.6+
- MongoDB 4.0+
- 浏览器兼容性: 谷歌Chrome最新版优先支持

## 部署步骤

### 1. 安装Python环境和必要的库

```bash
pip install flask flask-cors pymongo pandas numpy matplotlib seaborn
```

### 2. 安装并启动MongoDB服务

确保MongoDB服务在本地运行，默认端口27017

### 3. 部署后端服务

```bash
cd backend
python main.py
```

后端服务将在 http://localhost:5000 启动

### 4. 部署前端页面

使用任意静态文件服务器托管frontend目录，例如：

```bash
cd frontend
python -m http.server 8080
```

访问 http://localhost:8080 即可使用系统

## 目录结构

```
music_recommendation_system/
│
├── backend/
│   ├── main.py              # Flask应用入口
│   ├── config.py            # 配置文件
│   ├── models/              # 数据模型
│   │   ├── __init__.py
│   │   ├── user.py          # 用户模型
│   │   ├── music.py         # 音乐模型
│   │   └── user_behavior.py # 用户行为模型
│   ├── views/               # API路由
│   │   ├── __init__.py
│   │   ├── users.py         # 用户相关API
│   │   ├── music.py         # 音乐相关API
│   │   ├── recommendations.py # 推荐API
│   │   └── analysis.py      # 数据分析API
│   └── utils/               # 工具类
│       ├── __init__.py
│       ├── recommendation_engine.py # 推荐引擎
│       └── data_analyzer.py # 数据分析器
│
├── frontend/
│   ├── index.html           # 主页面
│   ├── css/
│   │   └── style.css        # 样式文件
│   ├── js/
│   │   └── app.js           # 前端应用逻辑
│   └── images/              # 图片资源
│
├── data/                    # 数据文件
│
└── documentation/
    └── README.md            # 项目文档
```

## API接口文档

### 用户接口

- `POST /api/users/register` - 用户注册
- `POST /api/users/login` - 用户登录
- `GET /api/users/<user_id>` - 获取用户信息
- `PUT /api/users/<user_id>/preferences` - 更新用户偏好

### 音乐接口

- `GET /api/music` - 获取音乐列表
- `GET /api/music/<music_id>` - 获取音乐详情
- `POST /api/music` - 添加音乐
- `PUT /api/music/<music_id>` - 更新音乐
- `DELETE /api/music/<music_id>` - 删除音乐
- `GET /api/music/genres` - 获取流派列表
- `POST /api/music/<music_id>/play` - 记录播放
- `POST /api/music/<music_id>/rate` - 评分

### 推荐接口

- `GET /api/recommendations/<user_id>` - 获取个性化推荐
- `GET /api/recommendations/similar/<music_id>` - 获取相似音乐
- `GET /api/recommendations/popular` - 获取热门音乐
- `GET /api/recommendations/trending` - 获取流行趋势

### 数据分析接口

- `GET /api/analysis/overview` - 获取概览统计
- `GET /api/analysis/genre-distribution` - 流派分布
- `GET /api/analysis/user-activity` - 用户活动趋势
- `GET /api/analysis/top-artists` - 热门艺术家
- `GET /api/analysis/listening-patterns` - 收听时段分布
- `GET /api/analysis/chart/<chart_type>` - 获取图表

## 推荐算法说明

系统采用基于物品的协同过滤算法：

1. 构建用户-物品评分矩阵
2. 计算物品之间的相似度
3. 基于用户历史行为和物品相似度生成推荐

评分权重：
- 播放: +1分
- 收藏: +2分
- 喜欢: +3分
- 评分: 1-5分

## 数据分析功能

系统提供以下数据分析功能：

1. **概览统计** - 用户数、音乐数、播放量、平均评分
2. **流派分布** - 各流派音乐占比饼图
3. **用户活动趋势** - 指定时间范围内的用户活动折线图
4. **热门艺术家** - 播放量最高的艺术家排行
5. **收听时段分布** - 24小时收听热度分布

## 开发说明

### 添加测试数据

可以使用以下Python脚本添加测试数据：

```python
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime

client = MongoClient('localhost', 27017)
db = client['music_recommendation']

# 添加测试音乐
db.music.insert_many([
    {
        'title': '测试音乐1',
        'artist': '艺术家A',
        'genre': '流行',
        'play_count': 100,
        'rating': 4.5
    },
    # ... 更多音乐
])
```

### 自定义推荐算法

可以在 `utils/recommendation_engine.py` 中修改推荐算法逻辑，例如：

- 调整评分权重
- 添加基于内容的推荐
- 实现混合推荐策略

## 许可证

MIT License
