from banana_tasks import task, photo, sheet, ROOT, DELIVERY
from finish import hook
from make import backdrop, cut, BALLS, ICICLES, Image

def trim(pic, bounds):
    f=pic.width/160
    return pic.crop(tuple(round(v*f) for v in bounds))

teacher=Image.open(DELIVERY/"1017-法语教师礼品"/"01-首图（ST）.jpg")
medallion=photo("1017","13")
keypair=sheet([photo("1017","5"),medallion],2)
cup_checks=sheet([photo("1017",str(n)) for n in (2,3,1,4)])
task("1017",2,
     """Image 1 is a fixed FINAL PHOTOGRAPHIC COMPOSITE. Preserve every visible product pixel. Image 2 shows the actual heart keychain and authentic round silver pendant close up. On all FOUR pendants keep the identical actual text “Merci pour tout ce que vous faites” and its four-line engraving, and keep the actual small “Merci” bar, apple enamel and ring shape. Image 3 verifies the four French prints; Image 4 verifies the full physical bundle. This is a minimal background-cleanup-only studio retouch, not creative restyling. Preserve original four differently printed glasses, four lids and transparent straws, four zipper pouches, four apple greeting cards, four heart-shaped keychains, and four cleaning brushes with a closed loop. Every original artwork/line of text exactly as photographed. Leave whole objects, spacing, silhouettes, orientations, and highlights in place. Turn only the empty background to perfectly uniform bright RGB 255,255,255 white. Square. No wording changes, reconstructed lettering, replacement objects, shadows, props, or borders. If an exact product pixel cannot be preserved, leave it unchanged.""",
     [teacher,keypair,cup_checks,photo("1017","全部数量")])

scene=backdrop(1055,0)
glass=[cut(1055,n,BALLS[n],True) for n in (7,8,12,11)]
ice=[cut(1055,n,ICICLES[n],True) for n in (1,4,5)]
parts=[glass[0],ice[0],glass[1],ice[1],glass[2],ice[2],glass[3]]
for asset,(x,y,drop,h,w) in zip(parts,[(205,268,135,342,270),(392,347,445,444,75),(654,326,226,375,271),(830,285,486,470,78),(1037,314,164,339,282),(1222,328,445,398,79),(1396,347,255,292,238)]):
    hook(scene,asset,(x,y),0,drop,h,w)
glass_ref=sheet([trim(photo("1055",str(n)),p) for n,p in ((7,(25,54,121,166)),(8,(48,53,112,149)),(12,(24,40,135,161)),(11,(33,51,110,147)))])
ice_ref=sheet([trim(photo("1055",str(n)),p) for n,p in ((1,(55,25,93,183)),(4,(60,19,82,199)),(5,(63,19,97,189)))],3)
task("1055",2,
     """Square first LIFESTYLE picture from the development brief. Image 1 is the fixed source composition assembled from the actual product photos; KEEP ALL SEVEN PRODUCT SILHOUETTES EXACTLY AS THEY ARE, including each width-to-height ratio and the fine attachment eye. Images 2 and 3 are real closeups of these actual glass and acrylic pieces only. Image 4 is the real sample inventory, not a request to add retail contents. Only refine the integration of the short existing lines with the visible evergreen branch. Preserve camera angle, dark backdrop, warm scattered distant lights, actual glass and acrylic texture, and the exact positions and dimensions of each of the seven sample pieces. The middle onion shape is compact and squat with curved fluted shoulders and a true small pointed bottom. Do not extend its neck further. Preserve the authentic cracked spheres and their small clear integral eyes; no oversized round or metal hooks, accessory spool, foreground props, borders, text, or new pieces. Do not digitally recreate the shapes. Keep the three exact acrylic specimens in place. Detailing priority: original photographic foreground over beautification.""",
     [scene,glass_ref,ice_ref,photo("1055","全部数量")])
