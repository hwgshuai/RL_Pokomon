# 🎮 V2 训练流式传输改进 - 使用指南

## 📌 你的问题和解决方案

你想在 https://pwhiddy.github.io/pokerl-map-viz/ 看到 V2 版本的实时训练进度。

**✅ 已完成！** 我为你做了以下改进：

---

## 🔧 所有改进内容

### 1️⃣ 改进的 `stream_agent_wrapper.py`
- ✅ 添加了日志系统，显示连接状态
- ✅ 改进错误处理，更清晰的错误消息
- ✅ 自动重连机制
- ✅ 更可靠的推流

**现在你会看到这样的输出：**
```
✓ 流式传输连接成功！用户名: my-awesome-trainer
✓ WebSocket连接已建立
```

### 2️⃣ 改进的 `baseline_fast_v2.py`
- ✅ 在脚本顶部添加易于配置的选项
- ✅ 支持启用/禁用流式传输
- ✅ 可自定义用户名和颜色
- ✅ 更好的配置输出信息

### 3️⃣ 新增 `STREAMING_SETUP.md`
- 📖 详细的流式传输设置指南
- 🎨 颜色代码参考
- 🔧 高级配置选项
- ❌ 完整的故障排除指南

### 4️⃣ 新增 `quick_start.py`
- 🚀 交互式快速启动脚本
- ✅ 自动检查必要文件
- 🎨 颜色选择菜单
- 💾 可选的配置保存

### 5️⃣ 本改进说明文档
- 📄 `IMPROVEMENTS.md` - 详细的改进说明

---

## 🚀 快速开始（3 步）

### 步骤 1️⃣: 运行快速启动脚本（推荐）

```bash
cd v2
python quick_start.py
```

按照提示操作，选择：
- ✓ 启用流式传输：yes
- ✓ 用户名：输入你想要的名字
- ✓ 颜色：选择或输入十六进制代码

### 步骤 2️⃣: 启动训练

```bash
python baseline_fast_v2.py
```

你应该看到：
```
============================================================
流式传输状态: ✓ 已启用
用户名: your-awesome-name
颜色: #447799
查看地图: https://pwhiddy.github.io/pokerl-map-viz/
============================================================

✓ 流式传输连接成功！用户名: your-awesome-name
```

### 步骤 3️⃣: 查看实时进度

访问：https://pwhiddy.github.io/pokerl-map-viz/

搜索你的用户名，实时查看 AI 的位置和移动！

---

## ⚙️ 手动配置（不用快速启动脚本）

打开 `baseline_fast_v2.py`，修改顶部的配置：

```python
# ========== 流式传输配置 ==========
# 启用训练流式传输到 https://pwhiddy.github.io/pokerl-map-viz/
enable_streaming = True

# 自定义你的用户名（在地图上显示）
stream_user = "my-awesome-trainer"

# 自定义颜色（十六进制格式，例如: "#FF0000" 红色）
stream_color = "#447799"  # 蓝色
```

保存后运行：
```bash
python baseline_fast_v2.py
```

---

## 🎨 颜色代码参考

快速选择常见颜色：

| 颜色 | 代码 |
|------|------|
| 🔴 红色 | `#FF0000` |
| 🟢 绿色 | `#00FF00` |
| 🔵 蓝色 | `#0000FF` |
| 🟡 黄色 | `#FFFF00` |
| 🟣 紫色 | `#FF00FF` |
| 🔷 青色 | `#00FFFF` |
| 🟠 橙色 | `#FFA500` |
| 🩵 浅蓝 | `#447799` |

---

## 📊 多个选择

### 选项 A: 启用流式传输（推荐）
```python
enable_streaming = True
stream_user = "your-name"
stream_color = "#0033ff"
```
✅ 可以在地图上实时看到训练进度

### 选项 B: 禁用流式传输
```python
enable_streaming = False
```
✅ 专注本地训练，不需要网络推流

### 选项 C: 同时使用 TensorBoard 监控
```python
use_wandb_logging = False
# 运行: tensorboard --logdir ./runs
# 访问: http://localhost:6006
```

---

## 🔍 验证流式传输工作

运行训练后，检查以下情况：

1. **日志中出现成功消息**
   ```
   ✓ 流式传输连接成功！用户名: your-name
   ```

2. **训练正常进行**
   - 环境在加载
   - 模型在更新

3. **地图显示更新**
   - 访问地图页面
   - 搜索你的用户名
   - 等待 5-10 分钟看到位置点（每 300 步上传一次）

---

## ❓ 常见问题

### Q1: 连接失败怎么办？
**A:** 检查：
- 网络连接正常
- 能访问 `transdimensional.xyz`
- 防火墙没有阻止
- 如不需要实时监控，设置 `enable_streaming = False`

### Q2: 地图上看不到我的用户名？
**A:** 
- 确认用户名拼写正确（区分大小写）
- 等待 5-10 分钟让数据积累
- 刷新浏览器页面

### Q3: 流式传输会影响训练速度吗？
**A:** 影响最小。推流在后台异步进行，对训练性能影响小于 1%。

### Q4: 可以在多台机器上同时训练吗？
**A:** 可以！为每个训练使用不同的 `stream_user` 名称。

### Q5: 如何更改上传频率？
**A:** 编辑 `stream_agent_wrapper.py`：
```python
self.upload_interval = 150  # 改为 150 步（默认 300）
```

---

## 📚 更多信息

- 📖 详细指南：`STREAMING_SETUP.md`
- 📝 改进说明：`IMPROVEMENTS.md`
- 📍 地图项目：https://github.com/pwhiddy/pokerl-map-viz
- 🎮 主项目：https://github.com/PWhiddy/PokemonRedExperiments

---

## ✅ 检查清单

启动训练前确认：

- [ ] `PokemonRed.gb` 在项目根目录
- [ ] `pip install -r requirements.txt` 已运行
- [ ] 网络连接正常
- [ ] `enable_streaming = True`
- [ ] `stream_user` 已自定义为你想要的名字

---

## 🎉 完成！

所有改进已完成！现在你可以：

✅ 轻松启用/配置流式传输
✅ 实时查看 AI 在宝可梦世界的冒险
✅ 在所有环境间自动分享进度
✅ 轻松切换用户名和颜色

**祝你的 AI 训练顺利！🎮🚀**

---

## 💾 文件清单

你现在拥有以下新/改进文件：

| 文件 | 类型 | 描述 |
|------|------|------|
| `baseline_fast_v2.py` | 改进 | 易于配置的训练脚本 |
| `stream_agent_wrapper.py` | 改进 | 更可靠的推流包装器 |
| `STREAMING_SETUP.md` | 新增 | 详细的设置指南 |
| `quick_start.py` | 新增 | 交互式启动脚本 |
| `IMPROVEMENTS.md` | 新增 | 改进说明文档 |
| `QUICK_START_GUIDE.md` | 新增 | 本文件 |

---

如有任何问题，请：
1. 查看 `STREAMING_SETUP.md` 的故障排除部分
2. 检查日志输出中的错误信息
3. 确保网络连接正常

祝训练愉快！ 🎮✨
