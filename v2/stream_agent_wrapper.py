import asyncio
import websockets
import json
import logging
import time
import random
import threading

import gymnasium as gym

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

X_POS_ADDRESS, Y_POS_ADDRESS = 0xD362, 0xD361
MAP_N_ADDRESS = 0xD35E

class StreamWrapper(gym.Wrapper):
    def __init__(self, env, stream_metadata={}):
        super().__init__(env)
        self.ws_address = "wss://transdimensional.xyz/broadcast"
        self.stream_metadata = stream_metadata

        # 先初始化关键属性，避免在 establish_wc_connection 中出现属性访问错误
        self.loop = asyncio.new_event_loop()
        self.websocket = None
        self.upload_interval = 300
        self.steam_step_counter = 0
        self.env = env
        self.coord_list = []
        self.connection_failed = False
        # connection_attempts 必须在尝试建立连接之前存在
        self.connection_attempts = 0
        # 用于在并发 worker 中错开连接，避免瞬时并发洪峰
        self._connect_thread = None
        self._stop_connect = False
        self._connect_lock = threading.Lock()

        # 找到 emulator 对象（有些环境名为 pyboy，有些名为 game）
        if hasattr(env, "pyboy"):
            self.emulator = env.pyboy
        elif hasattr(env, "game"):
            self.emulator = env.game
        else:
            # 即使没有 emulator，也不要在 __init__ 中崩溃——等到 step 时再报错
            self.emulator = None

        # 启动后台线程去建立连接（带随机延迟与退避），以避免在 env 初始化阶段阻塞或让多个 worker 同时爆发连接
        try:
            self._connect_thread = threading.Thread(target=self._connect_loop, daemon=True)
            self._connect_thread.start()
        except Exception:
            logger.warning("无法启动连接线程；流式传输将按需重试或被禁用")

    def step(self, action):

        x_pos = self.emulator.memory[X_POS_ADDRESS]
        y_pos = self.emulator.memory[Y_POS_ADDRESS]
        map_n = self.emulator.memory[MAP_N_ADDRESS]
        self.coord_list.append([x_pos, y_pos, map_n])

        if self.steam_step_counter >= self.upload_interval:
            # 更新元数据中的额外信息
            coord_count = len(self.env.seen_coords) if hasattr(self.env, 'seen_coords') else 0
            self.stream_metadata["extra"] = f"coords: {coord_count}"
            # 非阻塞地尝试发送；若还未连接则跳过（避免阻塞子进程）
            try:
                # 直接在当前线程通过 loop 调度异步发送，但不阻塞太久
                if self.websocket is not None:
                    fut = asyncio.run_coroutine_threadsafe(
                        self.broadcast_ws_message(json.dumps({"metadata": self.stream_metadata, "coords": self.coord_list})),
                        self.loop,
                    )
                    # 尝试在短超时内完成发送，否则放弃
                    try:
                        fut.result(timeout=1.0)
                    except Exception:
                        # 不要让发送失败影响训练主流程
                        logger.debug("非阻塞发送未完成或失败，已跳过该批次")
                else:
                    logger.debug("WebSocket 尚未连接，跳过该批次的推流")
            except Exception as e:
                logger.debug(f"发送推流时捕获异常: {e}")
            self.steam_step_counter = 0
            self.coord_list = []

        self.steam_step_counter += 1

        return self.env.step(action)

    async def broadcast_ws_message(self, message):
        # 如果没有连接，直接返回（后台线程会负责重连），避免阻塞环境步骤
        if self.websocket is None:
            logger.debug("broadcast_ws_message: websocket 未连接，消息被丢弃")
            return
        try:
            await self.websocket.send(message)
        except websockets.exceptions.WebSocketException as e:
            logger.warning(f"WebSocket发送失败: {e}")
            # 标记为未连接，后台线程将会尝试重连
            self.websocket = None
        except Exception as e:
            logger.warning(f"推流错误: {e}")
            self.websocket = None

    def _connect_loop(self):
        # 在独立线程内运行 asyncio loop 去建立并维持 websocket 连接
        try:
            asyncio.set_event_loop(self.loop)
            self.loop.run_until_complete(self._connect_with_backoff())
        except Exception as e:
            logger.warning(f"StreamWrapper: 连接线程退出（错误）：{e}")

    async def _connect_with_backoff(self):
        # 首次尝试前加入随机抖动，避免 N 个 worker 同步连接
        await asyncio.sleep(random.uniform(0.5, 3.0))
        max_attempts = 10
        attempt = 0
        while not self._stop_connect and attempt < max_attempts:
            attempt += 1
            try:
                logger.info(f"尝试建立 WebSocket 连接 (attempt={attempt}) 用户: {self.stream_metadata.get('user','?')}")
                ws = await websockets.connect(self.ws_address)
                # 成功则替换 websocket 并重置计数
                with self._connect_lock:
                    self.websocket = ws
                    self.connection_attempts = 0
                logger.info("✓ WebSocket连接已建立")
                # 在成功连接后，保持 loop 运行并监听（简单睡眠直到连接关闭或停止信号）
                while not self._stop_connect and self.websocket is not None:
                    await asyncio.sleep(1.0)
                # 若跳出循环，说明需要重连
            except Exception as e:
                with self._connect_lock:
                    self.connection_attempts += 1
                backoff = min(30.0, (2 ** attempt) + random.uniform(0, 3))
                if attempt <= 3:
                    logger.warning(f"⚠ WebSocket连接失败 (尝试 {attempt}): {e}; 将在 {backoff:.1f}s 后重试")
                await asyncio.sleep(backoff)
        logger.warning("StreamWrapper: 到达最大重试次数或停止信号，连接线程结束")
