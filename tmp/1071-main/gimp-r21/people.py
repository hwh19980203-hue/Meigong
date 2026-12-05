from build import *
def make5():
 bg=realbg(5);start(5,bg)
 person_neck(5,bg,(494,490),(638,480),(552,644),.137,-3,4.8)
 # The lower right hand is closer to camera; fingers curve over the lower left corner of the soft pouch.
 onpalm(bg,5,(298,550),.245,-19,
  [(237,518),(242,512),(249,511),(259,514),(278,527),(309,542),(334,554),(349,561),(361,568),(371,573),(383,583),(391,600),(373,613),(336,600),(306,582),(282,566),(264,551),(248,535)])
def make6():
 bg=realbg(6);start(6,bg)
 person_neck(6,bg,(711,433),(904,414),(803,617),.157,-3,5.4)
 onpalm(bg,6,(254,503),.287,-4)
def make7():
 bg=realbg(7);start(7,bg)
 person_neck(7,bg,(67,453),(208,486),(146,565),.106,1,3.9)
 # Her mother's hands cover the daughter's chest. Show the worn item clearly on the father.
 # The top of the bag meets the mother's pinching fingertips. The bottom rests in the receiving palm.
 onpalm(bg,7,(523,695),.126,-2)
 keep('母亲捏住金色袋口',bg,[(507,601),(511,590),(524,586),(550,595),(549,604),(537,617),(527,631),(521,635),(517,634),(515,632),(515,636),(511,638),(508,637),(506,630)])
 put1024('桌面备用礼袋 · 实拍9',grade(side,(.97,.94,.91)),(807,906),.208,7,.22,5)
if __name__=='__main__':
 import build
 build.spec.update(json.loads((w/'layers.json').read_text('utf8')))
 make5();make6();make7();render_manifest()

