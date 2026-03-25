#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIoT智能运维系统主程序
整合所有模块，提供完整的"感知-认知-决策-执行"闭环
"""

import os
import sys
import time
import signal
import threading
from pathlib import Path
from datetime import datetime

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 导入各模块
from web.web_app import app
from edge_sim.device_sim import DeviceSimulator
from knowledge.rag_core import initialize_knowledge_base
from agent.agent_core import agent

class AIoTSystem:
    """AIoT智能运维系统"""
    def __init__(self):
        self.device_sim = DeviceSimulator()
        self.web_app = app
        self.running = False
        self.start_time = None

        # 注册信号处理
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def initialize(self):
        """系统初始化"""
        print("=" * 50)
        print("AIoT智能运维系统启动中...")
        print("=" * 50)

        # 初始化知识库
        print("\n1. 初始化知识库...")
        initialize_knowledge_base()
        print("   ✓ 知识库初始化完成")

        # 初始化设备模拟器
        print("\n2. 初始化设备模拟器...")
        self.device_sim.start_simulation()
        print("   ✓ 设备模拟器已启动")

        # 等待设备状态稳定
        print("\n3. 等待设备状态稳定...")
        time.sleep(2)

        # 显示系统状态
        self._show_system_status()

    def _show_system_status(self):
        """显示系统状态"""
        print("\n" + "=" * 50)
        print("系统状态")
        print("=" * 50)

        # 数据库状态
        db_stats = agent.get_db_stats()
        print(f"\n📚 知识库:")
        if 'error' in db_stats:
            print(f"   错误: {db_stats['error']}")
        else:
            print(f"   文档数: {db_stats.get('count', 'N/A')}")
            print(f"   集合名: {db_stats.get('name', 'N/A')}")

        # 设备状态
        device_stats = self.device_sim.get_device_stats()
        print(f"\n🖥️  设备状态:")
        print(f"   总设备数: {device_stats['total']}")
        print(f"   在线设备: {device_stats['online']}")
        print(f"   告警设备: {device_stats['alert']}")
        print(f"   离线设备: {device_stats['offline']}")

        # Web服务信息
        print(f"\n🌐 Web服务:")
        print(f"   访问地址: http://localhost:5000")
        print(f"   API文档: http://localhost:5000/api/stats")

    def run(self):
        """运行系统"""
        try:
            # 初始化系统
            self.initialize()

            # 记录启动时间
            self.start_time = datetime.now()
            self.running = True

            print(f"\n🚀 系统启动完成！开始运行时间: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print("\n按 Ctrl+C 停止系统")
            print("-" * 50)

            # 运行Web服务
            self.web_app.run(debug=False, host='0.0.0.0', port=5000)

        except Exception as e:
            print(f"\n❌ 系统运行错误: {str(e)}")
            self.stop()

    def stop(self):
        """停止系统"""
        if not self.running:
            return

        print("\n🛑 正在停止系统...")
        self.running = False

        # 停止设备模拟器
        self.device_sim.stop_simulation()

        # 计算运行时间
        if self.start_time:
            runtime = datetime.now() - self.start_time
            print(f"系统运行时间: {runtime}")

        print("✅ 系统已停止")

    def _signal_handler(self, signum, frame):
        """信号处理器"""
        print(f"\n收到信号 {signum}，正在关闭系统...")
        self.stop()
        sys.exit(0)

def main():
    """主函数"""
    print("AIoT智能运维系统 v1.0")
    print("面向数据中心机房运维的AIoT智能体原型")

    # 创建系统实例
    system = AIoTSystem()

    # 运行系统
    try:
        system.run()
    except KeyboardInterrupt:
        system.stop()
    except Exception as e:
        print(f"\n系统错误: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()