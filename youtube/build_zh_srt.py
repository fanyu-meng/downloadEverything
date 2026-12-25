import sys

from vtt_words import words

SEGMENTS = [
    ("My name is Bo Chang", "我叫 Bo Zhang，"),
    ("uh and I'm originally from China", "我来自中国"),
    ("and I lived in Europe for almost like 20 years.", "在欧洲生活了将近 20 年。"),
    ("I graduated in 2000 uh 25 from the Rietveld Academy.", "我 2025 年毕业于里特维尔德艺术学院。"),
    ("Um I think my work usually starts from my personal photo archive.", "我的作品通常从我的私人照片档案开始。"),
    ("So most of the subjects are very close to my life", "所以大部分题材都离我的生活很近，"),
    ("and like you can see my family and my home, my pet birds", "比如你能看到我的家人、我的家、我养的鸟，"),
    ("and sometimes also intriguing things I discovered myself.", "有时也会是我自己发现的有趣事物。"),
    ("And sometimes I took quite a long time in my studio", "有时我会在工作室里花很长时间"),
    ("like searching in my photo archive.", "翻找我的照片档案。"),
    ("Uh I'm searching for those moments which feels a little bit unusual,", "我在寻找那些感觉有点不寻常、"),
    ("weird or even a little bit absurd from the everyday life.", "奇怪，甚至有点荒诞的日常瞬间。"),
    ("So I'm so attracted to this subtle drama and intention", "我特别着迷于这些平凡场景中"),
    ("like in this ordinary scenes.", "那种微妙的戏剧性和张力。"),
    ("And uh from this image um I think sometimes the imagination starts to kick in", "从这些图像出发，有时想象力就开始发挥作用，"),
    ("and I like to tell story which gradually unfolds from those uh from those image.", "我喜欢讲述从这些图像中慢慢展开的故事。"),
    ("And sometimes I have an immediate idea,", "有时我会立刻有个想法："),
    ("hey this is so interesting so I can do something in the painting.", "嘿，这个太有意思了，可以画成一幅画。"),
    ("And sometimes the image stay in my mind for quite a long time.", "有时一张图像会在我脑海里停留很久，"),
    ("So long can be a few months or even a little more than a year", "可能是几个月，甚至一年多，"),
    ("because I feel something more interesting is missing.", "因为我觉得还缺了点更有意思的东西。"),
    ("So it's like a piece of puzzle.", "就像拼图缺了一块。"),
    ("Then when I one day I suddenly have the idea", "然后某一天我突然有了想法，"),
    ("could be that I can take part of the image out of this situation", "可能是把图像的一部分从原来的情境中抽出来，"),
    ("and put it in the new situation", "放进一个新的情境里，"),
    ("or I can play more widely with the perspective or color.", "或者在透视和色彩上做更大胆的尝试。"),
    ("Yeah when I paint I normally start from the background", "画画时我通常从背景开始，"),
    ("and I like to use very diluted paint on the background.", "我喜欢在背景上用非常稀释的颜料。"),
    ("So I like this watery fluid feeling", "我喜欢这种水润流动的感觉，"),
    ("which also uh create some texture which I cannot control, so I really like that.", "它还会产生一些我无法控制的肌理，我很喜欢这一点。"),
    ("And also when you paint with very thin painting,", "而且用很薄的颜料画的时候，"),
    ("it seems like light is shining through", "就好像光能透过来一样，"),
    ("and you can build up multiple layers", "你可以一层一层地叠加，"),
    ("and from the background slowly your subject come into play", "主体会从背景中慢慢浮现出来，"),
    ("like something is growing from the background.", "就像有什么东西从背景里生长出来。"),
    ("And also when I was painting sometimes I like to have the little contrast in the materiality.", "另外，画画时我有时喜欢在材质感上制造一点对比。"),
    ("For example, I paint the background with bigger brush", "比如我会用大一点的笔刷画背景，"),
    ("and it's more loose and even more abstract", "画得更松、甚至更抽象，"),
    ("and when it comes to the bird or the human figure", "而画到鸟或者人物的时候，"),
    ("so I pay a little more tension", "我会更加用心刻画。"),
    ("and I feel this create a nice rhythm", "我觉得这样会形成一种很好的节奏，"),
    ("like some part yeah you know something's going there and it's almost abstract", "有些部分你知道那里有东西，但几乎是抽象的，"),
    ("and then you see more details in other part of the painting.", "而在画面的其他部分你会看到更多细节。"),
    ("And sometimes when I feel it it reach kind of a balance between the representation and", "有时当我感觉画面在具象表现"),
    ("yeah I called it abstraction or the physical process then I feel I'm happy.", "与抽象（或者说绘画过程）之间达到平衡时，我就满意了。"),
    ("Yeah, but it's hard to tell exactly like when I feel happy,", "但很难说清楚到底什么时候算满意，"),
    ("so you have to feel it and sometimes you have to sleep on it.", "你得靠感觉，有时还得睡一觉再说。"),
    ("The next day you feel oh yeah I think I shouldn't continue", "第二天你会觉得：嗯，我不该再画下去了，"),
    ("because then the best moment is gone.", "否则最好的那一刻就没了。"),
    ("I think in my paintings I like to achieve something which is slightly off", "在我的画里，我想达到一种略微有点“偏离”、"),
    ("slightly out of reach", "略微触不可及的感觉。"),
    ("like you I like the scene to be still pretty much recognizable", "我希望场景仍然很容易辨认，"),
    ("to feel okay I know this this place so it's a home setting", "让你觉得：嗯，我认识这个地方，这是一个家，"),
    ("but there's something just not not so right.", "但总有什么地方不太对劲。"),
    ("So for example the color can be different", "比如颜色可能不一样，"),
    ("or I play a little with the perspective", "或者我在透视上做一点变化，"),
    ("or you see some little unexpected elements happening there which doesn't make sense.", "又或者你会看到一些意想不到、说不通的小元素出现在画面里。"),
]


def fmt(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


MAX_CHARS = 21
BREAKS = "，、：；。）"


def split_cue(s, e, zh):
    if len(zh) <= MAX_CHARS:
        return [[s, e, zh]]
    mid = len(zh) / 2
    cuts = [i + 1 for i, c in enumerate(zh[:-1]) if c in BREAKS]
    cut = min(cuts, key=lambda i: abs(i - mid)) if cuts else round(mid)
    if not 4 <= cut <= len(zh) - 4:
        cut = round(mid)
    t = s + (e - s) * cut / len(zh)
    return split_cue(s, t, zh[:cut]) + split_cue(t, e, zh[cut:])


def build(vtt, out):
    ws = words(vtt)
    tokens = sum(len(en.split()) for en, _ in SEGMENTS)
    if tokens != len(ws):
        sys.exit(f"token mismatch: segments {tokens}, vtt {len(ws)}")
    cues, i = [], 0
    for en, zh in SEGMENTS:
        n = len(en.split())
        assert [w for _, w in ws[i:i + n]] == en.split(), en
        cues.append([ws[i][0], ws[i + n - 1][0] + 0.8, zh])
        i += n
    for a, b in zip(cues, cues[1:]):
        a[1] = min(max(a[1], b[0] - 1.5), b[0] - 0.05)
    cues = [part for cue in cues for part in split_cue(*cue)]
    with open(out, "w", encoding="utf-8") as f:
        for k, (s, e, zh) in enumerate(cues, 1):
            f.write(f"{k}\n{fmt(s)} --> {fmt(e)}\n{zh}\n\n")
    print(f"wrote {len(cues)} cues to {out}")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
