# 生成Bad Apple显示屏羊群 (动态坐标版)
# 分辨率: {self.display_width}×{self.display_height}
# 使用前请用 /function badapple:set_corner 设置左上角坐标

# 初始化计分板（如果未初始化）
scoreboard objectives add badapple_x dummy
scoreboard objectives add badapple_y dummy
scoreboard objectives add badapple_z dummy

# 检查坐标是否已设置，若未设置则使用默认值 (~ ~4 ~)
execute unless score display_x badapple_x matches .. run scoreboard players set display_x badapple_x 0
execute unless score display_y badapple_y matches .. run scoreboard players set display_y badapple_y 4
execute unless score display_z badapple_z matches .. run scoreboard players set display_z badapple_z 0

# 在计分板设定的坐标位置执行生成命令
execute positioned ~ ~ ~ run function badapple:spawn

say 羊群显示屏已生成！