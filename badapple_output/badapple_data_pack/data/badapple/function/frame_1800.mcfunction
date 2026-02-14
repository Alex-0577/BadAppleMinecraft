# 关键帧 - 确保所有羊状态正确
# 防止羊乱动或消失
execute as @e[type=minecraft:sheep,tag=pixel_] run data merge entity @s {NoAI:1b,Silent:1b,Invulnerable:1b,PersistenceRequired:1b,Age:0}
execute as @e[tag=pixel_12_0] run data merge entity @s {Color:0b}
execute as @e[tag=pixel_13_0] run data merge entity @s {Color:0b}
execute as @e[tag=pixel_15_0] run data merge entity @s {Color:0b}
execute as @e[tag=pixel_16_0] run data merge entity @s {Color:0b}
execute as @e[tag=pixel_12_3] run data merge entity @s {Color:15b}
execute as @e[tag=pixel_16_3] run data merge entity @s {Color:15b}
execute as @e[tag=pixel_16_4] run data merge entity @s {Color:15b}
execute as @e[tag=pixel_11_6] run data merge entity @s {Color:0b}
execute as @e[tag=pixel_12_6] run data merge entity @s {Color:0b}
execute as @e[tag=pixel_15_6] run data merge entity @s {Color:15b}
execute as @e[tag=pixel_15_7] run data merge entity @s {Color:15b}
execute as @e[tag=pixel_11_8] run data merge entity @s {Color:15b}
execute as @e[tag=pixel_14_9] run data merge entity @s {Color:15b}
execute as @e[tag=pixel_12_10] run data merge entity @s {Color:15b}
execute as @e[tag=pixel_12_11] run data merge entity @s {Color:0b}
execute as @e[tag=pixel_14_12] run data merge entity @s {Color:15b}
execute as @e[tag=pixel_14_13] run data merge entity @s {Color:15b}
execute as @e[tag=pixel_13_14] run data merge entity @s {Color:15b}