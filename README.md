**项目简介**

训练强化学习代理来玩《Pokemon Red》（口袋妖怪红）。此仓库是对 PWhiddy 原始工程的修改与扩展，目标是更快的训练、改进的奖励设计以及可视化/流式广播支持。

主要改动亮点：
- **V2 训练脚本**：更快、内存占用更低，默认可以将训练轨迹流式发送到共享的全局地图（pokerl-map-viz）。
- **奖励函数改进**：采用基于坐标的探索奖励、早退策略和战斗奖励调整，提升路径规划效果与训练效率。

**快速链接**
- 训练（V2）：`python v2/baseline_fast_v2.py`
- 运行预训练模型（交互）：`python baselines/run_pretrained_interactive.py`（或在 `v2/` 下使用 `v2/run_pretrained_interactive.py`）
- 可视化前端（浏览或自建）：https://github.com/pwhiddy/pokerl-map-viz/

**目录概览**
- `PokemonRed.gb`：请放入您合法获得的 ROM，文件名应为 `PokemonRed.gb`（sha1：`ea9bcae617fdf159b045185467ae58b2e4a48b9a`）。
- `baselines/`：原始训练与交互脚本（兼容旧版用法）。
- `v2/`：推荐的新训练代码（更快、更稳健，包含流式广播与增强的回调）。
- `visualization/`：静态轨迹和流场可视化脚本。

**环境与依赖（概要）**
- 推荐 Python 版本：`3.10+`。
- 依赖安装（示例，进入对应目录）：

```powershell
cd baselines
pip install -r requirements.txt
```

- 如果使用 `v2`：

```powershell
cd v2
pip install -r requirements.txt
```

- 可能需要系统层面的 SDL/图形库或 `ffmpeg`（用于视频/录制）。MacOS 用户请参考 `v2/macos_requirements.txt`（如存在）。

**运行预训练模型（交互）**
- 进入 `baselines/`（或 `v2/`，取决于模型）并确保 `PokemonRed.gb` 在仓库根目录。

```powershell
cd baselines
python run_pretrained_interactive.py
```

- 操作说明：使用键盘方向键控制移动，`A`/`B` 对应 `a`/`s`（或窗口提示），可通过 `agent_enabled.txt` 暂停/恢复 AI 控制。

**训练（V2）快跑**
- 推荐使用 `v2/` 下的脚本：

```powershell
cd v2
python baseline_fast_v2.py
```

- 配置项（在脚本或启动参数中）：保存目录、是否使用 WandB、是否启用流式广播、并行 worker 数等。

**训练广播（Streaming）**
V2 提供了一个 `StreamWrapper`，可将训练过程中采集到的位置（坐标）发送到共享地图前端（例如 `pwhiddy/pokerl-map-viz`）。默认行为：仅主采样进程（rank 0）发送以避免大量并发连接。

示例用法（在构造环境时包装）：

```python
from v2.stream_agent_wrapper import StreamWrapper

env = StreamWrapper(
    env,
    stream_metadata={
        "user": "your-username",
        "env_id": "run-001",
        "color": "#0033ff",
        "extra": "optional text",
    },
)
```

- 若您想在每个并行 worker 都打开流（不推荐，可能导致连接超时），可设置训练脚本中的 `enable_stream_all_workers=True`（谨慎使用）。
- 若搭建本地查看客户端或开发前端，可参考并部署： `https://github.com/pwhiddy/pokerl-map-viz/`。

**TensorBoard 与本地指标**
- 训练过程中会将图像与标量写入 session 目录。查看示例：

```powershell
cd <session_directory>
tensorboard --logdir .
# 然后在浏览器打开 http://localhost:6006
```

**静态可视化**
- `visualization/` 目录包含将保存轨迹（CSV/gz）转换为地图上的箭头/流场的脚本。常见流程：先在训练或交互脚本中将轨迹导出为 `csv.gz`，再用 `visualization/BetterMapVis*` 系列脚本生成图片/动画。

**常见问题与故障排查**
- 模型加载失败（跨平台 pickle/序列化问题）：
  - SB3 checkpoint 可能包含平台相关对象（如 PosixPath），遇到反序列化错误时请尝试在训练时重新保存模型（在目标平台上重新保存），或使用仓库中已实现的多步加载回退逻辑（`v2/run_pretrained_interactive.py` 包含一些容错尝试）。
- 运行脚本时报找不到 `visualization` 或 `red_gym_env_v2` 模块：
  - 确保在仓库根目录运行脚本，或将根目录加入 `PYTHONPATH`。
- 大量 websocket 连接超时/报错：
  - 默认仅 rank 0 会建立流连接；若启用了所有 worker 流式发送，请打开防抖/重试或改为仅主进程发送。
- 观测（observation）shape 不匹配导致模型无法使用：
  - 常见为通道顺序 HWC 与 CHW 的差异；脚本中包含 `ObservationTransposeWrapper` 以兼容常见差异，但有时需要手动调整或重新保存模型。

**开发者提示**
- 如果要保存训练轨迹以便后续可视化，请在训练脚本中启用轨迹保存（脚本中通常提供 `save_coords=True` 或类似参数），并记录 `session/<run>/coords.csv.gz` 路径。
- 若希望把训练流式发布到自己的实例，请部署 `pokerl-map-viz` 并在 `StreamWrapper` 中指向您的服务地址（参见 `v2/stream_agent_wrapper.py` 的配置）。

**引用与致谢**
如果您在科研或工程项目中使用本仓库，请引用原始工作

```
@misc{pleines2025pokemon,
  title={Pokemon Red via Reinforcement Learning},
  author={Marco Pleines and Daniel Addis and David Rubinstein and Frank Zimmer and Mike Preuss and Peter Whidden},
  year={2025},
  eprint={2502.19920},
  archivePrefix={arXiv},
  primaryClass={cs.LG}
}
```
