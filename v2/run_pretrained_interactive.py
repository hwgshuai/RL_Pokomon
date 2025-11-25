# 导入标准库：系统相关
import sys
# 从标准库导入：路径判断函数 exists
from os.path import exists
# 从标准库导入：Path 对象用于构建跨平台路径
from pathlib import Path
# 导入自定义的环境类 RedGymEnv（游戏环境）
from red_gym_env_v2 import RedGymEnv
# 导入用于在线坐标广播与元信息推流的封装器
from stream_agent_wrapper import StreamWrapper
# 从 Stable-Baselines3 导入 PPO 算法
from stable_baselines3 import PPO
# 导入环境检查工具（可选）
from stable_baselines3.common import env_checker
# 导入多进程向量化环境封装器，用于并行采样
from stable_baselines3.common.vec_env import SubprocVecEnv
# 导入设置随机种子的工具函数
from stable_baselines3.common.utils import set_random_seed
# 导入模型训练回调：Checkpoint 保存与回调列表容器
from stable_baselines3.common.callbacks import CheckpointCallback, CallbackList
# 导入自定义的 TensorBoard 回调，用于记录统计、直方图与探索图
from tensorboard_callback import TensorboardCallback

# 工厂方法：创建指定 rank 的环境构造器（用于 SubprocVecEnv）
def make_env(rank, env_conf, seed=0, enable_stream=True, stream_user="z123", stream_color="#447799"):
    # 文档字符串：说明多进程环境的用途与参数
    """
    Utility function for multiprocessed env.
    :param env_id: (str) the environment ID
    :param num_env: (int) the number of environments you wish to have in subprocesses
    :param seed: (int) the initial seed for RNG
    :param rank: (int) index of the subprocess
    :param enable_stream: (bool) whether to enable stream broadcasting
    :param stream_user: (str) username for stream
    :param stream_color: (str) hex color for stream
    """
    # 闭包：返回一个无参函数，供子进程里实际创建环境实例
    def _init():
        # 创建基础环境
        env = RedGymEnv(env_conf)

        # 标记该 env 是否启用了流式传输（用于决定是否打印/推流）
        env.is_broadcast_master = bool(enable_stream)
        env.env_rank = rank

        # 如果启用了流式传输，则为该 env 包裹流封装器。
        # 注意：当你选择对所有 worker 启用流时，所有子进程都会尝试连接到 WebSocket。
        if enable_stream:
            env = StreamWrapper(
                env,
                stream_metadata={
                    "user": stream_user,
                    "env_id": rank,
                    "color": stream_color,
                    "extra": f"Process {rank}", 
                }
            )
        
        # 以不同的种子对每个子环境进行复位，确保轨迹差异性
        env.reset(seed=(seed + rank))
        # 返回创建好的环境实例
        return env
    # 设定全局随机种子（确保可复现实验）
    set_random_seed(seed)
    # 返回闭包函数，供 SubprocVecEnv 调用
    return _init

# 仅当作为脚本运行而非被导入时执行以下训练逻辑
if __name__ == "__main__":

    # ========== 流式传输配置 ==========
    # 启用训练流式传输到 https://pwhiddy.github.io/pokerl-map-viz/
    enable_streaming = True
    
    # 自定义你的用户名（在地图上显示）
    stream_user = "z123"
    
    # 自定义颜色（十六进制格式，例如: "#FF0000" 红色）
    stream_color = "#447799"  # 蓝色
    
    # ========== 其他配置 ==========
    # 控制是否启用 wandb 日志同步（默认关闭）
    use_wandb_logging = False
    # 每个环境的回合长度（步数上限），此处为 2048*80
    ep_length = 2048 * 80
    # 训练会话 ID（也是日志与模型保存目录名）
    sess_id = "runs"
    # 把会话 ID 转换为 Path 对象
    sess_path = Path(sess_id)

    # 构造环境配置字典，传入 RedGymEnv
    env_config = {
                'headless': True, 'save_final_state': False, 'early_stop': True,
                'action_freq': 24, 'init_state': '../init.state', 'max_steps': ep_length, 
                'print_rewards': True, 'save_video': False, 'fast_video': True, 'session_path': sess_path,
                'gb_path': '../PokemonRed.gb', 'debug': False, 'reward_scale': 0.5, 'explore_weight': 0.25
            }
    
    # 打印环境配置，便于确认参数
    print(env_config)
    print(f"\n{'='*60}")
    print(f"流式传输状态: {'✓ 已启用' if enable_streaming else '✗ 已禁用'}")
    if enable_streaming:
        print(f"用户名: {stream_user}")
        print(f"颜色: {stream_color}")
        print(f"查看地图: https://pwhiddy.github.io/pokerl-map-viz/")
    print(f"{'='*60}\n")
    
    # 并行环境数量（同时也是每次 learn 的并行 episode 数）
    num_cpu = 64 # Also sets the number of episodes per training iteration
    # 使用多进程向量化环境，创建 num_cpu 个子环境。
    # 如果你希望所有子进程都推流到地图（注意服务器承载限制），请把 enable_stream_all_workers 设为 True。
    enable_stream_all_workers = True

    env = SubprocVecEnv([
        make_env(i, env_config, enable_stream=(enable_streaming and (enable_stream_all_workers or i == 0)), stream_user=stream_user, stream_color=stream_color)
        for i in range(num_cpu)
    ])
    
    # 配置模型检查点保存：每半个 episode 保存一次（基于 ep_length//2）
    checkpoint_callback = CheckpointCallback(save_freq=ep_length//2, save_path=sess_path,
                                     name_prefix="poke")
    
    # 组装回调列表：保存检查点 + 自定义 TensorBoard 回调
    callbacks = [checkpoint_callback, TensorboardCallback(sess_path)]

    # 若启用 wandb，则进行初始化与 tensorboard 同步
    if use_wandb_logging:
        import wandb
        from wandb.integration.sb3 import WandbCallback
        # 让 wandb 读取同目录下的 TensorBoard 日志
        wandb.tensorboard.patch(root_logdir=str(sess_path))
        # 初始化一个 wandb 运行（项目名/会话名/配置等）
        run = wandb.init(
            project="pokemon-train",
            id=sess_id,
            name="v2-a",
            config=env_config,
            sync_tensorboard=True,  
            monitor_gym=True,  
            save_code=True,
        )
        # 将 wandb 回调附加到回调列表中
        callbacks.append(WandbCallback())

    # 可选：对环境做规范检查（此处注释避免影响并行环境）
    # env_checker.check_env(env)

    # 支持从标准输入读取 checkpoint 前缀（bash 管道传入）
    # if sys.stdin.isatty():
    #     # 若没有管道输入（交互终端），则不指定 checkpoint
    #     file_name = str(sess_path / "poke_62914560_step")
    # else:
    #     # 否则读取管道中的文本作为 checkpoint 前缀（去除 .zip）
    #     file_name = sys.stdin.read().strip() #"runs/poke_26214400_steps"
    file_name = str(sess_path / "poke_26214400_steps")

    # 根据 episode 长度，推导单环境 rollout 的 n_steps（每次梯度更新的时间维长度）
    train_steps_batch = ep_length // 64

    print(exists(file_name + ".zip"))
    
    # 若存在对应的 checkpoint 压缩文件，则加载继续训练
    if exists(file_name + ".zip"):
        print("\nloading checkpoint")
        print(file_name)
        # 从 .zip 加载 PPO 模型，并绑定到当前环境
        model = PPO.load(file_name, env=env)
        # 同步关键超参数与内部 buffer 尺寸到当前配置（n_envs、n_steps）
        model.n_steps = train_steps_batch
        model.n_envs = num_cpu
        model.rollout_buffer.buffer_size = train_steps_batch
        model.rollout_buffer.n_envs = num_cpu
        model.rollout_buffer.reset()
    else:
        # 否则新建一个 PPO 模型，采用多输入策略以适配 Dict 观测
        model = PPO("MultiInputPolicy", env, verbose=1, n_steps=train_steps_batch, batch_size=512, n_epochs=1, gamma=0.997, ent_coef=0.01, tensorboard_log=sess_path)
    
    # 打印策略网络（便于确认结构）
    print(model.policy)

    # 启动长时间训练：总步数 = ep_length * num_cpu * 10000（极大步数以便持续训练）
    # 回调列表用于写 checkpoint 与 TensorBoard 统计；tb_log_name 指定 TB 运行名
    model.learn(total_timesteps=(ep_length)*num_cpu*10000, callback=CallbackList(callbacks), tb_log_name="poke_ppo")

    # 若启用了 wandb，训练结束时关闭运行
    if use_wandb_logging:
        run.finish()
