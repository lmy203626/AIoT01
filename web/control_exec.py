from datetime import datetime
import json
import logging
from typing import Dict, Any, List
from pathlib import Path

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('control.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class ControlCommand:
    """控制命令基类"""
    def __init__(self, command: str, description: str):
        self.command = command
        self.description = description
        self.success = False
        self.result = {}
        self.timestamp = datetime.now()
        self.error = None

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行命令"""
        try:
            self.result = self._do_execute(params)
            self.success = True
            logger.info(f"命令执行成功: {self.command}")
            return {
                'success': True,
                'result': self.result,
                'timestamp': self.timestamp.isoformat()
            }
        except Exception as e:
            self.success = False
            self.error = str(e)
            logger.error(f"命令执行失败: {self.command} - {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'timestamp': self.timestamp.isoformat()
            }

    def _do_execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """子类实现具体的执行逻辑"""
        raise NotImplementedError

class ServerControlCommand(ControlCommand):
    """服务器控制命令"""
    def __init__(self):
        super().__init__("server_control", "服务器启停控制")

    def _do_execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        action = params.get('action', '')
        server_id = params.get('server_id', 'server-01')

        if action == 'start':
            return {
                'status': 'started',
                'message': f'服务器 {server_id} 已启动',
                'timestamp': datetime.now().isoformat()
            }
        elif action == 'stop':
            return {
                'status': 'stopped',
                'message': f'服务器 {server_id} 已停止',
                'timestamp': datetime.now().isoformat()
            }
        elif action == 'restart':
            return {
                'status': 'restarted',
                'message': f'服务器 {server_id} 已重启',
                'timestamp': datetime.now().isoformat()
            }
        else:
            raise ValueError(f"不支持的操作: {action}")

class UPSControlCommand(ControlCommand):
    """UPS控制命令"""
    def __init__(self):
        super().__init__("ups_control", "UPS切换控制")

    def _do_execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        action = params.get('action', '')
        ups_id = params.get('ups_id', 'ups-01')

        if action == 'switch_to_battery':
            return {
                'status': 'on_battery',
                'message': f'UPS {ups_id} 已切换到电池供电',
                'remaining_time': '30分钟',
                'timestamp': datetime.now().isoformat()
            }
        elif action == 'switch_to_main':
            return {
                'status': 'on_main',
                'message': f'UPS {ups_id} 已切换到市电',
                'timestamp': datetime.now().isoformat()
            }
        elif action == 'test':
            return {
                'status': 'testing',
                'message': f'UPS {ups_id} 自检完成',
                'result': 'Normal',
                'timestamp': datetime.now().isoformat()
            }
        else:
            raise ValueError(f"不支持的操作: {action}")

class EnvironmentControlCommand(ControlCommand):
    """环境控制命令"""
    def __init__(self):
        super().__init__("environment_control", "环境参数调节")

    def _do_execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        action = params.get('action', '')
        zone = params.get('zone', 'zone-01')
        value = params.get('value', 0)

        if action == 'set_temperature':
            return {
                'status': 'adjusted',
                'zone': zone,
                'temperature': value,
                'message': f'区域 {zone} 温度设置为 {value}°C',
                'timestamp': datetime.now().isoformat()
            }
        elif action == 'set_humidity':
            return {
                'status': 'adjusted',
                'zone': zone,
                'humidity': value,
                'message': f'区域 {zone} 湿度设置为 {value}%',
                'timestamp': datetime.now().isoformat()
            }
        else:
            raise ValueError(f"不支持的操作: {action}")

class ControlExecutor:
    """控制执行器"""
    def __init__(self):
        self.commands = {
            'server_start': ServerControlCommand(),
            'server_stop': ServerControlCommand(),
            'server_restart': ServerControlCommand(),
            'ups_switch': UPSControlCommand(),
            'ups_test': UPSControlCommand(),
            'set_temperature': EnvironmentControlCommand(),
            'set_humidity': EnvironmentControlCommand()
        }
        self.execution_history = []

    def execute_control(self, device_id: str, command: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行控制命令"""
        # 映射设备ID到命令
        command_map = {
            'server-01': ['server_start', 'server_stop', 'server_restart'],
            'ups-01': ['ups_switch', 'ups_test'],
            'ac-01': ['set_temperature', 'set_humidity'],
            'ac-02': ['set_temperature', 'set_humidity']
        }

        # 验证设备ID和命令
        if device_id not in command_map:
            raise ValueError(f"不支持的设备ID: {device_id}")

        if command not in command_map[device_id]:
            raise ValueError(f"设备 {device_id} 不支持命令: {command}")

        # 执行命令
        executor = self.commands[command]
        result = executor.execute(params)

        # 记录执行历史
        self.execution_history.append({
            'device_id': device_id,
            'command': command,
            'params': params,
            'result': result,
            'timestamp': datetime.now().isoformat()
        })

        # 只保留最近100条记录
        if len(self.execution_history) > 100:
            self.execution_history = self.execution_history[-100:]

        return result

    def get_execution_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取执行历史"""
        return self.execution_history[-limit:]

    def get_command_status(self) -> Dict[str, Any]:
        """获取命令执行统计"""
        if not self.execution_history:
            return {'total': 0, 'success': 0, 'failed': 0}

        total = len(self.execution_history)
        success = sum(1 for item in self.execution_history if item['result']['success'])
        failed = total - success

        return {
            'total': total,
            'success': success,
            'failed': failed,
            'success_rate': f"{(success/total*100):.1f}%"
        }

# 示例使用
if __name__ == "__main__":
    executor = ControlExecutor()

    # 测试服务器控制
    print("测试服务器启动:")
    result = executor.execute_control('server-01', 'server_start', {'action': 'start'})
    print(result)

    # 测试UPS控制
    print("\n测试UPS切换:")
    result = executor.execute_control('ups-01', 'ups_switch', {'action': 'switch_to_battery'})
    print(result)

    # 测试环境控制
    print("\n测试温度设置:")
    result = executor.execute_control('ac-01', 'set_temperature', {'action': 'set_temperature', 'value': 24})
    print(result)

    # 查看执行统计
    print("\n执行统计:")
    print(executor.get_command_status())