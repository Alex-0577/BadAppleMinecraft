#!/usr/bin/env python3
"""
Bad Apple Minecraft 羊群显示屏命令生成器
分辨率：32×24（768只羊）
作者：AlexNotFoundBNDS
"""

import cv2
import numpy as np
import os
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed

class BadAppleMinecraftConverter:
    def __init__(self, video_path="badapple.mp4", output_dir="badapple_mc", display_width=32, display_height=24):
        self.video_path = video_path
        self.output_dir = Path(output_dir)
        self.frames_dir = self.output_dir / "frames"
        
        # 显示屏配置
        self.display_width = display_width   # 羊的列数
        self.display_height = display_height  # 羊的行数
        self.total_pixels = self.display_width * self.display_height
        
        # 视频处理配置
        self.target_fps = 10      # 目标帧率（10fps）
        self.threshold = 128      # 二值化阈值
        
        # Minecraft配置
        self.base_x = 0           # 显示屏左上角X坐标
        self.base_y = 4           # 显示屏Y坐标（地面以上）
        self.base_z = 0           # 显示屏左上角Z坐标
        self.pixel_spacing = 1    # 羊之间的间距
        
        # 创建输出目录
        os.makedirs(self.frames_dir, exist_ok=True)
        
        # 初始化羊坐标映射
        self.sheep_coordinates = self._generate_sheep_coordinates()
        
    def _generate_sheep_coordinates(self):
        """生成每只羊的坐标和标签映射"""
        coordinates = {}
        for row in range(self.display_height):
            for col in range(self.display_width):
                # Minecraft坐标：X向右增加，Z向里增加
                x = self.base_x + col * self.pixel_spacing
                y = self.base_y
                z = self.base_z + row * self.pixel_spacing
                
                # 唯一标签：pixel_x_z（使用实际坐标）
                tag = f"pixel_{col}_{row}"
                
                coordinates[(col, row)] = {
                    'x': x,
                    'y': y,
                    'z': z,
                    'tag': tag,
                    'index': row * self.display_width + col
                }
        return coordinates
    
    def extract_and_process_frames(self):
        """提取视频帧并进行处理"""
        print("正在提取视频帧...")
        
        cap = cv2.VideoCapture(self.video_path)
        if not cap.isOpened():
            raise ValueError(f"无法打开视频文件: {self.video_path}")
        
        # 获取视频信息
        original_fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        video_duration = total_frames / original_fps
        
        print(f"视频信息: {total_frames}帧, {original_fps}fps, 时长: {video_duration:.2f}秒")
        
        # 计算跳帧间隔以达到目标帧率
        frame_skip = max(1, int(original_fps / self.target_fps))
        processed_frames = total_frames // frame_skip
        print(f"目标帧率: {self.target_fps}fps, 跳帧间隔: {frame_skip}, 处理帧数: {processed_frames}")
        
        # 提取和处理帧
        frame_data_list = []
        frame_count = 0
        saved_frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # 跳帧处理
            if frame_count % frame_skip == 0:
                # 转换为灰度图
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                # 调整大小为显示屏分辨率
                resized = cv2.resize(gray, (self.display_width, self.display_height))
                
                # 二值化处理（0:白色羊毛, 1:黑色羊毛）
                _, binary = cv2.threshold(resized, self.threshold, 1, cv2.THRESH_BINARY_INV)
                
                # 保存处理后的帧（用于调试）
                debug_frame = (binary * 255).astype(np.uint8)
                cv2.imwrite(str(self.frames_dir / f"frame_{saved_frame_count:04d}.png"), debug_frame)
                
                # 将帧数据展平为一维数组
                frame_data = binary.flatten().tolist()
                frame_data_list.append(frame_data)
                
                saved_frame_count += 1
                if saved_frame_count % 100 == 0:
                    print(f"已处理 {saved_frame_count} 帧")
            
            frame_count += 1
        
        cap.release()
        print(f"帧处理完成，共处理 {len(frame_data_list)} 帧")
        
        return frame_data_list
    
    def generate_difference_commands(self, current_frame, previous_frame, frame_index):
        """生成差异更新命令"""
        commands = []
        
        # 检查每只羊是否需要更新
        for (col, row), sheep_info in self.sheep_coordinates.items():
            idx = sheep_info['index']
            
            # 只处理颜色变化的羊
            if previous_frame is None or current_frame[idx] != previous_frame[idx]:
                color = 15 if current_frame[idx] == 1 else 0  # 1:黑色, 0:白色
                
                # 使用标签选择器确保唯一性
                tag = sheep_info['tag']
                x, y, z = sheep_info['x'], sheep_info['y'], sheep_info['z']
                
                # 创建命令：使用标签选择特定羊并更新颜色
                # 注意：我们使用坐标+标签双重选择确保唯一性
                # cmd = f"execute as @e[type=minecraft:sheep,x={x},y={y},z={z},distance=..0.5,tag={tag},limit=1] run data merge entity @s {{Color:{color}b}}"
                cmd = f"execute as @e[tag={tag}] run data merge entity @s {{Color:{color}b}}"
                commands.append(cmd)
        
        return commands
    
    def generate_frame_function(self, frame_data, frame_index, previous_frame_data):
        """生成单个帧的.mcfunction文件"""
        commands = self.generate_difference_commands(frame_data, previous_frame_data, frame_index)
        
        # 为第一帧或关键帧添加额外信息（确保羊的状态正确）
        if previous_frame_data is None or frame_index % 300 == 0:  # 每5秒重置一次
            commands.insert(0, "# 关键帧 - 确保所有羊状态正确")
            commands.insert(1, "# 防止羊乱动或消失")
            commands.insert(2, f"execute as @e[type=minecraft:sheep,tag=pixel_] run data merge entity @s {{NoAI:1b,Silent:1b,Invulnerable:1b,PersistenceRequired:1b,Age:0}}")
        
        # 保存到文件
        datapack_funcs_dir = self.output_dir / "badapple_data_pack" / "data" / "badapple" / "function"
        os.makedirs(datapack_funcs_dir, exist_ok=True) # 确保目录存在
        func_file = datapack_funcs_dir / f"frame_{frame_index:04d}.mcfunction" # 修改路径

        with open(func_file, 'w', encoding='utf-8') as f:
            f.write("\n".join(commands))
        
        return len(commands), frame_index
    
    def generate_all_frames(self, frame_data_list):
        """生成所有帧的命令函数（使用并行处理）"""
        print("正在生成命令函数...")
        
        total_commands = 0
        frame_stats = []
        
        # 使用进程池加速处理
        with ProcessPoolExecutor(max_workers=os.cpu_count()) as executor:
            futures = []
            
            # 提交所有帧的处理任务
            previous_frame = None
            for idx, frame_data in enumerate(frame_data_list):
                future = executor.submit(
                    self.generate_frame_function,
                    frame_data, idx, previous_frame
                )
                futures.append(future)
                previous_frame = frame_data
            
            # 收集结果
            for future in as_completed(futures):
                try:
                    num_commands, frame_idx = future.result()
                    total_commands += num_commands
                    frame_stats.append((frame_idx, num_commands))
                    
                    if frame_idx % 50 == 0:
                        print(f"已生成第 {frame_idx} 帧命令 ({num_commands} 条命令)")
                except Exception as e:
                    print(f"处理帧时出错: {e}")
        
        # 统计信息
        avg_commands = total_commands / len(frame_data_list)
        print(f"\n命令生成完成!")
        print(f"总帧数: {len(frame_data_list)}")
        print(f"总命令数: {total_commands}")
        print(f"平均每帧命令: {avg_commands:.1f}")
        print(f"优化率: {(1 - avg_commands / self.total_pixels) * 100:.1f}%")
        
        return frame_stats
    
    def generate_control_functions(self, total_frames):
        """生成控制播放的函数"""
        print("正在生成控制函数...")

        # 定义数据包内函数的最终输出路径
        datapack_funcs_dir = self.output_dir / "badapple_data_pack" / "data" / "badapple" / "function"
        os.makedirs(datapack_funcs_dir, exist_ok=True)
        
        # 1. 主播放函数
        main_func = datapack_funcs_dir / "play.mcfunction"
        with open(main_func, 'w', encoding='utf-8') as f:
            f.write("""# Bad Apple 播放主函数
# 初始化计分板
scoreboard objectives add badapple_frame dummy
scoreboard objectives add badapple_timer dummy

# 设置初始帧
scoreboard players set current_frame badapple_frame 0
scoreboard players set frame_timer badapple_timer 0

# 开始播放循环
function badapple:play_next
""")
        
        # 2. 下一帧播放函数
        play_next = datapack_funcs_dir / "play_next.mcfunction"
        commands = ["# 播放下一帧并安排下一帧"]
        
        # 添加所有帧的条件执行
        for i in range(total_frames):
            commands.append(f"execute if score current_frame badapple_frame matches {i} run function badapple:frame_{i:04d}")
        
        # 增加帧计数
        commands.append("scoreboard players add current_frame badapple_frame 1")
        
        # 循环播放（如果到达最后一帧，回到第一帧）
        commands.append(f"execute if score current_frame badapple_frame matches {total_frames}.. run scoreboard players set current_frame badapple_frame 0")
        
        # 安排下一帧（10fps = 2ticks/帧）
        commands.append("schedule function badapple:play_next 2t")
        
        with open(play_next, 'w', encoding='utf-8') as f:
            f.write("\n".join(commands))
        
        # 3. 停止播放函数
        stop_func = datapack_funcs_dir / "stop.mcfunction"
        with open(stop_func, 'w', encoding='utf-8') as f:
            f.write("""# 停止播放
schedule clear badapple:play_next
say 播放已停止
""")
        
        # 4. 重置函数
        reset_func = datapack_funcs_dir / "reset.mcfunction"
        with open(reset_func, 'w', encoding='utf-8') as f:
            f.write("""# 重置播放器
scoreboard players set current_frame badapple_frame 0
scoreboard players set frame_timer badapple_timer 0
say 播放器已重置
""")
        
        # 生成清理函数
        clear_func = datapack_funcs_dir / "clear_sheep.mcfunction"
        with open(clear_func, 'w', encoding='utf-8') as f:
            f.write("""# 清理所有显示屏羊
execute as @e[type=minecraft:sheep,tag=badapple_display] run kill @s
say 已清理所有显示屏羊
""")
        
        print("控制函数生成完成!")
    
    def generate_sheep_spawn_function(self):
        """生成羊群生成函数 (使用动态坐标)"""
        print("正在生成羊群生成函数...")
        
        # 定义数据包内函数的最终输出路径
        datapack_funcs_dir = self.output_dir / "badapple_data_pack" / "data" / "badapple" / "function"
        os.makedirs(datapack_funcs_dir, exist_ok=True)
        
        # spawn_func = datapack_funcs_dir / "spawn_sheep.mcfunction"
        # commands = [
        #     "# 生成Bad Apple显示屏羊群 (动态坐标版)",
        #     "# 分辨率: {self.display_width}×{self.display_height}",
        #     "# 使用前请用 /function badapple:set_corner 设置左上角坐标",
        #     "",
        #     "# 初始化计分板（如果未初始化）",
        #     "scoreboard objectives add badapple_x dummy",
        #     "scoreboard objectives add badapple_y dummy",
        #     "scoreboard objectives add badapple_z dummy",
        #     "",
        #     "# 检查坐标是否已设置，若未设置则使用默认值 (~ ~4 ~)",
        #     "execute unless score display_x badapple_x matches .. run scoreboard players set display_x badapple_x 0",
        #     "execute unless score display_y badapple_y matches .. run scoreboard players set display_y badapple_y 4",
        #     "execute unless score display_z badapple_z matches .. run scoreboard players set display_z badapple_z 0",
        #     "",
        #     "# 在计分板设定的坐标位置执行生成命令",
        #     "execute positioned ~ ~ ~ run function badapple:spawn",
        #     "",
        #     "say 羊群显示屏已生成！"
        # ]
        
        # with open(spawn_func, 'w', encoding='utf-8') as f:
        #     f.write("\n".join(commands))

        direction_reset_func = datapack_funcs_dir / 'direction_reset.mcfunciton'
        direction_reset_commands = [
            "execute as @p at @s run teleport @s ~ ~ ~ ~10 ~"
        ]
        with open(direction_reset_func, 'w', encoding='utf-8') as f:
            f.write("\n".join(direction_reset_commands))

        
        spawn_function = datapack_funcs_dir / "spawn.mcfunction"
        inner_commands = [
            "# 以当前位置(~ ~ ~)为显示屏的左上角生成羊群",
            "# 面向方向为短边，面向方向的左侧为长边"
        ]
        
        # 生成每只羊的命令 (使用相对偏移坐标)
        for (col, row), sheep_info in self.sheep_coordinates.items():
            tag = sheep_info['tag']
            # 相对偏移：X=列数，Y=0，Z=行数 (Y固定为地面以上4格)
            x_offset = col
            y_offset = 0  # 因为基准坐标已包含Y值，这里相对偏移为0
            z_offset = row
            
            cmd = f"summon minecraft:sheep ^{x_offset} ^{y_offset} ^{z_offset} {{NoAI:1b,Silent:1b,Invulnerable:1b,PersistenceRequired:1b,Tags:[\"badapple_display\",\"{tag}\"],Color:0b}}"
            inner_commands.append(cmd)
        
        with open(spawn_function, 'w', encoding='utf-8') as f:
            f.write("\n".join(inner_commands))
        
        # # 生成设置坐标的函数
        # set_corner_func = datapack_funcs_dir / "set_corner.mcfunction"
        # set_corner_commands = [
        #     "# 设置显示屏左上角坐标",
        #     "# 用法: /function badapple:set_corner {0:x,1:y,2:z}",
        #     "",
        #     "scoreboard objectives add badapple_x dummy",
        #     "scoreboard objectives add badapple_y dummy",
        #     "scoreboard objectives add badapple_z dummy",
        #     "",
        #     "# 将当前执行位置的坐标存入计分板",
        #     "execute store result score display_x badapple_x run data get entity @s Pos[0] 1",
        #     "execute store result score display_y badapple_y run data get entity @s Pos[1] 1",
        #     "execute store result score display_z badapple_z run data get entity @s Pos[2] 1",
        #     "",
        #     "say 已设置显示屏左上角坐标为: X=$(display_x), Y=$(display_y), Z=$(display_z)",
        #     "say 现在可以使用 /function badapple:spawn_sheep 生成羊群。"
        # ]
        
        # with open(set_corner_func, 'w', encoding='utf-8') as f:
        #     f.write("\n".join(set_corner_commands))
        
        print("羊群生成函数完成! ")
    
    def generate_pack_mcmeta(self):
        """生成数据包元数据文件"""
        pack_dir = self.output_dir / "badapple_data_pack"
        os.makedirs(pack_dir, exist_ok=True)
        
        # pack.mcmeta
        mcmeta = {
            "pack": {
                "description": "Bad Apple Player",
                "min_format": [94, 1],
                "max_format": 94
            }
        }
        
        with open(pack_dir / "pack.mcmeta", 'w', encoding='utf-8') as f:
            json.dump(mcmeta, f, indent=2)
        
        print(f"数据包已生成到: {pack_dir}")
        
        # 生成安装说明
        readme = self.output_dir / "README.txt"
        with open(readme, 'w', encoding='utf-8') as f:
            f.write("""Bad Apple Minecraft 羊群显示屏 - 安装说明
作者: AlexNotFoundBNDS
================================================

1. 安装数据包:
   将生成的 'badapple_data_pack' 文件夹复制到你的世界文件夹的 'datapacks' 目录中

2. 在游戏中执行:
   /reload  # 重新加载数据包

3. 设定显示屏位置
   /function badapple:set_corner <x> <y> <z>
   设置显示屏左上角坐标
   
3. 生成显示屏羊群:
   /function badapple:spawn_sheep
   （注意：确保在超平坦世界的空旷区域执行）
   
4. 开始播放:
   /function badapple:play
   
5. 停止播放:
   /function badapple:stop
   
6. 重置播放器:
   /function badapple:reset
   
7. 清理羊群:
   /function badapple:clear_sheep

显示屏信息:
- 分辨率: 32×24 (768只羊)
- 位置: X=0~31, Y=4, Z=0~23
- 帧率: 10fps
- 总时长: 约3分39秒

注意事项:
1. 确保游戏规则 'commandBlockOutput' 为 false 以减少刷屏
2. 建议在超平坦世界生成，避免地形干扰
3. 播放时建议保持一定距离观看效果更佳

优化特性:
- 差异帧更新：只更新颜色变化的羊
- 每帧平均更新约150-300只羊（而非全部768只）
- 使用标签系统确保每只羊唯一标识
""")
    
    def run(self):
        """运行完整转换流程"""
        print("=" * 60)
        print("Bad Apple Minecraft 羊群显示屏命令生成器")
        print("作者: AlexNotFoundBNDS")
        print("=" * 60)
        
        try:
            # 步骤1: 提取和处理视频帧
            frame_data_list = self.extract_and_process_frames()
            
            # 步骤2: 生成所有帧的命令函数
            frame_stats = self.generate_all_frames(frame_data_list)
            
            # 步骤3: 生成羊群生成函数
            self.generate_sheep_spawn_function()
            
            # 步骤4: 生成控制函数
            self.generate_control_functions(len(frame_data_list))
            
            # 步骤5: 生成数据包
            self.generate_pack_mcmeta()
            
            # 生成性能报告
            self.generate_performance_report(frame_stats)
            
            print("\n" + "=" * 60)
            print("转换完成!")
            print(f"所有文件已保存到: {self.output_dir}")
            print("请查看 README.txt 获取安装说明")
            print("=" * 60)
            
        except Exception as e:
            print(f"转换过程中出错: {e}")
            import traceback
            traceback.print_exc()
    
    def generate_performance_report(self, frame_stats):
        """生成性能报告"""
        report_file = self.output_dir / "performance_report.txt"
        
        # 提取统计信息
        frame_indices = [s[0] for s in frame_stats]
        command_counts = [s[1] for s in frame_stats]
        
        avg_commands = sum(command_counts) / len(command_counts)
        max_commands = max(command_counts)
        min_commands = min(command_counts)
        
        # 计算不同变化率区间的帧数
        low_change = sum(1 for c in command_counts if c <= self.total_pixels * 0.1)
        med_change = sum(1 for c in command_counts if self.total_pixels * 0.1 < c <= self.total_pixels * 0.3)
        high_change = sum(1 for c in command_counts if c > self.total_pixels * 0.3)
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("Bad Apple 羊群显示屏性能报告\n")
            f.write("作者: AlexNotFoundBNDS\n")
            f.write("=" * 50 + "\n\n")
            
            f.write("基础配置:\n")
            f.write(f"  显示屏分辨率: {self.display_width}×{self.display_height} = {self.total_pixels} 只羊\n")
            f.write(f"  目标帧率: {self.target_fps} fps\n")
            f.write(f"  总帧数: {len(frame_stats)}\n")
            f.write(f"  总播放时间: {len(frame_stats)/self.target_fps:.1f} 秒\n\n")
            
            f.write("命令统计:\n")
            f.write(f"  平均每帧命令数: {avg_commands:.1f}\n")
            f.write(f"  最少命令/帧: {min_commands}\n")
            f.write(f"  最多命令/帧: {max_commands}\n")
            f.write(f"  优化率: {(1 - avg_commands / self.total_pixels) * 100:.1f}%\n\n")
            
            f.write("变化率分布:\n")
            f.write(f"  低变化 (<10%): {low_change} 帧 ({low_change/len(frame_stats)*100:.1f}%)\n")
            f.write(f"  中变化 (10-30%): {med_change} 帧 ({med_change/len(frame_stats)*100:.1f}%)\n")
            f.write(f"  高变化 (>30%): {high_change} 帧 ({high_change/len(frame_stats)*100:.1f}%)\n\n")
            
            f.write("性能预估 (基于每tick 65,536命令限制):\n")
            f.write(f"  每帧命令数峰值: {max_commands}\n")
            f.write(f"  理论帧率上限: {min(20, 65536//max_commands)} fps\n")
            f.write(f"  推荐帧率: {self.target_fps} fps (安全)\n\n")
            
            f.write("最耗资源的帧 (前10):\n")
            sorted_stats = sorted(frame_stats, key=lambda x: x[1], reverse=True)[:10]
            for idx, count in sorted_stats:
                change_percent = count / self.total_pixels * 100
                f.write(f"  帧 {idx:04d}: {count} 条命令 ({change_percent:.1f}% 变化)\n")

def main():
    """主函数"""
    print("请选择显示屏分辨率：")
    print("1. 32x24 (768只羊)")
    print("2. 48x36 (1728只羊)")
    print("2. 64x48 (3072只羊)")
    choice = input("请输入选项 (1 或 2 或 3): ").strip()
    
    if choice == '1':
        display_width, display_height = 32, 24
    elif choice == '2':
        display_width, display_height = 48, 36
    elif choice == '3':
        display_width, display_height = 64, 48
    else:
        print("无效选择，默认使用 32x24")
        display_width, display_height = 32, 24
    
    converter = BadAppleMinecraftConverter(
        video_path="badapple.mp4",  # 你的Bad Apple视频文件
        output_dir="badapple_output",  # 输出目录
        display_width=display_width,
        display_height=display_height
    )
    converter.run()

if __name__ == "__main__":
    main()