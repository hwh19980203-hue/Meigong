// Rebuild the review image from the five component photographs; no model calls.
const sharp = require('sharp');
const fs = require('node:fs/promises');
const path = require('node:path');
const src = process.argv[2], out = process.argv[3];
const fixCap=['neck-studio','neck-scene'].includes(process.argv[4]);
const sceneGlass = ['scene-assets','neck-scene'].includes(process.argv[4]);
const exportKit = process.argv[4]==='kit-assets'||sceneGlass||fixCap;
const sampleOne = process.argv[4]==='sample1'||exportKit;
const clamp = (v,a=0,b=1) => Math.max(a,Math.min(b,v));
const norm = v => Math.round(clamp(v,0,255));
async function main(){
  const files=await fs.readdir(src);
  async function get(id){
    const {data,info}=await sharp(path.join(src,files.find(n=>n.includes(id)))).removeAlpha().toColourspace('srgb').raw().toBuffer({resolveWithObject:true});
    return (x,y)=>{
      const i=3*(clamp(Math.round(y*info.width/400),0,info.height-1)*info.width+clamp(Math.round(x*info.width/400),0,info.width-1));
      return [data[i],data[i+1],data[i+2]];
    };
  }
  const [sp,ta,st,bu,gl]=await Promise.all(['c7ed62','449b66','681345','225d0b','7c4eb9'].map(get));
  const defs=[];
  async function sprite(id,w,h,fn){
    const buf=Buffer.alloc(w*h*4);
    for(let j=0;j<h;j++)for(let i=0;i<w;i++){
      const c=fn((i+.5)/w,(j+.5)/h);if(!c)continue;
      const k=4*(j*w+i);for(let n=0;n<3;n++)buf[k+n]=norm(c[n]);
      buf[k+3]=norm(255*(c[3]??1));
    }
    const png=await sharp(buf,{raw:{width:w,height:h,channels:4}}).png().toBuffer();
    defs.push('<image id="'+id+'" width="'+w+'" height="'+h+'" xlink:href="data:image/png;base64,'+png.toString('base64')+'"/>');
  }
  // Track actual silhouette per scanline, not a drawn approximation of the spoon.
  function rows(sample,x0,x1,y0,y1,res,test){
    return Array.from({length:Math.ceil((y1-y0)*res)+1},(_,j)=>{
      const y=y0+j/res;let left=Infinity,right=-Infinity;
      for(let x=x0;x<=x1;x+=1/res){if(test(sample(x,y))){left=Math.min(x,left);right=x}}
      return [left,right];
    });
  }
  const spoon=rows(sp,108,225,73,441,2,([r,g,b])=>r-b>30&&r-g>9);
  const spoonH=900,spoonW=287;
  await sprite('sp',spoonW,spoonH,(u,v)=>{
    const x=108+u*117,y=73+368*v,[l,r]=spoon[Math.round(v*736)];
    if(x<l||x>r)return;
    return [...sp(x,y).map(i=>i*1.12+6),clamp(Math.min(x-l,r-x)*2.2)];
  });
  // Deskew the photographed paper without regenerating lettering. Keep the real hole.
  await sprite('ta',318,570,(u,v)=>{
    const x=(132+108*u)*(1-v)+(116+113*u)*v,y=(196+5*u)*(1-v)+(396+7*u)*v;
    let c=ta(x,y),nearHole=Math.hypot(x-186,y-219)<8.5;
    return [...c.map(z=>z*1.12+6),nearHole?clamp((c[0]-c[2]-17)/32):1];
  });
  const sticker=rows(st,115,282,179,403,2,([r,g,b])=>r-g>26&&r-b>20);
  function ink(u,v){
    const x=115+167*u,y=179+224*v,[l,r]=sticker[Math.round(v*448)];
    if(x<l||x>r)return;
    const c=st(x,y);
    return [...c.map(z=>Math.min(254,z*1.37+4)),clamp(Math.min(x-l,r-x)*2.2)];
  }
  await sprite('st',375,504,ink);
  await sprite('label',330,504,(u,v)=>{
    let a=(u-.5)*2;let c=ink(.5+Math.asin(.94*a)/(2*Math.asin(.94)),v);
    if(c)return [...c.slice(0,3).map(z=>z*(1-.14*Math.pow(Math.abs(a),3))),c[3]];
  });
  const flags=new Uint8Array(400*268),dist=new Uint8Array(400*268).fill(99);
  for(let y=64;y<215;y++)for(let x=40;x<320;x++){
    const [r,g,b]=bu(x,y);if(r-g>30&&r-b>20)dist[y*400+x]=0;
  }
  // Expand thread's red strands just enough to retain adjacent white yarn.
  for(let k=0;k<5;k++){for(let y=61;y<218;y++)for(let x=38;x<323;x++){
    const i=y*400+x;dist[i]=Math.min(dist[i],1+Math.min(dist[i-1],dist[i+1],dist[i-400],dist[i+400]));
  }}
  const q=[0];flags[0]=1;
  for(let j=0;j<q.length;j++){const i=q[j];for(let n of [i-1,i+1,i-400,i+400]){
    if(n>=0&&n<flags.length&&!flags[n]&&dist[n]>2){flags[n]=1;q.push(n)}
  }}
  await sprite('bu',735,375,(u,v)=>{
    const x=41+u*278,y=70+v*142,i=Math.round(y)*400+Math.round(x);
    if(flags[i])return;return [...bu(x,y).map(z=>z*1.1+7),1];
  });
  // Sample a hand-free band of this same tube for transmission on a white backing.
  // The original metal cap and foot are sampled at their actual locations.
  await sprite('gl',228,1320,(u,v)=>{
    const y=129.8+344*v,a=u*2-1,centre=213.3-(y-133)*.039;
    const half=(y<170?28.8:27.3);const x=centre+29.5*a;
    if(y<(fixCap?166.5:174)){
      let top=130.0+5*(a*a),bot=170.5+4.8*Math.sqrt(Math.max(0,1-a*a));
      const hh=25.4+1.1*Math.exp(-((y-138)**2)/80)+2.5*Math.exp(-((y-166)**2)/28);
      if(y>=top&&y<=bot&&Math.abs(x-centre)<hh){
        const c=gl(x,y),l=.29*c[0]+.59*c[1]+.12*c[2];
        return [l*1.06+15,l*1.06+16,l*1.06+17,clamp(Math.min(y-top,hh-Math.abs(x-centre))*2)];
      }
      if(y<bot)return;
    }
    const edge=Math.abs(x-centre)/half;
    if(edge>1)return;
    let bottom=462.8+10.2*Math.sqrt(Math.max(0,1-edge*edge));if(y>bottom)return;
    const s=y>447?y:413+29*clamp((y-174)/273);
    const sx=(213.3-(s-133)*.039)+(x-centre);
    const rgb=gl(sx,s),desk=gl(162,s);
    const right=gl(233,s);const base=(desk[1]*(1-u)+right[1]*u);
    const detail=(rgb[1]-base)*(y>447?1.5:1.35);
    const side=19*Math.exp(-Math.pow((edge-.91)/.045,2))+21*Math.pow(edge,8);
    const l=clamp(243+detail-side,130,255);
    const rim=clamp((1-edge)*100)*clamp((bottom-y)*2);
    if(fixCap&&y>=166.5&&y<190){
      // Carry the real elliptical lower lip into the neck. A flat cutoff makes the cap float.
      const lateral=Math.abs(x-centre),hh=27.75-.95*Math.exp(-((y-176)**2)/13);
      if(lateral>hh)return;
      const z=Math.sqrt(Math.max(0,1-(lateral/hh)**2));
      const u0=clamp((y-(169.4+8.6*z))/8);
      const blend=u0*u0*(3-2*u0),c=gl(x,y);
      const real=(.25*c[0]+.62*c[1]+.13*c[2])*1.09+12;
      const bodyAlpha=sceneGlass?clamp(.025+.32*edge**6+.15*Math.exp(-((edge-.88)**2)/.004)+.12*clamp((237-l)/56)) : clamp(.12+.78*edge**3+(255-l)/205,.18,.96);
      const bodyLum=sceneGlass?l:255-(255-l)/bodyAlpha;
      const opacity=1-blend+blend*bodyAlpha;
      const lum=(real*(1-blend)+bodyLum*bodyAlpha*blend)/opacity;
      return [lum-1,lum,lum+1,clamp((hh-lateral)*2)*opacity];
    }
    if(sceneGlass && y>176){
      // A white desktop seen through the foot is not opaque glass on a dark surface.
      const foot=y>447?1:0;
      const alpha=clamp(.025+.32*edge**6+.15*Math.exp(-((edge-.88)**2)/.004)+.12*clamp((237-l)/56)+foot*.17);
      return [l-2,l,l+1,rim*alpha];
    }
    if(sampleOne && y>176 && y<448){
      const alpha=clamp(.12+.78*Math.pow(edge,3)+(255-l)/205,.18,.96);
      return [255-(256-l)/alpha,255-(255-l)/alpha,255-(254-l)/alpha,rim*alpha];
    }
    return [l-1,l,l+1,rim];
  });
  const use=(id,x,y,w,h,angle=0,ax=0,ay=0)=>{
    const dims={sp:[spoonW,spoonH],ta:[318,570],st:[375,504],bu:[735,375],gl:[228,1320],label:[330,504]}[id];
    return '<g transform="translate('+x+' '+y+') rotate('+angle+' '+ax+' '+ay+') scale('+w/dims[0]+' '+h/dims[1]+')"><use xlink:href="#'+id+'"/></g>';
  };
  async function twine(d,width,turn=false){
    const pts=[],toks=d.match(/[MCQ]|-?[\d.]+/g);let at=0,p;
    const point=()=>[+toks[at++],+toks[at++]];
    while(at<toks.length){
      const op=toks[at++];if(op==='M'){p=point();pts.push(p);continue}
      const seg=[p,point(),point()];if(op==='C')seg.push(point());
      for(let i=1;i<=100;i++){let a=seg.slice(),t=i/100;while(a.length>1)a=a.slice(1).map((v,j)=>v.map((z,k)=>z*t+a[j][k]*(1-t)));pts.push(a[0])}
      p=seg.at(-1);
    }
    const xs=pts.map(v=>v[0]),ys=pts.map(v=>v[1]),X=Math.floor(Math.min(...xs)-width),Y=Math.floor(Math.min(...ys)-width);
    const W=Math.ceil(Math.max(...xs)+width-X),H=Math.ceil(Math.max(...ys)+width-Y),scale=2;
    const buf=Buffer.alloc(W*H*16);let distance=0;
    for(let i=1;i<pts.length;i++){
      const [x,y]=pts[i-1],dx=pts[i][0]-x,dy=pts[i][1]-y,len=Math.hypot(dx,dy);if(!len)continue;
      for(let j=Math.floor((y-Y-width)*scale);j<Math.ceil((y-Y+width)*scale);j++)for(let k=Math.floor((x-X-width)*scale);k<Math.ceil((x-X+width)*scale);k++){
        if(j<0||k<0||j>=H*2||k>=W*2)continue;
        const ax=(k+.5)/scale+X-x,ay=(j+.5)/scale+Y-y,along=(ax*dx+ay*dy)/len,side=(ay*dx-ax*dy)/len;
        if(along<-.38||along>len+.38||Math.abs(side)>width/2)continue;
        const tile=((distance+along)/(width*3.2)+20)%1,px=834+tile*62;
        const mid=380.4-4.8*Math.sin(Math.PI*tile);
        const c=bu(px/4,(mid+side/width*11)/4);const idx=(j*W*scale+k)*4;
        const light=(1-.18*Math.pow(Math.abs(side)/(width/2),2))*1.12*(turn?.78+.22*clamp((x-4)/20):1);
        for(let n=0;n<3;n++)buf[idx+n]=norm(c[n]*light+7);
        buf[idx+3]=norm(255*clamp((width/2-Math.abs(side))*2)*(turn?clamp((distance+along)/7):1));
      }
      distance+=len;
    }
    const b=await sharp(buf,{raw:{width:W*2,height:H*2,channels:4}}).png().toBuffer();
    return '<image x="'+X+'" y="'+Y+'" width="'+W+'" height="'+H+'" xlink:href="data:image/png;base64,'+b.toString('base64')+'"/>';
  }
  async function gift(x,y,s,tilt){
    // The paper's hole is at u=.51, v=.10. The cord endpoint meets it.
    let g=use('gl',0,0,180,1040)+use('label',9,301,163,353);
    g+=use('sp',-20,94,263,827,-13,171,15);
    const tx=-130,ty=199,hw=190,hh=346,hx=tx+hw*.51,hy=ty+hh*.10;
    g+=use('ta',tx,ty,hw,hh,20,hw*.51,hh*.10);
    g+=await twine('M 10 158 Q -8 186 '+hx+' '+hy,7);
    g+=await twine('M 16 142 C 9 142 5 144 5 146 Q 5 149 14 150 C 67 160 166 161 221 146 Q 233 141 231 135',8,true);
    g+=await twine('M 17 151 C 10 151 5 153 5 155 Q 5 159 15 161 C 86 172 175 168 227 149 Q 234 145 231 139',8,true);
    g+=await twine('M 225 148 C 244 132 263 121 264 132 C 260 145 240 146 227 149 C 240 156 271 169 269 181 C 259 189 236 163 228 151',7);
    g+=await twine('M 225 146 Q 239 150 227 156 C 234 173 250 184 251 202',7);
    g+=await twine('M 232 144 Q 215 140 221 152 Q 227 160 236 149 Q 238 143 228 143',8);
    return '<g transform="translate('+x+' '+y+') rotate('+tilt+') scale('+s+')">'+g+'</g>';
  }
  let art='<rect width="1600" height="1600" fill="white"/>';
  const shadow=(x,y,rx,ry,op)=>'<ellipse cx="'+x+'" cy="'+y+'" rx="'+rx+'" ry="'+ry+'" fill="#6f6257" opacity="'+op+'" filter="url(#blur)"/>';
  if(sampleOne){
    // A plate is a complete photographed product assembly, not a loose tube with props.
    // Mirror the *layout* of example 1, never the actual printed components.
    for(let v=0;v<4;v++){
      const prominent=v%2===0, woodW=853*spoonW/spoonH,spoonX=159+woodW*.70;
      let g=use('gl',0,0,180,1040)+use('label',8,311,165,349);
      const spoon=use('sp',0,0,woodW,853);
      g+='<g transform="translate('+spoonX+' '+[668,674,666,670][v]+') rotate('+(180+[1,2,-1,0][v])+')">'+spoon+'</g>';
      const hx=prominent?67:-10,hy=prominent?222:209,w=prominent?191:104,h=373,ang=prominent?8:15;
      const tag=use('ta',hx-.51*w,hy-.10*h,w,h,ang,w*.51,h*.10);
      g+='<g transform="translate(3,4)" opacity=".16" filter="url(#paperShadow)">'+tag+'</g>'+tag;
      // One length of twine: two turns, the tag loop and a bow where turns cross.
      g+=await twine('M '+(hx+3)+' '+(hy-2)+' Q '+(hx-6)+' '+(hy+2)+' '+(hx-2)+' '+(hy+4),8);
      g+=await twine('M 162 148 C 131 157 '+(hx+14)+' '+(hy-42)+' '+hx+' '+hy,9);
      g+=await twine('M 15 130 C 5 131 3 136 7 139 C 53 151 140 158 216 141 Q 223 140 223 136',10,true);
      g+=await twine('M 16 139 C 5 140 3 145 9 148 C 53 162 147 165 220 148 Q 225 146 224 142',10,true);
      g+=await twine('M 163 151 C 145 129 118 109 113 117 C 101 137 143 153 165 151 C 192 134 223 113 230 121 C 236 139 192 154 168 153',8);
      g+=await twine('M 165 151 C 160 166 154 191 144 207 Q 140 212 137 214',8);
      g+=await twine('M 169 150 C 180 165 183 183 204 197',8);
      g+=await twine('M 160 146 Q 173 139 176 148 Q 175 157 166 159 Q 154 159 159 150 Q 163 143 171 147',10);
      defs.push('<g id="gift'+v+'">'+g+'</g>');
    }
    if(exportKit){
      await fs.mkdir(out,{recursive:true});
      const filter='<filter id="paperShadow" x="-20%" y="-20%" width="140%" height="140%"><feColorMatrix values="0 0 0 0 0.12 0 0 0 0 0.07 0 0 0 0 0.04 0 0 0 1 0"/><feGaussianBlur stdDeviation="2.2"/></filter>';
      for(const [id,box] of Object.entries({sp:[0,0,spoonW,spoonH],ta:[0,0,318,570],st:[0,0,375,504],bu:[0,0,735,375],gl:[0,0,228,1320],label:[0,0,330,504],gift0:[-150,-205,525,1260],gift1:[-150,-205,525,1260],gift2:[-150,-205,525,1260],gift3:[-150,-205,525,1260]})){
        if(fixCap&&id!=='gl')continue;
        const svg='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="'+box[2]+'" height="'+box[3]+'" viewBox="'+box.join(' ')+'"><defs>'+filter+defs.join('')+'</defs><use xlink:href="#'+id+'"/></svg>';
        await sharp(Buffer.from(svg)).png().toFile(path.join(out,id+'.png'));
      }
      return;
    }
    const place=(x,y,s,tilt,v)=>'<g transform="translate('+x+' '+y+') scale('+s+') rotate('+tilt+' 90 1040)"><use xlink:href="#gift'+v+'"/></g>';
    // Components occupy one compact upper-left block, in the reference's stacked strips.
    for(let i=13;i>=0;i--)art+=use('st',69+i*37,57-i*.45,153,202);
    for(let i=0;i<14;i++){
      const x=75+i*36,y=287+i*.55;
      art+='<rect x="'+(x-1.4)+'" y="'+(y+.8)+'" width="140" height="248" fill="#67442b" opacity=".31"/>'+use('ta',x,y,139,248);
    }
    art+=shadow(358,732,182,9,.13)+use('bu',168,553,393,199,-2);
    // Forty-two assembled favors in the back and eight larger examples below.
    for(let row=0;row<6;row++)for(let col=0;col<7;col++){
      let s=.223+row*.005, x=853+col*98+(row%2===0?0:-30),y=83+row*78;
      if(row===5)art+=shadow(x+28,y+1040*s,28,3,.18);
      art+=place(x,y,s,0,(row+col)%4);
    }
    for(let pair=0;pair<4;pair++){
      const x=246+pair*380,y=884+(pair%2)*5,s=.565;
      art+=shadow(x+55,y+1040*s,49,6,.20)+place(x,y,s,-1.2,1+2*(pair%2));
    }
    for(let pair=0;pair<4;pair++){
      const x=64+pair*380,y=954+(pair%2)*4,s=.565;
      art+=shadow(x+57,y+1040*s,53,7,.22)+place(x,y,s,3.5,pair%2*2);
    }
  }else{
  const separate=process.argv[4]==='separate';
  if(!separate)for(let row=0;row<2;row++)for(let i=0;i<5;i++){
    let x=882+114*i+row*39,y=73+row*112+i*8,h=620+row*55;
    art+=shadow(x+52,y+h,53,6,.14)+use('gl',x,y,h*180/1040,h);
  }
  for(let i=4;i>=0;i--)art+=use('ta',113+i*12,109-i*6,184,332,-6);
  for(let i=4;i>=0;i--)art+=use('st',420+i*13,112-i*4,213,285,4);
  art+=use('bu',98,475,468,239,-4);
  if(separate){
    // 48 background tubes + 2 foreground samples, with no invented attachment.
    for(let row=0;row<6;row++)for(let col=0;col<8;col++){
      let x=742+col*89+row*13,y=70+row*45+col*2,h=493+row*7;
      art+=use('gl',x,y,h*180/1040,h);
    }
    art+=shadow(574,1470,111,11,.14)+use('gl',495,746,129,744);
    art+=shadow(905,1508,111,12,.14)+use('gl',800,409,190,1098);
    art+=use('label',810,725,172,372)+use('sp',990,548,278,872,-7,191,50);
    art+=use('sp',200,830,202,633,6,130,25);
  }else{
    art+=shadow(506,1459,119,12,.16)+await gift(420,734,.71,-2);
    art+=shadow(928,1505,146,13,.17)+await gift(824,390,1.07,1.3);
  }
  }
  const svg='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1600" height="1600"><defs><filter id="blur" x="-50%" y="-100%" width="200%" height="300%"><feGaussianBlur stdDeviation="7"/></filter><filter id="paperShadow" x="-20%" y="-20%" width="140%" height="140%"><feColorMatrix values="0 0 0 0 0.12 0 0 0 0 0.07 0 0 0 0 0.04 0 0 0 1 0"/><feGaussianBlur stdDeviation="2.2"/></filter>'+defs.join('')+'</defs>'+art+'</svg>';
  await sharp(Buffer.from(svg)).flatten({background:'white'}).jpeg({quality:96,chromaSubsampling:'4:4:4'}).toFile(out);
}
main().catch(e=>{console.error(e);process.exitCode=1});
