# 🦞 小龙虾助手 - 开发人员使用指南

## 项目概述

小龙虾助手是一个**非侵入式 AI 网页导航与自动化工具**。您只需部署一次后端服务，并在您的前端页面中添加一行 `<script>` 标签，即可让您的网站拥有一个智能助手。用户可以通过自然语言（如“去奖学金申请页面”、“填写用户名 admin，密码 123，然后登录”）来操作网页，无需手动点击和查找。

**主要特性**：
- 🔌 **零侵入集成**：一行代码让任意网页拥有 AI 助手。
- 🧠 **自然语言操控**：支持页面跳转、表单填写、点击、滚动等操作。
- 🌐 **通用后端服务**：一套后端可服务多个不同网站，支持域名白名单和 API 密钥认证。
- 🗺️ **页面地图增强**：通过管理后台上传站点地图，实现一键直达深层页面。
- 🔒 **安全可控**：支持“仅导航模式”，禁止填写、提交等危险操作。
- 💬 **双模式切换**：对话模式（AI 聊天）和网页控制模式（自动执行脚本），用户可自由切换。
- ⚙️ **动态配置**：运行时修改关键参数（白名单、模式、关键词等），**无需重启后端**。
- 🛡️ **后台一键隐藏**：通过 `UPLOAD_ENABLED` 开关，可瞬间关闭整个管理后台入口，有效防止暴力破解和数据泄露。

---

## 架构说明

| 组件 | 描述 | 部署方 |
|------|------|--------|
| **后端服务** | Python Flask 应用，负责大模型调用、安全验证、缓存、地图管理 | 您（开发者） |
| **前端 SDK** | 一个 JavaScript 文件（`crayfish-sdk.js`），提供聊天界面和执行引擎 | 您（嵌入网页） |
| **管理后台** | Web 界面，用于上传和管理页面地图，支持动态配置 | 后端自带 |

**交互流程**：
1. 用户在前端对话框输入指令。
2. 前端将指令 + 当前页面元素快照发送到后端 `/execute` 接口。
3. 后端根据用户选择的模式（对话/控制）处理：
   - **对话模式**：返回自然语言回复。
   - **控制模式**：AI 生成 JavaScript 脚本或从地图匹配直接跳转。
4. 前端执行脚本或显示回复。

---

## 部署后端

### 环境要求

- Python 3.10+
- MySQL 5.7+（或 SQLite 用于测试）
- pip

### 安装步骤

1. **克隆项目**
   ```bash
   git clone https://gitee.com/zeng-huaibin/cray-pilot.git
   cd cray-pilot
   ```

2. **安装 Python 依赖**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. **配置环境变量**  
   项目根目录下已有 `.env` 文件，**直接编辑即可**，无需复制示例。  
   必需配置项（示例）：
   ```env
   HOST=0.0.0.0
   PORT=3000
   DEBUG=False
   SECRET_KEY=your-random-secret-key
   ADMIN_USERNAME=admin
   ADMIN_PASSWORD=admin123
   LLM_BASE_URL=https://api.deepseek.com/v1
   LLM_API_KEY=sk-xxxx
   LLM_MODEL=deepseek-chat
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_NAME=crayfish
   ```

4. **创建动态配置文件**  
   在 `backend/` 目录下创建 `dynamic_config.yaml`，内容如下（可自定义）：
   ```yaml
   # 动态配置，修改后5秒内自动生效，无需重启后端
   ALLOWED_ORIGINS: ["http://localhost:5500", "http://127.0.0.1:5500"]
   API_SECRET: "your-api-secret"
   ENABLE_API_SECRET: true
   MODE: "full"
   NAVIGATION_FORBIDDEN_KEYWORDS: ["填写","输入","提交","登录","注册","设置","修改","删除","上传","保存"]
   UPLOAD_ENABLED: false   # 当为 false 时，整个管理后台（/admin/*）返回 404，完全隐藏
   ```

5. **初始化数据库**  
   创建数据库并导入表结构（项目提供 `other/crayfish.sql`）：
   ```sql
   CREATE DATABASE crayfish CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   USE crayfish;
   SOURCE /path/to/other/crayfish.sql;
   ```
   或使用命令行：
   ```bash
   mysql -u root -p crayfish < other/crayfish.sql
   ```

6. **准备前端 SDK**  
   您可以直接使用预打包的 `frontend/sdk/crayfish-sdk.js`。如需修改源码，请进入 `frontend` 目录执行：
   ```bash
   npm install
   npm run build
   ```

7. **启动后端**
   ```bash
   python app.py
   ```
   看到 `Running on http://127.0.0.1:3000` 即表示成功。

---

## 前端集成

### 引入 SDK

在您的网页 `<head>` 或 `</body>` 前添加：

```html
<!-- 全局配置 -->
<script>
    window.__crayfishConfig = {
        backend: "http://你的后端地址:3000/execute",
        apiSecret: "你的API_SECRET"   // 必须与 dynamic_config.yaml 中的 API_SECRET 一致
    };
</script>
<script src="http://你的后端地址:3000/crayfish-sdk.js" defer></script>
```

或使用 `data-*` 属性：
```html
<script src="http://你的后端地址:3000/crayfish-sdk.js"
        data-backend="http://你的后端地址:3000/execute"
        data-api-secret="你的API_SECRET"></script>
```

### 配置说明

| 参数 | 说明 | 必需 |
|------|------|------|
| `backend` | 后端 `/execute` 接口地址 | ✅ |
| `apiSecret` | 与 `dynamic_config.yaml` 中的 `API_SECRET` 一致 | ✅ |

> **注意**：不再需要配置 `pagesUrl`，页面地图统一由管理后台上传，后端会根据请求来源自动匹配。

### 示例页面

```html
<!DOCTYPE html>
<html>
<head>
    <title>我的网站</title>
    <script>
        window.__crayfishConfig = {
            backend: "http://localhost:3000/execute",
            apiSecret: "your-api-secret"
        };
    </script>
    <script src="http://localhost:3000/crayfish-sdk.js" defer></script>
</head>
<body>
    <h1>欢迎使用小龙虾助手</h1>
    <p>试试说“去关于我们页面”或“填写用户名 test”。</p>
</body>
</html>
```

---

## 管理后台与动态配置

### 重要前提：使用导航功能必须先上传地图

小龙虾助手的**核心导航能力（一键直达深层页面）依赖您上传的页面地图**。如果未上传地图，用户输入“去奖学金申请页面”等指令时，AI 只能基于当前页面的链接进行匹配，可能无法准确跳转或需要多步操作。因此，**建议您在上线前至少上传一份包含主要页面路径的地图文件**。

### 后台访问与安全隐藏

后端启动后，管理后台默认地址为 `http://你的后端地址:3000/admin/login`。  
您可以通过 `dynamic_config.yaml` 中的 **`UPLOAD_ENABLED`** 开关控制整个后台的可见性：

- **当 `UPLOAD_ENABLED: false` 时**：所有 `/admin/*` 请求返回 HTTP 404，管理后台完全隐藏，攻击者无法探测到后台的存在，**极大增强安全性**。
- **当 `UPLOAD_ENABLED: true` 时**：管理后台恢复正常访问，您可登录并进行地图管理。

> **最佳实践**：日常保持 `UPLOAD_ENABLED: false`；需要添加或修改地图时，临时改为 `true`，操作完成后立即改回 `false`。修改后 **5 秒内自动生效，无需重启后端**。

**登录凭证**：
- 用户名：`.env` 中的 `ADMIN_USERNAME`（默认 `admin`）
- 密码：`.env` 中的 `ADMIN_PASSWORD`（默认 `admin123`）

### 上传页面地图（必读）

为了让用户自然语言直达深层页面，您**必须**上传站点地图 JSON 文件。格式如下：

```json
{
  "pages": [
    {
      "url": "/about",
      "title": "关于我们",
      "keywords": ["关于", "公司介绍", "about"]
    },
    {
      "url": "/scholarship/apply",
      "title": "奖学金申请",
      "keywords": ["奖学金", "申请", "资助"]
    }
  ]
}
```

上传时填写您的网站域名（**必须与前端页面的 Origin 完全一致**，例如 `example.com` 或 `127.0.0.1:5500`）。上传后，用户说“奖学金”就能自动跳转到对应 URL。

> **注意**：如果您不上传地图，AI 仍可通过分析当前页面链接尝试导航，但成功率较低，且无法处理深层页面。**强烈建议上传完整地图以获得最佳体验**。

### 动态配置管理（运行时生效）

后台提供「动态配置」页面，可在线修改以下参数，**所有修改在 5 秒内自动生效，无需重启后端**：

| 参数 | 说明 |
|------|------|
| `ALLOWED_ORIGINS` | CORS 白名单（数组），支持动态添加/删除域名 |
| `API_SECRET` | 前后端共享密钥 |
| `ENABLE_API_SECRET` | 是否启用密钥验证 |
| `MODE` | 运行模式（`full` / `navigation_only`） |
| `NAVIGATION_FORBIDDEN_KEYWORDS` | 导航模式禁止的关键词 |
| `UPLOAD_ENABLED` | 是否开启管理后台（同时控制后台可见性） |

> **动态更新的价值**：无需因修改白名单、切换模式、调整关键词而重启后端，业务调整即时生效，避免服务中断。

### 管理站点

后台列表支持编辑、删除、重新上传地图。

---

## 高级功能

### 双模式切换

用户可通过聊天窗口顶部的按钮自由切换：

- **💬 对话助手**：自然语言聊天，不执行任何网页操作。
- **🎮 网页控制**：生成并执行脚本，实现跳转、填写、点击等。

默认处于对话模式，当用户输入“去...”、“点击...”等指令时，助手会友好提示切换到控制模式。

### 页面地图格式

```json
{
  "pages": [
    {
      "url": "绝对路径（如 /web1/index.html）",
      "title": "页面标题",
      "keywords": ["关键词1", "关键词2"]
    }
  ]
}
```

- `url`：必须以 `/` 开头，相对于网站根目录。
- `keywords`：用于匹配用户指令，匹配时关键词越长优先级越高。

### 仅导航模式

在 `dynamic_config.yaml` 中将 `MODE` 设为 `navigation_only`，后端会禁止生成任何修改数据的脚本（如 `.value=`、`.submit()` 等），仅允许跳转、点击、滚动，适合高安全要求的场景。

---

## 常见问题

### 1. 为什么用户说“去奖学金申请页面”没有跳转？
**A**: 最常见的原因是您尚未上传该站点的页面地图，或地图中缺少对应页面的关键词。请登录管理后台，为您的域名上传包含正确关键词的 `crayfish-pages.json` 文件。上传后等待 5 秒（动态配置生效时间），再测试导航功能。

### 2. 前端无法连接后端？
- 检查后端是否正常运行（终端输出 `Running on http://127.0.0.1:3000`）。
- 检查 `dynamic_config.yaml` 中的 `ALLOWED_ORIGINS` 是否包含您的前端域名和端口。
- 检查前端配置的 `backend` 地址是否正确。

### 3. 页面地图上传后仍然不生效？
- 确保上传时填写的域名与前端的 `Origin` 完全一致（注意端口）。
- 检查地图 JSON 格式正确，`url` 路径有效。
- 查看后端日志，确认 `Found x pages for domain ...`。

### 4. AI 总是返回“导航模式下无法执行此操作”？
- 当前处于 `navigation_only` 模式，且用户指令涉及填写操作。可改为 `full` 模式或提醒用户切换到控制模式。

### 5. 如何动态修改配置？
- **方法一**：直接编辑 `backend/dynamic_config.yaml`，保存后 5 秒内生效。
- **方法二**：登录管理后台，进入「动态配置」页面在线修改。

### 6. 如何隐藏管理后台？
- 在 `dynamic_config.yaml` 中设置 `UPLOAD_ENABLED: false`，整个后台立即隐藏（返回 404）。需要管理时改为 `true`。

### 7. 更换大模型？
直接修改 `.env` 中的 `LLM_BASE_URL`、`LLM_API_KEY`、`LLM_MODEL` 即可，支持任何 OpenAI 兼容服务（DeepSeek、OpenAI、硅基流动、本地 Ollama）。修改后需要重启后端。

### 8. 前端 SDK 可以托管到 CDN 吗？
可以，将 `frontend/sdk/crayfish-sdk.js` 上传到 CDN，然后在 HTML 中引用该 CDN 地址。

---

## API 参考

### POST `/execute`

**请求**：
```json
{
  "command": "用户指令",
  "snapshot": {
    "url": "当前页面的URL",
    "elements": [{"tag": "BUTTON", "id": "login", "text": "登录"}]
  },
  "mode": "chat" | "control"
}
```

**响应**：
- 对话模式：`{ "type": "message", "content": "回复文本" }`
- 控制模式：`{ "type": "script", "script": "JavaScript 代码" }`
- 错误：`{ "error": "错误信息" }`

### GET `/mode`

返回后端运行模式：
```json
{ "mode": "full" }
```

### GET `/health`

健康检查：
```json
{ "status": "ok" }
```

---

## 支持与反馈

- **项目仓库**：[https://gitee.com/zeng-huaibin/cray-pilot](https://gitee.com/zeng-huaibin/cray-pilot)
- **问题反馈**：请在仓库提交 Issue

祝您使用愉快！🦞