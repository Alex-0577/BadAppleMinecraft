# 设置显示屏左上角坐标
# 用法: /function badapple:set_corner {0:x,1:y,2:z}

scoreboard objectives add badapple_x dummy
scoreboard objectives add badapple_y dummy
scoreboard objectives add badapple_z dummy

# 将当前执行位置的坐标存入计分板
execute store result score display_x badapple_x run data get entity @s Pos[0] 1
execute store result score display_y badapple_y run data get entity @s Pos[1] 1
execute store result score display_z badapple_z run data get entity @s Pos[2] 1

say 已设置显示屏左上角坐标为: X=$(display_x), Y=$(display_y), Z=$(display_z)
say 现在可以使用 /function badapple:spawn_sheep 生成羊群。