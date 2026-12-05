from pathlib import Path
from json import loads
from PIL import Image, ImageDraw, ImageFont, ImageOps

tmp=Path(__file__).parent
root=tmp.parents[1]
save=root/"output/amazon-image-jobs/1017-1055-banana-review"
save.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",27)
preview=Image.new("RGB",(1152,1240),"#edf1ef")
draw=ImageDraw.Draw(preview)
rows=[]
prompts=[]
for y,product in enumerate(("1017","1055")):
    for x,iteration in enumerate((1,2)):
        job=tmp/f"banana-{product}-main-v{iteration}.json"
        sent=loads(job.read_text(encoding="utf-8"))
        response=loads(Path(str(job)+".result.json").read_text(encoding="utf-8"))
        asset=Path(response["structuredContent"]["file_path"])
        with Image.open(asset) as im:
            assert (im.format,im.mode,im.size)==("JPEG","RGB",(2048,2048))
            sample=[im.getpixel(p) for p in ((0,0),(1024,12),(2047,0),(0,2047),(2047,2047))]
            preview.paste(ImageOps.contain(im,(552,552)),(576*x+12,620*y+48))
        draw.text((576*x+13,620*y+9),f"{product} · V{iteration} · 未准出",font=font,fill="#273935")
        checks=f"背景取样 {sample}。" if product=="1017" else "暗夜开发首图候选。"
        rows.append(f"- {product} V{iteration} · {asset.name} · 2048 × 2048 RGB JPEG。{checks}")
        prompts.append(f"## {product} V{iteration}\n\n{sent['arguments']['prompt']}\n")
preview.save(save/"Banana-两款首图复检预览.jpg",quality=94)
header="""# Banana 两款首图复检

模型 nano-banana-2.1-2K，每款两次，共四图。两款均未通过实拍保真，按两轮规则停止、未扩套图。

- 1017 V1 钥匙扣刻字被改写，刷毛与挂环形态丢失。V2 增加刻字参考，刷毛和挂环更明显，但刻字与部分卡片文字仍被改写，白场样点并非全纯白。
- 1055 V1 洋葱玻璃件被拉长，冰柱挂孔偏离。V2 增加固定实拍主体和冰柱近照，洋葱轮廓改善，枝状冰柱仍有新生宽尖齿，部分挂线有断开或分叉。原开发稿暗夜图位按场景评估，白底实售整套及件数证据另行验收。
- 复检由主控、商品保真复检和上架复检共同完成。打回图只保存为候选。

## 影像检验

"""
(save/"Banana-提示词与复检.md").write_text(header+"\n".join(rows)+"\n\n"+"\n".join(prompts),encoding="utf-8")
