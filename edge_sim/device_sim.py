import random
import time
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod
import threading

class Device(ABC):
    """设备抽象基类"""
    def __init__(self, device_id: str, name: str, device_type: str):
        self.device_id = device_id
        self.name = name
        self.device_type = device_type
        self.status = 'offline'
        self.last_update = datetime.now()
        self.properties = {}
        self.alert_history = []

    @abstractmethod
    def update_status(self):
        """更新设备状态"""
        pass

    @abstractmethod
    def get_properties(self) -> Dict[str, Any]:
        """获取设备属性"""
        pass

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'device_id': self.device_id,
            'name': self.name,
            'type': self.device_type,
            'status': self.status,
            'last_update': self.last_update.isoformat(),
            'properties': self.properties,
            'alert_count': len(self.alert_history)
        }

class ServerDevice(Device):
    """服务器设备模拟"""
    def __init__(self, device_id: str, name: str):
        super().__init__(device_id, name, 'server')
        self.status = 'online'
        self.properties = {
            'cpu_usage': random.uniform(20, 80),
            'memory_usage': random.uniform(30, 70),
            'temperature': random.uniform(35, 65),
            'power_status': 'on',
            'uptime': '15天 8小时 32分钟'
        }
        self.last_alert = None

    def update_status(self):
        """更新服务器状态"""
        # 模拟CPU使用率变化
        self.properties['cpu_usage'] += random.uniform(-5, 10)
        self.properties['cpu_usage'] = max(0, min(100, self.properties['cpu_usage']))

        # 模拟内存使用率变化
        self.properties['memory_usage'] += random.uniform(-2, 5)
        self.properties['memory_usage'] = max(0, min(100, self.properties['memory_usage']))

        # 模拟温度变化
        self.properties['temperature'] += random.uniform(-1, 2)
        self.properties['temperature'] = max(20, min(80, self.properties['temperature']))

        # 检告警条件
        self._check_alerts()

        self.last_update = datetime.now()

    def _check_alerts(self):
        """检查告警条件"""
        alert_conditions = []

        if self.properties['cpu_usage'] > 80:
            alert_conditions.append('CPU使用率过高')

        if self.properties['memory_usage'] > 85:
            alert_conditions.append('内存使用率过高')

        if self.properties['temperature'] > 60:
            alert_conditions.append('温度过高')

        if alert_conditions:
            if self.status != 'alert':
                self.status = 'alert'
                alert = {
                    'timestamp': datetime.now().isoformat(),
                    'type': 'alert',
                    'message': '、'.join(alert_conditions),
                    'severity': 'warning'
                }
                self.alert_history.append(alert)
                self.last_alert = alert
        else:
            if self.status == 'alert':
                self.status = 'online'
                alert = {
                    'timestamp': datetime.now().isoformat(),
                    'type': 'recovery',
                    'message': '设备恢复正常',
                    'severity': 'info'
                }
                self.alert_history.append(alert)

    def get_properties(self) -> Dict[str, Any]:
        """获取服务器属性"""
        return {
            **self.properties,
            'status': self.status,
            'alert_count': len(self.alert_history)
        }

class UPSDevice(Device):
    """UPS设备模拟"""
    def __init__(self, device_id: str, name: str):
        super().__init__(device_id, name, 'ups')
        self.status = 'online'
        self.properties = {
            'battery_level': random.uniform(80, 100),
            'input_voltage': 220,
            'output_voltage': 220,
            'load_percentage': random.uniform(30, 60),
            'status': 'Normal',
            'remaining_time': '120分钟'
        }
        self.on_battery = False
        self.last_alert = None

    def update_status(self):
        """更新UPS状态"""
        # 模拟电池电量变化
        if not self.on_battery:
            self.properties['battery_level'] -= random.uniform(0.1, 0.5)
        else:
            self.properties['battery_level'] -= random.uniform(1, 3)

        self.properties['battery_level'] = max(0, min(100, self.properties['battery_level']))

        # 模拟负载变化
        self.properties['load_percentage'] += random.uniform(-2, 3)
        self.properties['load_percentage'] = max(0, min(100, self.properties['load_percentage']))

        # 模拟电压波动
        self.properties['input_voltage'] += random.uniform(-5, 5)
        self.properties['output_voltage'] += random.uniform(-3, 3)

        # 检查是否切换到电池
        if self.properties['input_voltage'] < 200 and not self.on_battery:
            self.on_battery = True
            self.properties['status'] = 'On Battery'
            self.status = 'alert'
        elif self.properties['input_voltage'] > 210 and self.on_battery:
            self.on_battery = False
            self.properties['status'] = 'Normal'
            self.status = 'online'

        # 检告警
        self._check_alerts()

        self.last_update = datetime.now()

    def _check_alerts(self):
        """检查告警条件"""
        alert_conditions = []

        if self.properties['battery_level'] < 20:
            alert_conditions.append('电池电量不足')

        if self.properties['battery_level'] < 10:
            alert_conditions.append('电池严重不足')

        if self.properties['input_voltage'] < 200 or self.properties['input_voltage'] > 240:
            alert_conditions.append('输入电压异常')

        if alert_conditions:
            if self.status != 'alert':
                self.status = 'alert'
                alert = {
                    'timestamp': datetime.now().isoformat(),
                    'type': 'alert',
                    'message': '、'.join(alert_conditions),
                    'severity': 'warning'
                }
                self.alert_history.append(alert)
                self.last_alert = alert
        elif self.on_battery:
            self.status = 'alert'
            alert = {
                'timestamp': datetime.now().isoformat(),
                'type': 'alert',
                'message': '市电中断，切换到电池供电',
                'severity': 'warning'
            }
            self.alert_history.append(alert)
            self.last_alert = alert

    def get_properties(self) -> Dict[str, Any]:
        """获取UPS属性"""
        return {
            **self.properties,
            'on_battery': self.on_battery,
            'status': self.status,
            'alert_count': len(self.alert_history)
        }

class SensorDevice(Device):
    """传感器设备模拟"""
    def __init__(self, device_id: str, name: str, sensor_type: str):
        super().__init__(device_id, name, 'sensor')
        self.sensor_type = sensor_type
        self.status = 'online'

        # 初始化传感器值
        if sensor_type == 'temperature':
            self.properties = {
                'value': random.uniform(18, 25),
                'unit': '°C',
                'status': 'Normal'
            }
        elif sensor_type == 'humidity':
            self.properties = {
                'value': random.uniform(40, 60),
                'unit': '%',
                'status': 'Normal'
            }
        elif sensor_type == 'smoke':
            self.properties = {
                'value': random.uniform(0, 5),
                'unit': 'ppm',
                'status': 'Normal'
            }

    def update_status(self):
        """更新传感器状态"""
        # 根据传感器类型模拟数据变化
        if self.sensor_type == 'temperature':
            self.properties['value'] += random.uniform(-0.5, 0.5)
            self.properties['value'] = max(10, min(40, self.properties['value']))
        elif self.sensor_type == 'humidity':
            self.properties['value'] += random.uniform(-2, 2)
            self.properties['value'] = max(20, min(80, self.properties['value']))
        elif self.sensor_type == 'smoke':
            self.properties['value'] += random.uniform(-1, 3)
            self.properties['value'] = max(0, min(20, self.properties['value']))

        # 检查告警
        self._check_alerts()

        self.last_update = datetime.now()

    def _check_alerts(self):
        """检查告警条件"""
        if self.sensor_type == 'temperature' and self.properties['value'] > 30:
            self.status = 'alert'
            alert = {
                'timestamp': datetime.now().isoformat(),
                'type': 'alert',
                'message': '温度过高',
                'severity': 'warning'
            }
            self.alert_history.append(alert)
        elif self.sensor_type == 'humidity' and self.properties['value'] > 70:
            self.status = 'alert'
            alert = {
                'timestamp': datetime.now().isoformat(),
                'type': 'alert',
                'message': '湿度过高',
                'severity': 'warning'
            }
            self.alert_history.append(alert)
        elif self.sensor_type == 'smoke' and self.properties['value'] > 10:
            self.status = 'alert'
            alert = {
                'timestamp': datetime.now().isoformat(),
                'type': 'alert',
                'message': '检测到烟雾',
                'severity': 'critical'
            }
            self.alert_history.append(alert)
        else:
            self.status = 'online'

    def get_properties(self) -> Dict[str, Any]:
        """获取传感器属性"""
        return {
            **self.properties,
            'status': self.status,
            'alert_count': len(self.alert_history)
        }

class DeviceSimulator:
    """设备模拟器"""
    def __init__(self):
        self.devices = {}
        self.simulation_running = False
        self.simulation_thread = None
        self._initialize_devices()

    def _initialize_devices(self):
        """初始化设备"""
        # 服务器
        self.devices['server-01'] = ServerDevice('server-01', '应用服务器-01')
        self.devices['server-02'] = ServerDevice('server-02', '数据库服务器-01')

        # UPS
        self.devices['ups-01'] = UPSDevice('ups-01', '主用UPS')

        # 传感器
        self.devices['sensor-temp-01'] = SensorDevice('sensor-temp-01', '机房温度传感器', 'temperature')
        self.devices['sensor-humidity-01'] = SensorDevice('sensor-humidity-01', '机房湿度传感器', 'humidity')
        self.devices['sensor-smoke-01'] = SensorDevice('sensor-smoke-01', '机房烟感传感器', 'smoke')

    def start_simulation(self):
        """启动模拟"""
        if not self.simulation_running:
            self.simulation_running = True
            self.simulation_thread = threading.Thread(target=self._simulation_loop)
            self.simulation_thread.daemon = True
            self.simulation_thread.start()
            print("设备模拟已启动")

    def stop_simulation(self):
        """停止模拟"""
        self.simulation_running = False
        if self.simulation_thread:
            self.simulation_thread.join()
        print("设备模拟已停止")

    def _simulation_loop(self):
        """模拟循环"""
        while self.simulation_running:
            # 更新所有设备状态
            for device in self.devices.values():
                device.update_status()

            # 每5秒更新一次
            time.sleep(5)

    def get_device(self, device_id: str) -> Optional[Device]:
        """获取设备"""
        return self.devices.get(device_id)

    def get_all_devices(self) -> List[Dict[str, Any]]:
        """获取所有设备"""
        return [device.to_dict() for device in self.devices.values()]

    def get_device_stats(self) -> Dict[str, Any]:
        """获取设备统计信息"""
        devices = self.get_all_devices()
        total = len(devices)
        online = sum(1 for d in devices if d['status'] == 'online')
        alert = sum(1 for d in devices if d['status'] == 'alert')
        offline = total - online - alert

        return {
            'total': total,
            'online': online,
            'alert': alert,
            'offline': offline
        }

    def simulate_event(self, event_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """模拟事件"""
        if event_type == 'power_outage':
            # 模拟停电
            ups = self.devices.get('ups-01')
            if ups:
                ups.on_battery = True
                ups.properties['input_voltage'] = 0
                ups.properties['status'] = 'On Battery'
                ups.status = 'alert'
            return {'message': '市电中断，UPS已切换到电池供电'}

        elif event_type == 'power_restore':
            # 模拟恢复供电
            ups = self.devices.get('ups-01')
            if ups:
                ups.on_battery = False
                ups.properties['input_voltage'] = 220
                ups.properties['status'] = 'Normal'
                ups.status = 'online'
            return {'message': '市电恢复，UPS已切换到市电供电'}

        elif event_type == 'temperature_spike':
            # 模拟温度 spike
            sensor = self.devices.get('sensor-temp-01')
            if sensor:
                sensor.properties['value'] = params.get('value', 35)
                sensor._check_alerts()
            return {'message': f'温度设置为 {params.get("value", 35)}°C'}

        else:
            return {'error': f'不支持的事件类型: {event_type}'}

# 示例使用
if __name__ == "__main__":
    simulator = DeviceSimulator()

    # 启动模拟
    simulator.start_simulation()

    # 运行一段时间
    time.sleep(10)

    # 获取设备信息
    print("\n所有设备:")
    for device in simulator.get_all_devices():
        print(f"{device['name']}: {device['status']}")

    # 停止模拟
    simulator.stop_simulation()