# 🎮 V2 版本训练流式传输设置指南

## 概述

本指南帮助你启用 V2 版本的训练流式传输功能，可以在 https://pwhiddy.github.io/pokerl-map-viz/ 实时查看 AI 训练进度。

## 快速开始

### 第一步：基本准备

确保你已经：
1. ✓ 将宝可梦红版 ROM 复制到项目根目录，命名为 `PokemonRed.gb`
2. ✓ 在 `v2/` 目录运行：`pip install -r requirements.txt`
3. ✓ 确保网络连接正常（需要连接到 `transdimensional.xyz` 服务器）

### 第二步：配置训练脚本

打开 `baseline_fast_v2.py` 文件，找到顶部的配置部分：

```python
# ========== 流式传输配置 ==========
# 启用训练流式传输到 https://pwhiddy.github.io/pokerl-map-viz/
enable_streaming = True

# 自定义你的用户名（在地图上显示）
stream_user = "my-awesome-trainer"

# 自定义颜色（十六进制格式，例如: "#FF0000" 红色）
stream_color = "#447799"  # 蓝色
```

### 第三步：自定义配置（可选）

#### 修改用户名
将 `stream_user` 改成你想要的名称：
```python
stream_user = "Your-Name-Here"
```

#### 修改颜色
使用十六进制颜色代码（如 `#FF0000` 表示红色）：
```python
stream_color = "#FF0000"  # 红色
stream_color = "#00FF00"  # 绿色
stream_color = "#0000FF"  # 蓝色
stream_color = "#FFFF00"  # 黄色
stream_color = "#FF00FF"  # 紫色
```

#### 禁用流式传输
如果你想运行训练但不进行实时流式传输，设置：
```python
enable_streaming = False
```

### 第四步：启动训练

```bash
cd v2
python baseline_fast_v2.py
```

你应该看到类似的输出：
```
============================================================
流式传输状态: ✓ 已启用
用户名: my-awesome-trainer
颜色: #447799
查看地图: https://pwhiddy.github.io/pokerl-map-viz/
============================================================

✓ 流式传输连接成功！用户名: my-awesome-trainer
```

### 第五步：查看实时进度

1. 访问 https://pwhiddy.github.io/pokerl-map-viz/
2. 搜索你的用户名：`my-awesome-trainer`
3. 你应该看到你的 AI 在地图上的实时位置和移动轨迹

## 故障排除

### 问题：连接失败警告
```
⚠ 流式传输连接失败，继续运行但不会实时推流
```

**解决方案**：
1. 检查网络连接
2. 确保能访问 `https://transdimensional.xyz/broadcast`
3. 尝试禁用 VPN（如果使用）
4. 检查防火墙设置

### 问题：训练开始但地图没有更新
1. 确保 `enable_streaming = True`
2. 等待 5-10 分钟让数据积累（每 300 步上传一次）
3. 刷新浏览器页面
4. 尝试搜索你的用户名确认拼写正确

### 问题：看不到我的用户名
1. 检查 `stream_user` 的拼写
2. 确保用户名中没有空格或特殊字符
3. 地图可能需要 5-10 分钟才能首次显示
4. 尝试刷新浏览器

## 高级配置

### 自定义上传间隔
编辑 `stream_agent_wrapper.py`：
```python
self.upload_interval = 300  # 每 300 步上传一次
# 改为：
self.upload_interval = 150  # 更频繁的上传（更多网络流量）
```

### 自定义服务器地址
如果使用自己的服务器，编辑 `stream_agent_wrapper.py`：
```python
self.ws_address = "wss://your-server.com/broadcast"
```

## 多环境训练

当你运行带有多个并行环境（`num_cpu = 64`）的训练时：
- 所有环境都会使用相同的用户名
- 但会添加不同的环境 ID（`env_id`）
- 地图会显示所有环境的综合位置和进度

## 实时监控指标

除了地图可视化，你还可以：
1. **查看 TensorBoard**：
   ```bash
   tensorboard --logdir ./runs
   ```
   然后访问 http://localhost:6006

2. **启用 Weights & Biases（可选）**：
   在 `baseline_fast_v2.py` 中设置：
   ```python
   use_wandb_logging = True
   ```

## 更多信息

- 📍 地图可视化项目：https://github.com/pwhiddy/pokerl-map-viz/
- 📖 项目主 README：在父目录的 `README.md`
- 🔗 Discord 社区：加入项目的 Discord 服务器讨论

## 常见问题

**Q: 流式传输会影响训练速度吗？**
A: 最小化影响。流式传输在后台异步进行，只会稍微增加网络 I/O。

**Q: 可以在多台机器上同时训练吗？**
A: 可以！为每个训练脚本使用不同的 `stream_user` 名称。

**Q: 我的训练数据会被保存吗？**
A: 地图只显示坐标轨迹，不保存详细的训练数据。查看 TensorBoard 获取完整的训练指标。

**Q: 如何重置我的用户名位置？**
A: 使用新的 `stream_user` 名称重新启动训练。
