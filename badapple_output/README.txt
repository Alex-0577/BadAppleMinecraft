Bad Apple Minecraft 羊群显示屏 - 安装说明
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
