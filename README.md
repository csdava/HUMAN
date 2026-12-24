# 小勇士 · 儿童健康管理系统

基于 Django 的三端协作儿童健康管理系统，包含**儿童端 / 家长端 / 学校端**、手环健康数据同步 API，以及基于 YOLO 的果蔬膳食识别与营养估算。

## 技术栈

- **后端**：Python 3.10+ / Django 4.2+ / SQLite
- **AI 识别**：Ultralytics YOLO（蔬菜、水果双模型）+ ReportLab 健康周报 PDF
- **前端**：Django 模板 + 原生 HTML/CSS/JS

## 快速启动

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动开发服务器（仓库已内置演示数据库 db.sqlite3 和模型权重）
python manage.py runserver
```

浏览器打开 **http://127.0.0.1:8000/** 即可。也可运行 `python start_server.py` 启动。

> 只需体验业务页面时，`ultralytics`（含 torch 等，体积较大）非必需；要试 YOLO 拍照识别再安装即可。

## 体验方式

- 首页可选择身份**注册新账号**：儿童 / 家长 / 教师，登录后自动进入对应端。
- 儿童注册后会生成 6 位绑定码，家长端通过「绑定孩子」输入绑定码关联。
- 已预置演示数据（9 个孩子、食谱、任务、膳食、预警等），可直接登录浏览；数据库均为虚构模拟数据。
- 管理后台：`/admin/`（可用 `python manage.py createsuperuser` 创建管理员）。

## 主要接口

| 分类 | 示例 |
|---|---|
| 三端页面 | `/child/`、`/parent/`、`/school/` |
| YOLO 识别 | `POST /api/yolo/recognize/` |
| 手环健康数据 | `/api/health/sync/`、`/api/health/today/`、`/api/health/history/` |
| 三端对接说明 | `docs/三端协作-家长端对接说明.md` |

## 配置说明

开发演示无需额外配置，开箱即用。生产部署请参照 `.env.example` 设置环境变量：

- `DJANGO_SECRET_KEY`、`DJANGO_DEBUG=False`、`DJANGO_ALLOWED_HOSTS`（关闭 DEBUG 后强制要求）
- `YOLO_VEGETABLE_MODEL_PATH` / `YOLO_FRUIT_MODEL_PATH`：模型权重路径，默认读取 `runs/` 下文件

## 运行测试

```bash
python manage.py check
python manage.py test core
```
