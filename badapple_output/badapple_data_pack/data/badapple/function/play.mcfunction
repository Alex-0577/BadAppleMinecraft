# Bad Apple 播放主函数
# 初始化计分板
scoreboard objectives add badapple_frame dummy
scoreboard objectives add badapple_timer dummy

# 设置初始帧
scoreboard players set current_frame badapple_frame 0
scoreboard players set frame_timer badapple_timer 0

# 开始播放循环
function badapple:play_next
