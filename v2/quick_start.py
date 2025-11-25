#!/usr/bin/env python3
"""
快速启动脚本 - 帮助配置和启动 V2 训练
使用方式: python quick_start.py
"""

import sys
from pathlib import Path

def get_user_input(prompt, default=""):
    """获取用户输入，提供默认值"""
    if default:
        full_prompt = f"{prompt} [{default}]: "
    else:
        full_prompt = f"{prompt}: "
    
    user_input = input(full_prompt).strip()
    return user_input if user_input else default

def main():
    print("\n" + "="*60)
    print("🎮 Pokemon Red V2 训练 - 流式传输快速启动配置")
    print("="*60 + "\n")
    
    # 检查必要文件
    print("📋 检查必要文件...")
    required_files = ["baseline_fast_v2.py", "red_gym_env_v2.py", "stream_agent_wrapper.py"]
    for file in required_files:
        if Path(file).exists():
            print(f"  ✓ {file}")
        else:
            print(f"  ✗ {file} - 未找到！")
            sys.exit(1)
    
    # 检查 ROM 文件
    if Path("../PokemonRed.gb").exists():
        print(f"  ✓ ../PokemonRed.gb")
    else:
        print(f"  ⚠ ../PokemonRed.gb - 未找到！请确保 ROM 在父目录")
    
    print("\n" + "-"*60)
    print("⚙️  配置流式传输参数\n")
    
    # 获取用户输入
    enable_streaming = get_user_input(
        "启用流式传输? (yes/no)", 
        "yes"
    ).lower() in ["yes", "y", "true", "1"]
    
    if enable_streaming:
        stream_user = get_user_input(
            "输入你的用户名 (用户名会显示在地图上)",
            "awesome-trainer"
        )
        
        # 颜色选择
        print("\n常用颜色:")
        colors = {
            "1": ("#FF0000", "红色"),
            "2": ("#00FF00", "绿色"),
            "3": ("#0000FF", "蓝色"),
            "4": ("#FFFF00", "黄色"),
            "5": ("#FF00FF", "紫色"),
            "6": ("#00FFFF", "青色"),
            "7": ("#FFA500", "橙色"),
            "8": ("#447799", "浅蓝"),
        }
        for key, (hex_code, name) in colors.items():
            print(f"  {key}. {name} ({hex_code})")
        
        color_choice = get_user_input("选择颜色 (输入数字或自定义十六进制码)", "8")
        
        if color_choice in colors:
            stream_color = colors[color_choice][0]
            print(f"  已选择: {colors[color_choice][1]} ({stream_color})")
        elif color_choice.startswith("#") and len(color_choice) == 7:
            stream_color = color_choice
            print(f"  自定义颜色: {stream_color}")
        else:
            stream_color = "#447799"
            print(f"  无效输入，使用默认颜色: {stream_color}")
    else:
        stream_user = "offline-trainer"
        stream_color = "#447799"
    
    print("\n" + "-"*60)
    print("📊 其他配置\n")
    
    num_cpu = get_user_input(
        "并行环境数 (建议 32-64，取决于 GPU 内存)",
        "64"
    )
    
    try:
        num_cpu = int(num_cpu)
    except:
        num_cpu = 64
    
    # 生成配置代码
    print("\n" + "="*60)
    print("✨ 配置完成！下面是将要应用的配置：\n")
    
    config_code = f"""# ========== 流式传输配置 ==========
enable_streaming = {str(enable_streaming)}
stream_user = "{stream_user}"
stream_color = "{stream_color}"

# ========== 训练配置 ==========
num_cpu = {num_cpu}"""
    
    print(config_code)
    print("\n" + "="*60)
    
    # 提示应用配置
    print("\n📝 要应用这些设置，请：")
    print(f"\n1. 打开 baseline_fast_v2.py 文件")
    print(f"2. 找到顶部的配置部分并替换为上面的配置")
    print(f"3. 保存文件")
    
    if enable_streaming:
        print(f"\n🚀 然后运行:")
        print(f"   python baseline_fast_v2.py")
        print(f"\n📍 访问地图查看实时进度:")
        print(f"   https://pwhiddy.github.io/pokerl-map-viz/")
        print(f"\n🔍 搜索用户名: {stream_user}")
    else:
        print(f"\n✓ 流式传输已禁用")
        print(f"🚀 运行: python baseline_fast_v2.py")
    
    # 询问是否要保存到文件
    save_choice = input("\n是否将配置保存到文件? (yes/no) [no]: ").strip().lower()
    if save_choice in ["yes", "y"]:
        config_file = Path("training_config.py")
        config_file.write_text(config_code)
        print(f"✓ 配置已保存到 {config_file}")
    
    print("\n" + "="*60)
    print("✓ 设置完成！祝训练顺利！🎮\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  设置被中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        sys.exit(1)
