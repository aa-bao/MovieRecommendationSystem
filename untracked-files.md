# 未提交文件记录

> 生成时间: 2026-02-11

## Git 状态概览

```
当前分支: main
已修改: 1 个文件
未跟踪: 11 个文件/目录
```

---

## 已修改文件 (M)

| 文件路径 | 状态 |
|---------|------|
| [project_readme.md](project_readme.md) | 已修改但未暂存 |

---

## 未跟踪文件 (??)

### 配置文件

| 文件路径 | 用途 |
|---------|------|
| [frontend/.env](frontend/.env) | 前端环境变量（应忽略，包含敏感信息） |
| [/.mcp.json](.mcp.json) | MCP 服务器配置（MySQL 连接配置） |
| [package.json](package.json) | Node.js 依赖配置 |
| [package-lock.json](package-lock.json) | Node.js 依赖锁定文件 |
| [/node_modules/](node_modules/) | Node.js 依赖包（应忽略） |

### 后端代码文件

| 文件路径 | 用途 |
|---------|------|
| [backend/app/api/v1/user_preference.py](backend/app/api/v1/user_preference.py) | 用户偏好 API 路由 |
| [backend/app/core/content_based.py](backend/app/core/content_based.py) | 基于内容的推荐算法核心逻辑 |
| [backend/app/services/user_preference_service.py](backend/app/services/user_preference_service.py) | 用户偏好服务层 |

### 脚本文件

| 文件路径 | 用途 |
|---------|------|
| [generate-abstract.js](generate-abstract.js) | 生成摘要的 JavaScript 脚本 |

### 文档文件

| 文件路径 | 用途 |
|---------|------|
| [毕业设计论文.docx](毕业设计论文.docx) | 毕业设计论文文档 |
| [毕业设计论文模板.docx](毕业设计论文模板.docx) | 论文模板文件 |

---

## 建议操作

### 应该提交的代码文件

```bash
# 后端代码
git add backend/app/api/v1/user_preference.py
git add backend/app/core/content_based.py
git add backend/app/services/user_preference_service.py

# MCP 配置（如果需要共享）
git add .mcp.json

# 脚本文件
git add generate-abstract.js
git add package.json
```

### 应该忽略的文件

建议将以下路径添加到 `.gitignore`：

```
# Node.js
node_modules/
package-lock.json

# 前端环境变量
frontend/.env

# Word 文档
*.docx
```

### 需要确认的文件

- `project_readme.md` - 需要确认修改内容是否需要提交

---

## 注意事项

1. **敏感信息**: `frontend/.env` 可能包含 API 密钥等敏感信息，不应提交
2. **依赖包**: `node_modules/` 体积大且可重新生成，不应提交
3. **文档**: Word 文档通常不纳入版本控制，建议使用 Markdown 格式