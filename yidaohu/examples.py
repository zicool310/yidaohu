"""Built-in example storyboards.

The Shenyang example is the 21-shot sequence this project grew out of:
7 landmarks, 7 culture shots and 7 food shots, interleaved so the arc
material changes category on every cut.
"""

from __future__ import annotations

from .core import Shot, Storyboard

_SHENYANG_SHOTS = [
    # (title, title_en, category, arc_surface, peek)
    ("沈阳故宫", "SHENYANG IMPERIAL PALACE", "landmark",
     "金色琉璃瓦屋面形成的弧面，瓦当与脊兽纹理清晰", "大政殿屋脊一角"),
    ("盛京宫灯", "SHENGJING PALACE LANTERN", "culture",
     "红色宫灯灯体本身的弧面，流苏垂在弧下", "深色屋檐剪影"),
    ("沈阳鸡架", "SHENYANG CHICKEN RACK", "food",
     "炭火与烤鸡架堆成的暖色弧丘，油光与火星", "一缕青烟"),
    ("辽宁彩电塔", "LIAONING TV TOWER", "landmark",
     "金色穹顶弧面实心填满下半部", "飞碟形塔楼与红白天线，塔身下段不露"),
    ("东北大鼓", "NORTHEAST DRUM", "culture",
     "红色鼓身与鼓面形成的弧面", "鼓手上半身与举起的鼓槌"),
    ("老四季抻面", "HAND-PULLED NOODLES", "food",
     "面条堆成的穹顶弧面，单根面条清晰", "筷子挑起一束面"),
    ("方圆大厦", "FANGYUAN BUILDING", "landmark",
     "铜钱形立面上沿自身的弧，幕墙放大横贯全宽", "方孔居中，只露建筑上半部"),
    ("二人转", "ERRENZHUAN", "culture",
     "红色扇面展开形成的弧面", "演员的手与扇骨"),
    ("老边饺子", "LAOBIAN DUMPLINGS", "food",
     "蒸笼与饺子形成的弧面，褶纹清晰", "升起的蒸汽"),
    ("盛京大剧院", "SHENGJING GRAND THEATRE", "landmark",
     "钻石形玻璃外壳自身的弧面，幕墙反光", "外壳顶部尖角"),
    ("沈阳剪纸", "PAPER CUTTING", "culture",
     "红色剪纸弧形纹样铺满弧面", "剪刀尖与一片纸屑"),
    ("冻梨", "FROZEN PEAR", "food",
     "冻梨梨身弧面，冰霜与果皮质感", "梨梗居中"),
    ("沈阳站", "SHENYANG STATION", "landmark",
     "绿色站房穹顶上沿的弧", "钟楼顶部"),
    ("玉猪龙", "JADE PIG DRAGON", "culture",
     "玉猪龙玉身弯曲成的弧面，玉质温润", "龙首"),
    ("八王寺汽水", "BAWANGSI SODA", "food",
     "玻璃汽水瓶肩部的弧面，气泡上升", "瓶盖与一串气泡"),
    ("张氏帅府", "ZHANG'S MANSION", "landmark",
     "大青楼穹顶的弧面", "青砖立面局部与窗框"),
    ("评剧头面", "PINGJU HEADDRESS", "culture",
     "头面珠饰连成的弧线，珠光细腻", "演员侧影局部"),
    ("西塔冷面", "XITA COLD NOODLES", "food",
     "冷面碗中汤面形成的弧面，荞麦面纹理", "半个鸡蛋与辣白菜，只出现一份"),
    ("浑河大桥", "HUNHE BRIDGE", "landmark",
     "桥拱上沿的弧，钢结构质感", "斜拉索与桥塔顶部"),
    ("北市场庙会", "BEISHICHANG TEMPLE FAIR", "culture",
     "红灯笼群下沿连成的弧面，暖光", "庙会屋檐一角"),
    ("中街冰点", "ZHONGJIE ICE CREAM", "food",
     "冰淇淋球的弧面，奶油纹理", "华夫筒尖"),
]


def shenyang() -> Storyboard:
    return Storyboard(
        title="沈阳 · 一道弧",
        city="沈阳",
        shots=[
            Shot(title=title, title_en=title_en, category=category,
                 arc_surface=surface, peek=peek)
            for title, title_en, category, surface, peek in _SHENYANG_SHOTS
        ],
    )


EXAMPLES = {"shenyang": shenyang}
