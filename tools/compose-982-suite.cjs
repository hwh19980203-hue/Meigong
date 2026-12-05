// The two unchanged historic images are copied, not re-encoded. Every featured item
// in the other four comes from this SKU's photos or already finished photo plates.
const fs=require('node:fs/promises'),path=require('node:path'),sharp=require('sharp');
const raw=path.resolve('raw/assets/generated/982');
const dest=path.join(raw,'suite-v1');
const source='D:/黑伞美工知识库';
const cream='#f7f4e9',olive='#425326',ink='#253724';
const uri=(b,ext='png')=>'data:image/'+ext+';base64,'+b.toString('base64');
const img=(u,x,y,w,h)=>'<image x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" preserveAspectRatio="none" xlink:href="'+u+'"/>';
const rect=(x,y,w,h,fill,r=0)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+fill+'"/>';
const text=(x,y,s,size,col=ink,anchor='start',font='Calibri',weight='bold')=>'<text x="'+x+'" y="'+y+'" font-family="'+font+'" font-size="'+size+'" fill="'+col+'" font-weight="'+weight+'" text-anchor="'+anchor+'">'+s+'</text>';
const grp=(s,t)=>'<g transform="'+t+'">'+s+'</g>';
const filtered=(s,id)=>'<g filter="url(#'+id+')">'+s+'</g>';
const def='<filter id="shadow" x="-30%" y="-40%" width="170%" height="190%"><feColorMatrix values="0 0 0 0 .09 0 0 0 0 .07 0 0 0 0 .04 0 0 0 .58 0"/><feGaussianBlur stdDeviation="2"/></filter>';
async function save(name,body,extra=''){
  const svg='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1600" height="1600"><defs>'+def+extra+'</defs>'+body+'</svg>';
  await sharp(Buffer.from(svg)).flatten({background:'white'}).jpeg({quality:96,chromaSubsampling:'4:4:4'}).toFile(path.join(dest,name+'.jpg'));
}
async function crop(f,box,coord=1600){
  const {width}=await sharp(f).metadata(),s=width/coord;
  const [x,y,X,Y]=box.map(i=>Math.round(i*s));
  return sharp(f).extract({left:x,top:y,width:X-x,height:Y-y}).png().toBuffer();
}
async function cutWhite(buf){
  const {data,info}=await sharp(buf).removeAlpha().raw().toBuffer({resolveWithObject:true}),rgba=Buffer.alloc(info.width*info.height*4);
  for(let p=0;p<info.width*info.height;p++){
    let c=[...data.subarray(3*p,3*p+3)],v=Math.min(...c),a=Math.min(1,(255-v)/50);
    if(v>248)continue;
    for(let k=0;k<3;k++)rgba[4*p+k]=Math.max(0,Math.min(255,(c[k]-255*(1-a))/a));
    rgba[4*p+3]=Math.round(a*255);
  }
  return sharp(rgba,{raw:{width:info.width,height:info.height,channels:4}}).png().toBuffer();
}
async function realKey(f){
  // Sample the actual single charm and ring. Build the matte against the nearby
  // desk, keeping metal reflections inside while leaving the ring aperture open.
  const buf=await crop(f,[74,81,179,263],255),{data,info}=await sharp(buf).removeAlpha().raw().toBuffer({resolveWithObject:true});
  const W=info.width,H=info.height,N=W*H,rgba=Buffer.alloc(4*N),outside=new Uint8Array(N),seen=new Uint8Array(N),q=new Int32Array(N);
  const lum=i=>data[i*3]*.299+data[i*3+1]*.587+data[i*3+2]*.114;
  for(let i=0;i<N;i++)outside[i]=lum(i)>135?1:0;
  let j=0,end=0;const push=i=>{if(i>=0&&i<N&&!seen[i]&&outside[i]){seen[i]=1;q[end++]=i}};
  for(let x=0;x<W;x++){push(x);push((H-1)*W+x)}
  for(let y=0;y<H;y++){push(y*W);push(y*W+W-1)}
  push(Math.round(H*.185)*W+Math.round(W*.34));
  while(j<end){let i=q[j++],x=i%W;if(x)push(i-1);if(x<W-1)push(i+1);push(i-W);push(i+W)}
  for(let i=0;i<N;i++){if(seen[i])continue;let a=Math.max(.15,Math.min(1,(146-lum(i))/22));if(lum(i)>135)a=1;
    for(let k=0;k<3;k++)rgba[4*i+k]=Math.min(255,data[3*i+k]*1.16+24);rgba[4*i+3]=Math.round(a*255);
  }
  return sharp(rgba,{raw:{width:W,height:H,channels:4}}).resize({height:570}).png().toBuffer();
}
async function campfire(f){
  const {data,info}=await sharp(f).removeAlpha().raw().toBuffer({resolveWithObject:true});
  const sock=await sharp(path.join(source,'982','实拍图','20261113-115109.735-24.jpg')).rotate().removeAlpha().raw().toBuffer({resolveWithObject:true});
  const fac=sock.info.width/540;
  // Cross-sections trace the cuff, ankle and clean knit *above* the shoe. Coordinates
  // refer to a 3x inspection of (350,815) in the original 1600px campfire photograph.
  const strips=[
    [[47,284,124,79,53,39,51],[72,295,193,151,125,112,120],[170,396,495,465,438,416,409]],
    [[502,768,271,201,175,173,200],[523,773,332,276,248,245,270],[574,791,599,564,545,543,557]]
  ];
  const cap=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
  for(const bands of strips){
    function row(v){const lower=v>.205,lo=bands[lower?1:0],hi=bands[lower?2:1],t=lower?(v-.205)/.795:v/.205;return lo.map((q,i)=>q+(hi[i]-q)*t)}
    function sampleRow(x,v){let r=row(v),u=(x-r[0])/(r[1]-r[0]),z=cap(u)*4,j=Math.min(3,Math.floor(z));return [u,r[2+j]+(r[3+j]-r[2+j])*(z-j)]}
    for(let py=818;py<1021;py++)for(let px=350;px<618;px++){
      const x=(px-350)*3,y=(py-815)*3;if(y<sampleRow(x,0)[1]||y>sampleRow(x,1)[1])continue;
      let a=0,b=1;for(let k=0;k<11;k++){let mid=(a+b)/2;if(sampleRow(x,mid)[1]>y)b=mid;else a=mid}
      let v=(a+b)/2,u=sampleRow(x,v)[0];if(u<0||u>1)continue;
      // Wrap the photographed knit around a cylindrical ankle.
      let U=.5+Math.asin((u-.5)*1.82)/(2*Math.asin(.91)),sy=v<=.205?76-2*U+(91.5-3.3*U-(76-2*U))*v/.205:91.5-3.3*U+(184-(91.5-3.3*U))*(v-.205)/.795;
      let left=sy<94?352-(sy-74)*.20:348.2-(sy-94)*.064,right=sy<94?404.2+(sy-74)*.10:406.2+(sy-94)*.095;
      let sx=left+(right-left)*U;
      let p=(Math.round(sy*fac)*sock.info.width+Math.round(sx*fac))*3,n=(py*info.width+px)*3;
      let fade=cap(Math.min(u,1-u)*58)*cap(v*80)*cap((1-v)*14);
      let light=(.925+.13*Math.sin(Math.PI*u)+.035*u);
      let rgb=[sock.data[p]*1.055+8,sock.data[p+1]*1.04+5,sock.data[p+2]*.98+4];
      if(v<.235&&Math.max(...rgb)<108)rgb=[sock.data[p]*1.17+6,sock.data[p+1]*1.24+12,sock.data[p+2]*1.1+3];
      for(let k=0;k<3;k++)data[n+k]=Math.round(cap(data[n+k]*(1-fade)+rgb[k]*light*fade,0,255));
    }
  }
  await sharp(data,{raw:info}).jpeg({quality:97,chromaSubsampling:'4:4:4'}).toFile(path.join(dest,'04-campfire.jpg'));
}
async function main(){
  await fs.mkdir(dest,{recursive:true});
  const archive=path.join(source,'982-06US-FBA-ZSW-CXY-014'),names=await fs.readdir(archive);
  const mainDir=path.join(archive,names.find(n=>n.endsWith('主图'))),apDir=path.join(archive,names.find(n=>n.endsWith('A+')));
  const file=i=>path.join(mainDir,i+'.jpg'),hero=path.join(raw,'982-ST-v5.jpg');
  const imageFile=async f=>uri(await fs.readFile(f),'jpeg');
  let s=img(await imageFile(file(2)),0,0,1600,1600);
  // Use the original artwork and dimensions; replace just the four labels.
  let labels='';
  for(const [x,y,w,h,title,size] of [[215,108,185,32,'2 Tumblers',18],[622,108,177,32,'1 Folded Card',18],[668,468,177,31,'2 Keychains',18],[65,546,148,54,'',16]]){
    labels+=rect(x-2,y-2,w+4,h+4,'#ffffff')+rect(x,y,w,h,olive,Math.min(h/2,12));
    if(title)labels+=text(x+w/2,y+h*.69,title,size,'white','middle');
    else labels+=text(x+w/2,y+20,'2 Pairs of Socks',16,'white','middle')+text(x+w/2,y+39,'Size per sock',14,'white','middle');
  }
  await save('02-size',s+grp(labels,'scale('+1600/920+')'));
  s=img(await imageFile(file(3)),0,0,1600,1600);
  const straw=uri(await cutWhite(await crop(file(2),[332,174,373,419],920)));
  const brush=uri(await cutWhite(await crop(file(2),[373,174,393,419],920)));
  let acc='';
  for(const [u,x,y,w,h,a] of [[straw,373,765,44,258,-91],[straw,376,776,44,258,-90],[brush,377,790,21,258,-90],[brush,380,801,21,258,-89]]){
    const shape=grp(img(u,0,0,w,h),'translate('+x+' '+y+') rotate('+a+')');
    acc+=filtered(grp(shape,'translate(1.8 2.3)'),'shadow')+shape;
  }
  await save('03-wood-details',s+grp(acc,'scale('+1600/820+')'));
  await campfire(file(4));
  // Put a real keyring behind the front webbing of the backpack, not onto a flat panel.
  const bg=await imageFile(path.join(raw,(await fs.readdir(raw)).find(n=>n.endsWith('982-trail-people-background.jpg'))));
  const key=uri(await realKey(path.join(source,'982','实拍图','20261113-115109.735-27.jpg')));
  let k=img(key,570,563,47,81),trail=img(bg,0,0,725,725);
  trail+=filtered(grp(k,'translate(1.4 2)'),'shadow')+k;
  const defs='<clipPath id="strap"><path d="M555 547L617 565L617 581L555 565Z"/></clipPath>';
  trail+='<g clip-path="url(#strap)">'+img(bg,0,0,725,725)+'</g>';
  s=grp(trail,'scale('+1600/725+')');
  const keys=uri(await cutWhite(await crop(hero,[98,1249,398,1541])));
  s+=rect(45,1147,562,402,cream,10)+rect(69,1179,135,7,olive)+text(73,1278,'Camping',46,ink,'start','Georgia')
    +text(73,1337,'keychains',46,ink,'start','Georgia')+text(74,1443,'MATCHING PAIR',25,olive)+img(keys,314,1202,265,259);
  await save('05-trail-keychains',s,defs);
  // The original day-scene listing photo has the white cup on the table. A+ frame
  // five supplies the verified, simultaneous hold-and-wear action without re-drawing anyone.
  const day=await imageFile(path.join(apDir,'5.jpg'));
  s=img(day,0,0,1600,990)+rect(0,990,1600,610,'#f5f0e4')+rect(0,990,1600,12,olive);
  const crops=[[424,851,837,1470],[838,851,1258,1470]];
  const sockCrops=[[312,553,521,762],[594,568,804,778]];
  for(let i=0;i<2;i++){
    let x=48+800*i;
    s+=rect(x,1041,704,511,'#fff',6)+text(x+345,1112,i?'Camping Queen':'Camping King',56,ink,'middle','Georgia');
    const cup=uri(await crop(hero,crops[i])),sock=uri(await crop(file(1),sockCrops[i],900));
    s+=img(cup,x+59,1158,224,330)+rect(x+332,1150,2,347,'#d3c7ab');
    const cx=x+504,cy=1313;
    s+='<circle cx="'+cx+'" cy="'+cy+'" r="151" fill="#a8ae8b"/><svg x="'+(cx-145)+'" y="'+(cy-145)+'" width="290" height="290" viewBox="0 0 290 290"><defs><clipPath id="sock'+i+'"><circle cx="145" cy="145" r="145"/></clipPath></defs><g clip-path="url(#sock'+i+')">'+img(sock,0,0,290,290)+'</g></svg>';
    s+=text(cx,1513,'SOCK DETAIL',26,olive,'middle');
  }
  await save('06-matching-couple',s);
  await fs.copyFile(file(7),path.join(dest,'07-evening-trailer.jpg'));
}
main().catch(e=>{console.error(e);process.exitCode=1});
