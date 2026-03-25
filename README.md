# AIoT智能运维系统

## 项目简介

**面向数据中心机房运维场景的轻量级AIoT智能体原型**，实现了完整的”感知-认知-决策-执行”闭环。系统基于RAG知识库，集成了Web服务、设备模拟和控制执行功能，提供智能化的数据中心运维解决方案。

## 系统架构

```
AIoT01/
├── app.py              # 主程序入口
├── agent/
│   └── agent_core.py   # AI智能体核心（GLM-4.5）
├── knowledge/
│   └── rag_core.py     # RAG知识库（ChromaDB）
├── web/
│   ├── web_app.py      # Flask Web服务
│   ├── templates/       # HTML模板
│   └── static/         # 静态资源
├── edge_sim/
│   └── device_sim.py   # 设备模拟器
└── web/control_exec.py # 控制执行器
```

## 核心功能

### 1. 智能问答 (认知)
- 基于GLM-4.5大模型
- RAG知识库增强
- 严格基于参考资料回答
- 支持文档溯源

**知识库包含**：
- GB/T 51314-2018数据中心基础设施运行维护标准
- 数据中心常见故障及处置办法
- 服务器运维手册

### 2. 设备监控 (感知)
- 服务器状态监控（CPU、内存、温度）
- UPS电源监控
- 环境监测（温湿度、烟感）
- 实时状态更新
- 告警机制

### 3. 设备控制 (执行)
- 服务器启停控制
- UPS切换操作
- 环境参数调节
- 控制命令执行
- 执行历史记录

### 4. Web界面 (交互)
- 响应式Web界面
- 实时数据展示
- 智能问答交互
- 设备控制面板
- 系统状态监控

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 启动系统
```bash
python app.py
```

### 3. 访问系统
打开浏览器访问：http://localhost:5000

## 使用说明

### 智能问答
1. 点击”智能问答”
2. 输入运维相关问题
3. 查看AI回答和参考资料

### 设备监控
1. 主页显示设备概览
2. 可查看各设备详细状态
3. 支持实时数据刷新

### 设备控制
1. 通过API或Web界面发送控制命令
2. 支持的操作：
   - 服务器：启动、停止、重启
   - UPS：切换电源、自检
   - 空调：调节温度、湿度

## API接口

### 问答接口
```
POST /api/chat
Content-Type: application/json

{
    “query”: “UPS电源日常巡检需要检查哪些项目？”
}
```

### 设备状态
```
GET /api/devices
```

### 设备控制
```
POST /api/control
Content-Type: application/json

{
    “device_id”: “server-01”,
    “command”: “server_start”,
    “params”: {
        “action”: “start”
    }
}
```

### 系统统计
```
GET /api/stats
```

## 系统特性

- **高可用性**：模块化设计，易于扩展
- **实时性**：设备状态实时更新
- **可靠性**：基于权威知识库的问答
- **易用性**：直观的Web界面
- **可扩展**：支持添加新设备和功能

## 开发说明

### 添加新设备
1. 在 `edge_sim/device_sim.py` 中继承 `Device` 类
2. 实现 `update_status()` 和 `get_properties()` 方法
3. 在 `DeviceSimulator` 中注册设备

### 添加新控制命令
1. 在 `web/control_exec.py` 中继承 `ControlCommand` 类
2. 实现 `_do_execute()` 方法
3. 在 `ControlExecutor` 中注册命令

## 运行要求

- Python 3.8+
- 4GB+ 内存
- 网络连接（下载模型和文档）

## 许可证

本项目仅供学习和研究使用。