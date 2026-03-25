from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import json
import os
from pathlib import Path
import sys

# 添加项目根目录到路径
current_dir = Path(__file__).parent
project_root = current_dir.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# 导入自定义模块
from agent.agent_core import agent
from edge_sim.device_sim import DeviceSimulator
from web.control_exec import ControlExecutor

app = Flask(__name__,
            template_folder=str(current_dir / "templates"),
            static_folder=str(current_dir / "static"))
CORS(app)

# 初始化设备模拟器和控制执行器
device_sim = DeviceSimulator()
control_executor = ControlExecutor()

@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

@app.route('/chat')
def chat_page():
    """问答页面"""
    return render_template('chat.html')

@app.route('/api/chat', methods=['POST'])
def api_chat():
    """AI问答API"""
    try:
        data = request.get_json()
        user_query = data.get('query', '')

        if not user_query:
            return jsonify({'error': '请输入问题'}), 400

        # 调用AI智能体
        response, refs = agent.rag_qa(user_query)

        return jsonify({
            'success': True,
            'response': response,
            'references': refs
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def api_stats():
    """获取系统统计信息"""
    try:
        # 获取数据库统计
        db_stats = agent.get_db_stats()

        # 获取设备统计
        device_stats = device_sim.get_device_stats()

        return jsonify({
            'success': True,
            'database': db_stats,
            'devices': device_stats
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/devices', methods=['GET'])
def api_devices():
    """获取设备列表和状态"""
    try:
        devices = device_sim.get_all_devices()
        return jsonify({
            'success': True,
            'devices': devices
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/control', methods=['POST'])
def api_control():
    """设备控制API"""
    try:
        data = request.get_json()
        device_id = data.get('device_id')
        command = data.get('command')
        params = data.get('params', {})

        if not device_id or not command:
            return jsonify({'error': '缺少设备ID或命令'}), 400

        # 执行控制命令
        result = control_executor.execute_control(device_id, command, params)

        return jsonify({
            'success': True,
            'result': result
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/simulate_event', methods=['POST'])
def api_simulate_event():
    """模拟事件API"""
    try:
        data = request.get_json()
        event_type = data.get('event_type')
        params = data.get('params', {})

        if not event_type:
            return jsonify({'error': '缺少事件类型'}), 400

        # 模拟事件
        result = device_sim.simulate_event(event_type, params)

        return jsonify({
            'success': True,
            'result': result
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("启动Web服务...")
    print("访问地址: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)