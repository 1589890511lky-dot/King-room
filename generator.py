import random
import re
from dataclasses import dataclass


@dataclass
class ScriptResult:
    titles: list[str]
    hook: str
    body: str
    cta: str
    hashtags: list[str]
    tips: str


# —— 抖音图文风（参考探店/美业账号：场景镜头 + emoji 分段 + 客户金句）——

DOUYIN_SEASONAL = [
    "{topic}，就现在安排上！",
    "关于{topic}，今天这条值得收藏。",
    "认真搞{topic}的人，状态真的不一样。",
]

DOUYIN_LENS = [
    "📸 今日镜头｜",
    "💫 今日份记录｜",
    "🎬 今日记录｜",
    "📸 镜头记录｜",
    "💫 {topic}进行时｜",
]

DOUYIN_SCENES = [
    "一位小姐姐的{moment}",
    "老客人的{moment}",
    "闺蜜同行，一起{action}",
    "一对情侣的{moment}",
    "一位认真做自己的她",
    "安静躺下的{moment}",
    "跨越城市再次选择我们的她",
]

DOUYIN_MOMENTS = ["透亮时刻", "养护时光", "变美时刻", "充电时刻", "好状态时刻"]
DOUYIN_ACTIONS = ["变好", "安排上", "打卡", "记录"]

DOUYIN_SCENE_LINES = [
    "不急着改变，是想让自己看起来更清爽一点。",
    "安安静静躺着，把期待交给时间，也交给专业。",
    "别人在赶路，她在认真为自己花时间。",
    "黄气一点点退，透亮一点点来，变化藏在细节里。",
    "每一滴都算数，认真了就一定看得见。",
    "不是张扬的美，是松弛感里的精致。",
]

DOUYIN_QUOTES = [
    '她说："效果自己知道，所以愿意再次选择。"',
    '她说："想干干净净地迎接接下来的日子。"',
    '她说："效果稳，才愿意一次次回来。"',
    '她说："状态好了，做什么都顺。"',
    '她说："到这个年纪，终于懂得对自己好一点。"',
    '他说："两个人一起变好，是最舒服的陪伴。"',
]

DOUYIN_DIAMOND = [
    "把自己交给我们，是对生活质感的一种坚持。",
    "从咨询到体验，每一步都温柔且专业。",
    "看得见的变化，是最有说服力的答案。",
    "为自己花时间，从来不怕多。",
]

DOUYIN_SPARKLE = [
    "认真对自己的人，身体会悄悄给出回应。",
    "变美这件事，慢慢来反而更快。",
    "状态拉满，美得更有底气。",
    "有人陪着照顾自己，真好。",
    "每一句话不用挑明，懂的都懂。",
]

DOUYIN_STAR = [
    "🌟 记录这份温柔的努力。",
    "🌟 记录这位认真又好看的她。",
    "🌟 记录这份跨越城市的信任与认可。",
    "🌟 记录这份默契的陪伴时光。",
    "🌟 记录这一刻安静的美好。",
]

DOUYIN_CTAS = [
    "📸 记录这一刻。",
    "📸 镜头不会说谎，变化都看得见。",
    "💫 想体验的，评论区聊聊你的需求。",
]

TOPIC_TAG_HINTS = {
    "美白": ["美白", "冷白皮", "变白", "好皮肤", "提亮肤色"],
    "睡眠": ["失眠", "好睡眠", "深睡", "抗衰", "好状态"],
    "nad": ["Nad➕", "Nad", "抗衰", "细胞修复", "精力管理"],
    "减脂": ["减脂", "躺着享瘦", "身材管理", "变美逆袭"],
    "护肤": ["护肤", "好皮肤", "皮肤管理", "变美"],
    "气血": ["气血不足", "补充气血", "养身", "健康"],
    "护肝": ["护肝", "醒酒", "健康", "养身"],
}

PLATFORM_TAGS = {
    "抖音": ["真实生活分享计划", "抖音热门", "同城推荐"],
    "快手": ["快手热门", "老铁", "生活记录"],
    "小红书": ["小红书种草", "好物分享", "生活方式"],
    "B站": ["B站", "知识分享", "干货"],
}

# —— 通用模板（非抖音图文主路径时备用）——

HOOKS = {
    "种草": [
        "姐妹们，这个{topic}我真的藏不住了！",
        "用了{topic}之后，我才知道什么叫真香！",
    ],
    "干货": [
        "关于{topic}，90%的人都搞错了这一点。",
        "3分钟讲清楚{topic}，建议先收藏。",
    ],
    "剧情": [
        "我以为{topic}也就那样，直到昨天发生了这件事……",
        "闺蜜问我{topic}怎么样，我沉默了10秒。",
    ],
    "情感": [
        "有些话，只有经历过{topic}的人才懂。",
        "如果你也在为{topic}焦虑，这条是写给你的。",
    ],
    "搞笑": [
        "我发誓，{topic}这件事我能笑一年。",
        "别人做{topic}是专业，我做是行为艺术。",
    ],
    "科普": [
        "{topic}到底是什么？今天用大白话讲明白。",
        "很多人问{topic}，其实核心就这一句话。",
    ],
    "探店": [
        "📸 今日镜头｜关于{topic}，这一条讲清楚。",
        "💫 {topic}进行时｜认真记录每一次改变。",
    ],
}

BODY_PARTS = {
    "种草": [
        "先说痛点：很多人接触{topic}总觉得没效果，其实是方法不对。\n"
        "正确顺序：{step1} → {step2} → {step3}。\n"
        "坚持一周，变化真的很明显。",
    ],
    "干货": [
        "很多人一上来就{wrong}，正确顺序应该是：\n"
        "① {step1}\n② {step2}\n③ {step3}",
    ],
    "剧情": [
        "那天我正准备放弃{topic}，朋友一句话点醒了我。\n"
        "试着换了个思路：先{step1}，再{step2}，事情开始往好的方向走。",
    ],
    "情感": [
        "我们都希望在{topic}这件事上，能轻松一点、笃定一点。\n"
        "没关系，慢慢来，你已经很棒了。",
    ],
    "搞笑": [
        "原计划：{step1} → {step2} → 完美收工。\n"
        "实际：{step1} → 翻车 → 更翻车，但节目效果拉满了。",
    ],
    "科普": [
        "简单说，{topic}可以理解为：{point1}。\n"
        "常见误区是{wrong}，正确做法是{step1}。",
    ],
    "探店": [
        "📸 走进门店的第一感受：干净、专业、没有压迫感。\n"
        "💎 体验下来，{point1}，{point2}。\n"
        "✨ 如果你也在找靠谱的{topic}，这家值得列入清单。",
    ],
}

CTAS = {
    "种草": ["觉得有用先收藏，想同款的评论区见。", "点赞让更多人看到这条真实分享。"],
    "干货": ["先收藏，下次用得上。有问题评论区见。", "关注我，持续更新干货。"],
    "剧情": ["你有过类似经历吗？评论区聊聊。", "有故事也欢迎分享。"],
    "情感": ["送给此刻需要被鼓励的你。", "转发给也在坚持的人。"],
    "搞笑": ["笑到的扣哈哈哈。", "关注我不迷路。"],
    "科普": ["还有疑问直接评论。", "关注我，下期讲更细。"],
    "探店": ["📸 记录这一刻。", "🌟 想预约的评论区扣「想了解」。"],
}

DURATION_HINT = {
    "15": "图文建议 3～4 行正文 + 1 句金句，标签 4～5 个，首屏抓住「镜头感」。",
    "30": "结构：吸睛标题 + 📸镜头行 + 💎客户/亮点 + ✨升华 + 🌟记录收束。",
    "60": "可拆 2 张图：第一张场景+痛点，第二张过程+变化+标签。",
}

AUDIENCE_WORDS = ["打工人", "学生党", "宝妈", "新手小白", "职场人"]
STEPS = ["找准需求", "列出清单", "小步试错", "复盘优化", "坚持记录", "对标学习"]
POINTS = ["性价比高", "上手简单", "效果稳定", "省时省力", "体验舒服"]
WRONGS = ["盲目跟风", "信息堆太满", "没有重点", "一上来就硬广"]


def _fill(template: str, topic: str) -> str:
    return template.format(
        topic=topic,
        step1=random.choice(STEPS),
        step2=random.choice(STEPS),
        step3=random.choice(STEPS),
        point1=random.choice(POINTS),
        point2=random.choice(POINTS),
        point3=random.choice(POINTS),
        wrong=random.choice(WRONGS),
        audience=random.choice(AUDIENCE_WORDS),
        moment=random.choice(DOUYIN_MOMENTS),
        action=random.choice(DOUYIN_ACTIONS),
    )


def _topic_tags(topic: str) -> list[str]:
    tags = []
    lower = topic.lower()
    for key, hints in TOPIC_TAG_HINTS.items():
        if key in topic or key in lower:
            tags.extend(hints)
    clean = re.sub(r"\s+", "", topic)
    if clean:
        tags.insert(0, clean)
    return list(dict.fromkeys(tags))[:6]


def _build_hashtags(topic: str, platform: str, video_type: str) -> list[str]:
    base = _topic_tags(topic)
    extra = PLATFORM_TAGS.get(platform, PLATFORM_TAGS["抖音"])
    if platform == "抖音":
        merged = base + extra + [video_type, "好状态"]
    else:
        merged = [f"#{t}" if not t.startswith("#") else t for t in base]
        merged += [f"#{video_type}"] + extra
    result = []
    for t in merged:
        tag = t if t.startswith("#") else f"#{t}"
        if tag not in result:
            result.append(tag)
    return result[:8]


def _douyin_graphic_copy(topic: str, video_type: str, tone: str) -> tuple[str, str, str, list[str]]:
    """抖音图文笔记体：标题式钩子 + 分段正文 + 软收尾"""
    seasonal = _fill(random.choice(DOUYIN_SEASONAL), topic)
    lens = _fill(random.choice(DOUYIN_LENS), topic)
    scene = _fill(random.choice(DOUYIN_SCENES), topic)
    scene_line = random.choice(DOUYIN_SCENE_LINES)

    hook = f"{seasonal}\n{lens}{scene}"

    body = (
        f"{scene_line}\n"
        f"💎 {random.choice(DOUYIN_QUOTES)}\n"
        f"💎 {random.choice(DOUYIN_DIAMOND)}\n"
        f"✨ {random.choice(DOUYIN_SPARKLE)}\n"
        f"{random.choice(DOUYIN_STAR)}"
    )

    if video_type == "情感":
        body = body.replace("她", "你").replace("变美", "变好")
    elif video_type == "干货":
        body += f"\n\n🔍 要点回顾：{topic}记住「{random.choice(STEPS)}」就够了。"

    if tone == "治愈":
        body += "\n\n🌿 慢慢来，你值得被温柔对待。"
    elif tone == "热血":
        body = body.replace("。", "！")

    cta = random.choice(DOUYIN_CTAS)

    titles = [
        f"{seasonal.split('，')[0]}！{lens}{scene.split('，')[0]}",
        f"{lens}{topic}｜{random.choice(DOUYIN_MOMENTS)}",
        f"📸 {topic}｜{random.choice(['认真的人就看得见', '效果不说谎', '记录每一次变好'])}",
    ]

    return hook, body, cta, titles


def _xiaohongshu_style(topic: str, video_type: str) -> tuple[str, str, str, list[str]]:
    hook = _fill(random.choice(HOOKS.get(video_type, HOOKS["种草"])), topic)
    body = _fill(random.choice(BODY_PARTS.get(video_type, BODY_PARTS["种草"])), topic)
    cta = random.choice(CTAS.get(video_type, CTAS["种草"]))
    titles = [
        f"真心建议｜{topic}一定要知道这3点",
        f"后悔没早懂｜{topic}正确打开方式",
        f"{topic}干货帖｜收藏慢慢看",
    ]
    return hook, body, cta, titles


def generate(
    topic: str,
    video_type: str,
    platform: str,
    duration: str,
    tone: str,
) -> ScriptResult:
    topic = topic.strip() or "你的主题"
    video_type = video_type if video_type in HOOKS else "种草"
    platform = platform if platform in PLATFORM_TAGS else "抖音"

    use_douyin_graphic = platform == "抖音" or video_type == "探店"

    if use_douyin_graphic:
        hook, body, cta, titles = _douyin_graphic_copy(topic, video_type, tone)
        tips = (
            f"【抖音图文参考风格】镜头感记录 + 💎✨🌟 分段｜"
            f"时长 {duration} 秒｜{DURATION_HINT.get(duration, DURATION_HINT['30'])}\n"
            f"参考要点：场景化人物（小姐姐/闺蜜/情侣）+ 客户原话金句 + 密集话题标签。"
        )
    elif platform == "小红书":
        hook, body, cta, titles = _xiaohongshu_style(topic, video_type)
        if tone == "治愈":
            body += "\n\n愿你今天也被温柔以待 🌸"
        tips = f"平台：小红书｜建议标题带情绪词 + 干货分段｜{DURATION_HINT.get(duration, DURATION_HINT['30'])}"
    else:
        hook = _fill(random.choice(HOOKS.get(video_type, HOOKS["干货"])), topic)
        body = _fill(random.choice(BODY_PARTS.get(video_type, BODY_PARTS["干货"])), topic)
        cta = random.choice(CTAS.get(video_type, CTAS["干货"]))
        titles = [
            f"{topic}｜{video_type}必看，第3点太关键",
            f"关于{topic}，我只说3句大实话",
            f"别再踩坑了！{topic}正确打开方式",
        ]
        if tone == "热血":
            body = body.replace("。", "！")
        elif tone == "治愈":
            body += "\n\n愿你今天也能被温柔以待。"
        tips = f"平台：{platform}｜时长 {duration} 秒｜{DURATION_HINT.get(duration, DURATION_HINT['30'])}"

    hashtags = _build_hashtags(topic, platform, video_type)

    return ScriptResult(
        titles=titles,
        hook=hook,
        body=body,
        cta=cta,
        hashtags=hashtags,
        tips=tips,
    )
