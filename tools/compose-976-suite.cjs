// Render secondary images from the accepted ST layers. Photographic scenery never defines the product.
const sharp = require('sharp');
const fs = require('node:fs/promises');
const path = require('node:path');
const root = path.resolve(process.argv[2] || 'raw/assets/generated/976');
const target = path.join(root, 'suite-v1');
const palette={ink:'#263d33',red:'#912d34',pine:'#203e34',paper:'#faf4e6',muted:'#665f50'};
const {ink,red,pine,paper,muted}=palette;
const imgs={};
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;');
function txt(x,y,s,size,opt={}){
  const {col=ink,face='Georgia',weight='normal',align='middle',spacing=0,style='normal'}=opt;
  return '<text x="'+x+'" y="'+y+'" fill="'+col+'" font-family="'+face+'" font-size="'+size+'" font-weight="'+weight+'" font-style="'+style+'" text-anchor="'+align+'" letter-spacing="'+spacing+'">'+esc(s)+'</text>';
}
const sans=(x,y,s,size,o={})=>txt(x,y,s,size,{face:'Calibri',...o});
const rect=(x,y,w,h,fill,rx=0)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+rx+'" fill="'+fill+'"/>';
const line=(x,y,X,Y,c,w=2)=>'<path d="M'+x+' '+y+'L'+X+' '+Y+'" stroke="'+c+'" stroke-width="'+w+'" fill="none"/>';
const im=(id,x,y,w,h)=>'<image x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" preserveAspectRatio="none" xlink:href="'+imgs[id]+'"/>';
const grp=(s,t)=>'<g transform="'+t+'">'+s+'</g>';
const rot=(s,a,x,y)=>grp(s,'rotate('+a+' '+x+' '+y+')');
const filtered=(s,id)=>'<g filter="url(#'+id+')">'+s+'</g>';
const clip=(s,id)=>'<g clip-path="url(#'+id+')">'+s+'</g>';
const dims={sp:[287,900],ta:[318,570],st:[375,504],gl:[228,1320],bu:[735,375],gift0:[525,1260],gift1:[525,1260],gift2:[525,1260],gift3:[525,1260]};
const asset=(id,x,y,h)=>im(id,x,y,h*dims[id][0]/dims[id][1],h);
function sprig(){
  let s='<path d="M-16 22 Q85 55 227 161" fill="none" stroke="#876c47" stroke-width="5"/>';
  for(let i=0;i<32;i++){const t=i/32,x=-9+225*t,y=23+50*t+79*t*t,L=67*(1-.7*t);
    for(const k of [-1,1])s+='<path d="M'+x+' '+y+'q'+(-L*.35)+' '+(-L*.2)+' '+(-L*.53+k*L*.82)+' '+(-L*.68-k*L*.44)+'" fill="none" stroke="'+(['#405b43','#67794f','#2b4a3d'][i%3])+'" stroke-width="3.4" stroke-linecap="round"/>';
  }
  for(const [x,y] of [[45,64],[63,67],[54,80],[99,98],[112,88]])s+='<circle cx="'+x+'" cy="'+y+'" r="8" fill="#a02d38"/><circle cx="'+(x-2)+'" cy="'+(y-3)+'" r="2" fill="#df9280"/>';
  return s;
}
const baseDefs='<linearGradient id="cream" x2=".8" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#fff9ec"/><stop offset="1" stop-color="#efe1c7"/></linearGradient><linearGradient id="berry" x2=".8" y2="1"><stop stop-color="#74232c"/><stop offset=".5" stop-color="#aa5450"/><stop offset="1" stop-color="#f6e6cd"/></linearGradient><filter id="soft" x="-.5" y="-.8" width="2" height="2.6"><feGaussianBlur stdDeviation="9"/></filter><filter id="closeShadow" x="-.4" y="-.4" width="1.8" height="1.8"><feColorMatrix values="0 0 0 0 .15 0 0 0 0 .08 0 0 0 0 .045 0 0 0 .36 0"/><feGaussianBlur stdDeviation="4"/></filter>';
const svg=(body,defs='')=>Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1600" height="1600"><defs>'+baseDefs+defs+'</defs>'+body+'</svg>');
const save=(name,body,defs)=>sharp(svg(body,defs)).flatten({background:'#fff'}).jpeg({quality:96,chromaSubsampling:'4:4:4'}).toFile(path.join(target,name+'.jpg'));
const shadow=(x,y,rx,ry,op=.21)=>'<ellipse cx="'+x+'" cy="'+y+'" rx="'+rx+'" ry="'+ry+'" fill="#54412e" opacity="'+op+'" filter="url(#soft)"/>';
const corner=(x,y,sx,sy)=>grp(sprig(),'translate('+x+' '+y+') scale('+sx+' '+sy+')');
async function specs(){
  let s=rect(0,0,1600,1600,'url(#cream)')+corner(0,0,1.23,1.23)+corner(1600,0,-1.23,1.23)+corner(0,1600,.84,-.84)+corner(1600,1600,-.84,-.84);
  s+=sans(800,112,'CHRISTMAS COCOA FAVORS',34,{weight:700,spacing:5,col:pine})+txt(800,240,'PRODUCT SIZE',119,{weight:700,col:red})+line(160,295,577,295,'#af9c7c')+line(1023,295,1440,295,'#af9c7c')+sans(800,311,'50 FAVOR SETS',40,{weight:700,spacing:3});
  const items=[
    ['gl',251,402,536,'Glass tube','12 × 2 cm','4.72 × 0.79 in','Length × diameter'],
    ['sp',615,443,477,'Wooden spoon','10 × 2.8 cm','3.94 × 1.10 in','Length × width'],
    ['ta',983,519,331,'Kraft tag','4.5 × 2.5 cm','1.77 × 0.98 in','Long × short edge'],
    ['st',1341,535,300,'Sticker','4.5 × 3 cm','1.77 × 1.18 in','Long × short edge']
  ];
  for(const [id,cx,y,h,name,cm,inch,axes] of items){
    const w=h*dims[id][0]/dims[id][1],x=cx-w/2;
    if(id==='gl'||id==='sp')s+=shadow(cx,y+h-1,w*.47,6,.18);
    else s+=filtered(asset(id,x+3,y+6,h),'closeShadow');
    s+=asset(id,x,y,h);
    s+=txt(cx,1012,name,47,{col:pine,weight:700})+sans(cx,1087,cm,47,{weight:700,col:red})+sans(cx,1142,inch,45)+sans(cx,1195,axes,34,{col:ink});
  }
  s+=line(89,1242,1511,1242,'#b6a387')+asset('bu',267,1302,193);
  s+=txt(795,1365,'Cotton twine',53,{align:'start',weight:700})+sans(795,1433,'20 m / 66 ft',53,{align:'start',col:red,weight:700})+sans(797,1480,'Total twine length',30,{align:'start',col:muted});
  await save('02-size',s);
}
async function details(){
  const oldGlass=imgs.gl;imgs.gl=imgs.neckStudio;
  let s=rect(0,0,1600,1600,'url(#berry)')+rect(44,44,1512,233,pine,16);
  s+=sans(800,117,'CHRISTMAS COCOA FAVORS',32,{col:'#e5d0a9',weight:700,spacing:5})+txt(800,224,'PRODUCT DETAILS',98,{col:paper,weight:700});
  let defs='';
  const panels=[[64,317,'Kraft gift tag'],[816,317,'Holiday sticker'],[64,944,'Screw-on cap'],[816,944,'Wooden spoon']];
  for(let i=0;i<4;i++){let [x,y,title]=panels[i];
    s+=rect(x,y,720,589,'#fcf5e7',22);defs+='<clipPath id="p'+i+'"><rect x="'+(x+6)+'" y="'+(y+6)+'" width="708" height="467" rx="18"/></clipPath>';
    let photo='';
    if(i===0)photo=rot(asset('ta',301,363,383),-8,407,556);
    if(i===1)photo=rot(asset('st',1045,378,357),4,1174,569);
    if(i===2)photo=grp(asset('gl',0,0,1270),'translate(505 1370) rotate(195)');
    if(i===3)photo=rot(asset('sp',1080,932,524),36,1168,1190);
    s+=clip(filtered(grp(photo,'translate(3 5)'),'closeShadow')+photo,'p'+i);
    s+=rect(x+25,y+482,670,82,i%2===0?pine:'#704438',11)+sans(x+360,y+539,title,46,{col:paper,weight:700});
  }
  s+='<circle cx="800" cy="911" r="197" fill="#702e30"/><circle cx="800" cy="911" r="186" fill="#f3e5ce"/><circle cx="800" cy="911" r="176" fill="none" stroke="#c9ac7d" stroke-width="2"/>';
  s+=asset('gift1',738,749,318);
  await save('03-details',s,defs);
  imgs.gl=oldGlass;
}
const sceneDefs='<filter id="warm"><feColorMatrix values=".97 .025 0 0 .008 .015 .955 0 0 .006 .015 .025 .91 0 .012 0 0 0 1 0"/></filter><filter id="flatshadow" x="-.5" y="-.5" width="2" height="2"><feColorMatrix values="0 0 0 0 .14 0 0 0 0 .08 0 0 0 0 .045 0 0 0 .55 0"/><feGaussianBlur stdDeviation="3.3"/></filter><linearGradient id="cocoa"><stop stop-color="#513224"/><stop offset=".19" stop-color="#845b43"/><stop offset=".42" stop-color="#7b5036"/><stop offset=".83" stop-color="#593826"/><stop offset="1" stop-color="#432a21"/></linearGradient>';
function powder(x,y,w,h,level){
  // Dry serving suggestion is on its own layer inside the original transparent body.
  const l=x+w*.075,r=x+w*.925,b=y+h*.982,t=y+h*(1-level),ww=r-l,hh=b-t;
  const d='M'+l+' '+(t+ww*.05)+' Q'+(l+ww*.25)+' '+(t-ww*.025)+' '+(l+ww*.47)+' '+t+' T'+r+' '+(t+ww*.07)+' L'+r+' '+(b-ww*.055)+' Q'+(l+ww*.53)+' '+(b+ww*.08)+' '+l+' '+(b-ww*.045)+' Z';
  let s='<path d="'+d+'" fill="url(#cocoa)"/>';
  let seed=101;const rand=()=>{seed=(1664525*seed+1013904223)>>>0;return seed/4294967296};
  for(let i=0;i<220;i++){let px=l+ww*(.025+.95*rand()),py=t+ww*.095+(hh-ww*.20)*rand();s+='<circle cx="'+px.toFixed(2)+'" cy="'+py.toFixed(2)+'" r="'+(ww*(.002+.007*rand())).toFixed(2)+'" fill="'+(i%2?'#c2946b':'#331e15')+'" opacity=".48"/>'}
  return s;
}
const gift=(x,y,h,a,v=1)=>rot(asset('gift'+v,x-h*.1905,y-h*.988,h),a,x,y);
const standing=(x,y,h,a=0,v=1,level=0)=>shadow(x+h*.064,y+1,h*.16,h*.024,.57)+'<ellipse cx="'+(x+2)+'" cy="'+(y-h*.003)+'" rx="'+h*.068+'" ry="'+Math.max(h*.012,1.9)+'" fill="#432b20" opacity=".66" filter="url(#contact)"/>'+(level?rot(powder(x-h*.0715,y-h*.825,h*.143,h*.825,level),a,x,y):'')+filtered(gift(x,y,h,a,v),'warm');
const flat=(piece)=>filtered(grp(piece,'translate(5 8)'),'flatshadow')+filtered(piece,'warm');
const tube=(x,y,h,a,level)=>rot((level?powder(x-h*.0865,y-h,h*.173,h,level):'')+asset('gl',x-h*.0865,y-h,h)+im('label',x-h*.078,y-h*.701,h*.157,h*.336),a,x,y);
const foot=(dark=false)=>rect(0,947,1000,53,dark?'#26392f':'#f6efdf')+sans(500,982,'Food and styling props not included.',28,{col:dark?'#fff4dc':'#3f453b',weight:700});
const wrap=b=>grp(b,'scale(1.6)');
async function lifestyle(){
  let buf=await fs.readFile(path.join(root,'976-four-empty-scenes.png'));
  const meta=await sharp(buf).metadata(),w=Math.floor(meta.width/2),h=Math.floor(meta.height/2);
  for(let k=0;k<4;k++){
    let b=await sharp(buf).extract({left:(k%2)*w+3,top:Math.floor(k/2)*h+3,width:w-6,height:h-6}).jpeg({quality:98}).toBuffer();
    imgs['bg'+k]='data:image/jpeg;base64,'+b.toString('base64');
  }
  const studio={...imgs};
  for(const k of ['gl','gift0','gift1','gift2','gift3'])imgs[k]='data:image/png;base64,'+(await fs.readFile(path.join(root,'suite-scene-layers',k+'.png'))).toString('base64');
  let cart=im('bg0',0,0,1000,1000);
  for(let i=0;i<7;i++)cart+=standing(357+i*65,400+(i%2)*2,135,0,i%4,.52);
  for(let i=0;i<6;i++)cart+=standing(321+i*77,421+(i%2)*3,148,0,(i+1)%4,.56);
  const scDefs=sceneDefs+'<filter id="contact" x="-.4" y="-.8" width="1.8" height="2.6"><feGaussianBlur stdDeviation="1.1"/></filter>';
  const cartDefs=scDefs+'<g id="cart">'+cart+'</g><clipPath id="lens"><circle cx="220" cy="736" r="159"/></clipPath>';
  let a='<use xlink:href="#cart"/><circle cx="220" cy="736" r="166" fill="#f9f1e0"/>';
  a+=clip('<g transform="translate(220 737) scale(1.78) translate(-548 -349)"><use xlink:href="#cart"/></g>','lens')+foot();
  await save('04-cocoa-cart',wrap(a),cartDefs);
  let b=im('bg1',0,0,1000,1000);
  b+=standing(236,752,344,0,1,.56)+standing(365,727,326,0,0,.52)+standing(488,746,346,0,3,.55)+standing(325,798,366,0,2,.58);
  b+=foot(true);
  await save('05-holiday-table',wrap(b),scDefs);
  let c=im('bg2',0,0,1000,1000);
  const sceneGifts=[imgs.gift0,imgs.gift3];imgs.gift0=studio.gift0;imgs.gift3=studio.gift3;
  c+=flat(gift(310,662,441,57,3))+flat(gift(391,813,468,56,0));
  c+=flat(rot(asset('ta',182,588,136),-15,222,654))+flat(rot(asset('bu',585,737,103),-12,686,789))+foot();
  await save('06-winter-table',wrap(c),sceneDefs);
  [imgs.gift0,imgs.gift3]=sceneGifts;
  let d=im('bg3',0,0,1000,1000);
  imgs.gl=imgs.neckScene;
  // Trace the lit inner lip of the actual wicker, instead of cutting tubes at an ellipse.
  const gray=await sharp(Buffer.from(imgs.bg3.split(',')[1],'base64')).resize(1000,1000).greyscale().raw().toBuffer();
  const anchors=[[0,688],[48,699],[99,705],[145,706],[205,698],[250,688],[300,673],[350,657],[400,640],[450,610],[500,576],[550,528],[575,497],[600,453],[616,410]];
  let trace='',prev=anchors[0][1];
  for(let i=1;i<anchors.length;i++){const [x0,y0]=anchors[i-1],[x1,y1]=anchors[i];
    for(let x=x0;x<x1;x+=2){const m=y0+(y1-y0)*(x-x0)/(x1-x0);let chosen=Math.round(m),best=-Infinity;
      for(let y=Math.round(m-5);y<=m+5;y++){const edge=gray[(y+2)*1000+x]-gray[(y-2)*1000+x];const score=edge*.25-1.2*Math.abs(y-m)-3*Math.abs(y-prev);if(score>best){best=score;chosen=y}}
      trace+=' L'+x+' '+chosen;prev=chosen;
    }}
  const occlusion='<clipPath id="insideBasket"><path d="M0 0V688'+trace+' L618 390V0Z"/></clipPath>';
  let tubes='';
  for(const [x,y,H,angle,level] of [[125,731,470,-10,.57],[214,722,492,-5,.54],[300,708,472,1,.51],[378,694,465,8,.55],[449,647,421,12,.53],[164,760,417,-7,.57],[269,755,431,-1,.55],[369,722,419,7,.58]]){
    tubes+=filtered(tube(x,y,H,angle,level),'warm');
  }
  d+=clip(tubes,'insideBasket');
  const insert='<clipPath id="inDrink"><path d="M0 0H1000V276Q850 274 817 280Q799 287 775 281Q700 270 0 278Z"/></clipPath>';
  const spoon=rot(asset('sp',741,96,278),16,797,280);
  d+=clip(filtered(spoon,'warm'),'inDrink');
  d+='<path d="M770 278 Q787 288 808 281" stroke="#805240" stroke-width="2.4" fill="none" opacity=".75"/><path d="M774 281 Q790 288 807 284" stroke="#d8a57e" stroke-width="1.4" fill="none" opacity=".7"/>'+foot(true);
  await save('07-basket-spoon',wrap(d),sceneDefs+occlusion+insert);
}
async function main(){
  await fs.mkdir(target,{recursive:true});
  for(const k of [...Object.keys(dims),'label'])imgs[k]='data:image/png;base64,'+(await fs.readFile(path.join(root,'suite-layers',k+'.png'))).toString('base64');
  for(const [k,folder] of [['neckStudio','neck-studio'],['neckScene','neck-scene']])imgs[k]='data:image/png;base64,'+(await fs.readFile(path.join(root,folder,'gl.png'))).toString('base64');
  await specs();await details();await lifestyle();
}
main().catch(e=>{console.error(e);process.exitCode=1});
