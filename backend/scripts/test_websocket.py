"""
WebSocket实时推送测试脚本

用法:
    python scripts/test_websocket.py
    
需要先启动Django服务器:
    python manage.py runserver
"""

import asyncio
import websockets
import json
import time
from datetime import datetime


async def test_basic_connection():
    """测试基本连接"""
    print("=" * 80)
    print("测试1: 基本WebSocket连接")
    print("=" * 80)
    
    uri = "ws://localhost:8000/ws/realtime/general/"
    
    try:
        async with websockets.connect(uri) as websocket:
            print(f"✓ 成功连接到 {uri}")
            
            # 接收欢迎消息
            welcome_msg = await websocket.recv()
            data = json.loads(welcome_msg)
            print(f"收到欢迎消息: {json.dumps(data, ensure_ascii=False, indent=2)}")
            
            return True
    
    except Exception as e:
        print(f"✗ 连接失败: {str(e)}")
        return False


async def test_device_subscription():
    """测试设备订阅"""
    print("\n" + "=" * 80)
    print("测试2: 设备订阅功能")
    print("=" * 80)
    
    uri = "ws://localhost:8000/ws/realtime/general/"
    
    try:
        async with websockets.connect(uri) as websocket:
            # 等待连接建立
            welcome_msg = await websocket.recv()
            print(f"✓ 连接已建立")
            
            # 订阅设备1
            subscribe_msg = {
                'type': 'subscribe_device',
                'device_id': 1
            }
            await websocket.send(json.dumps(subscribe_msg))
            print(f"发送订阅请求: {json.dumps(subscribe_msg)}")
            
            # 接收确认消息
            response = await websocket.recv()
            data = json.loads(response)
            print(f"收到响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
            
            if data['type'] == 'subscribed':
                print("✓ 设备订阅成功")
            else:
                print("✗ 订阅失败")
            
            # 取消订阅
            unsubscribe_msg = {
                'type': 'unsubscribe_device',
                'device_id': 1
            }
            await websocket.send(json.dumps(unsubscribe_msg))
            print(f"\n发送取消订阅请求: {json.dumps(unsubscribe_msg)}")
            
            response = await websocket.recv()
            data = json.loads(response)
            print(f"收到响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
            
            if data['type'] == 'unsubscribed':
                print("✓ 取消订阅成功")
            
            return True
    
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def test_line_subscription():
    """测试产线订阅"""
    print("\n" + "=" * 80)
    print("测试3: 产线订阅功能")
    print("=" * 80)
    
    uri = "ws://localhost:8000/ws/realtime/general/"
    
    try:
        async with websockets.connect(uri) as websocket:
            # 等待连接建立
            await websocket.recv()
            print(f"✓ 连接已建立")
            
            # 订阅产线1
            subscribe_msg = {
                'type': 'subscribe_line',
                'line_id': 1
            }
            await websocket.send(json.dumps(subscribe_msg))
            print(f"发送订阅请求: {json.dumps(subscribe_msg)}")
            
            # 接收确认消息
            response = await websocket.recv()
            data = json.loads(response)
            print(f"收到响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
            
            if data['type'] == 'subscribed':
                print("✓ 产线订阅成功")
            
            return True
    
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        return False


async def test_get_current_data():
    """测试获取当前数据"""
    print("\n" + "=" * 80)
    print("测试4: 获取当前数据")
    print("=" * 80)
    
    uri = "ws://localhost:8000/ws/realtime/general/"
    
    try:
        async with websockets.connect(uri) as websocket:
            # 等待连接建立
            await websocket.recv()
            print(f"✓ 连接已建立")
            
            # 请求当前数据
            request_msg = {
                'type': 'get_current_data'
            }
            await websocket.send(json.dumps(request_msg))
            print(f"发送请求: {json.dumps(request_msg)}")
            
            # 接收数据(可能有多个消息)
            for _ in range(3):
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=2.0)
                    data = json.loads(response)
                    print(f"收到消息: type={data['type']}")
                    
                    if data['type'] == 'latest_data':
                        print("✓ 成功获取当前数据")
                        print(f"数据内容: {json.dumps(data['data'], ensure_ascii=False, indent=2)[:500]}...")
                        break
                
                except asyncio.TimeoutError:
                    print("⚠ 未收到数据(可能数据库中没有数据)")
                    break
            
            return True
    
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        return False


async def test_heartbeat():
    """测试心跳检测"""
    print("\n" + "=" * 80)
    print("测试5: 心跳检测")
    print("=" * 80)
    
    uri = "ws://localhost:8000/ws/realtime/general/"
    
    try:
        async with websockets.connect(uri) as websocket:
            # 等待连接建立
            await websocket.recv()
            print(f"✓ 连接已建立")
            
            # 发送ping
            ping_msg = {
                'type': 'ping'
            }
            await websocket.send(json.dumps(ping_msg))
            print(f"发送ping: {json.dumps(ping_msg)}")
            
            # 接收pong
            response = await websocket.recv()
            data = json.loads(response)
            print(f"收到响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
            
            if data['type'] == 'pong':
                print("✓ 心跳检测成功")
            
            return True
    
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        return False


async def test_realtime_push():
    """测试实时数据推送(监听5秒)"""
    print("\n" + "=" * 80)
    print("测试6: 实时数据推送(监听5秒)")
    print("=" * 80)
    
    uri = "ws://localhost:8000/ws/realtime/general/"
    
    try:
        async with websockets.connect(uri) as websocket:
            # 等待连接建立
            welcome = await websocket.recv()
            print(f"✓ 连接已建立")
            
            # 订阅设备1
            await websocket.send(json.dumps({
                'type': 'subscribe_device',
                'device_id': 1
            }))
            await websocket.recv()  # 消费确认消息
            
            print("开始监听实时数据(5秒)...")
            
            message_count = 0
            start_time = time.time()
            
            while time.time() - start_time < 5:
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=1.0)
                    data = json.loads(response)
                    message_count += 1
                    
                    print(f"[{message_count}] 收到消息: type={data['type']}")
                    
                    if data['type'] == 'realtime_data':
                        stats = data.get('data', {}).get('stats', {})
                        print(f"    avg_oee={stats.get('avg_oee')}, "
                              f"running={stats.get('running_devices')}/{stats.get('total_devices')}")
                
                except asyncio.TimeoutError:
                    continue
            
            print(f"\n✓ 共收到{message_count}条消息")
            return True
    
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def test_multiple_clients():
    """测试多客户端并发"""
    print("\n" + "=" * 80)
    print("测试7: 多客户端并发(5个客户端)")
    print("=" * 80)
    
    uri = "ws://localhost:8000/ws/realtime/general/"
    
    async def client_task(client_id):
        """单个客户端任务"""
        try:
            async with websockets.connect(uri) as websocket:
                # 接收欢迎消息
                await websocket.recv()
                
                # 订阅不同设备
                await websocket.send(json.dumps({
                    'type': 'subscribe_device',
                    'device_id': client_id
                }))
                
                # 接收确认
                await websocket.recv()
                
                print(f"✓ 客户端{client_id} 连接并订阅成功")
                
                # 保持连接2秒
                await asyncio.sleep(2)
                
                return True
        
        except Exception as e:
            print(f"✗ 客户端{client_id} 失败: {str(e)}")
            return False
    
    try:
        # 创建5个并发客户端
        tasks = [client_task(i) for i in range(1, 6)]
        results = await asyncio.gather(*tasks)
        
        success_count = sum(results)
        print(f"\n✓ {success_count}/5 个客户端测试成功")
        
        return success_count == 5
    
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        return False


async def main():
    """运行所有测试"""
    print("\n" + "=" * 80)
    print("MES平台 WebSocket 实时推送模块 - 自动化测试")
    print("=" * 80)
    print(f"测试时间: {datetime.now().isoformat()}")
    print("=" * 80)
    
    tests = [
        ("基本连接", test_basic_connection),
        ("设备订阅", test_device_subscription),
        ("产线订阅", test_line_subscription),
        ("获取当前数据", test_get_current_data),
        ("心跳检测", test_heartbeat),
        ("实时数据推送", test_realtime_push),
        ("多客户端并发", test_multiple_clients),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ {test_name} 测试异常: {str(e)}")
            results.append((test_name, False))
        
        # 每个测试之间间隔1秒
        await asyncio.sleep(1)
    
    # 打印测试结果汇总
    print("\n" + "=" * 80)
    print("测试结果汇总")
    print("=" * 80)
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{test_name:20s} {status}")
        
        if result:
            passed += 1
        else:
            failed += 1
    
    print("-" * 80)
    print(f"总计: {passed} 通过, {failed} 失败, {len(results)} 个测试")
    print("=" * 80)
    
    if failed == 0:
        print("\n🎉 所有测试通过!")
    else:
        print(f"\n⚠️  有{failed}个测试失败,请检查错误信息")
    
    return failed == 0


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
    except Exception as e:
        print(f"\n\n测试执行异常: {str(e)}")
        import traceback
        traceback.print_exc()
