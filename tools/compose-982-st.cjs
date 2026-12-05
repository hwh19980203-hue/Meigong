// Re-layout the verified photographic masters. Coordinates are in the review copies'
// 900- and 920-pixel coordinate spaces; all samples come from the original 1600px JPGs.
const fs=require('node:fs/promises'),path=require('node:path'),sharp=require('sharp');
const source=process.argv[2],out=process.argv[3];
async function main(){
  const dir=path.join(source,(await fs.readdir(source)).find(n=>n.startsWith('成品-')&&n.endsWith('主图')));
  async function read(n,base){
    const {data,info}=await sharp(path.join(dir,n+'.jpg')).removeAlpha().raw().toBuffer({resolveWithObject:true});
    return {data,info,scale:info.width/base};
  }
  const hero=await read(1,900),size=await read(2,920),tiles=[];
  function inside(x,y,poly){
    let v=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){
      const [a,b]=poly[i],[c,d]=poly[j];if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)v=!v;
    }return v;
  }
  async function tile(src,box,mask,at,width,repair){
    const [x0,y0,x1,y1]=box,S=src.scale,X=Math.floor(x0*S),Y=Math.floor(y0*S),w=Math.ceil(x1*S)-X,h=Math.ceil(y1*S)-Y;
    const rgba=Buffer.alloc(w*h*4),{data,info}=src;
    for(let j=0;j<h;j++)for(let i=0;i<w;i++){
      const sx=X+i,sy=Y+j,x=(sx+.5)/S,y=(sy+.5)/S;
      if(sx<0||sx>=info.width||sy<0||sy>=info.height||(mask&&!mask(x,y)))continue;
      const k=(sy*info.width+sx)*3,n=(j*w+i)*4;
      let R=data[k],G=data[k+1],B=data[k+2];
      if(repair){const c=repair(x,y,[R,G,B]);if(c)[R,G,B]=c}
      if(Math.min(R,G,B)>246&&Math.max(R,G,B)-Math.min(R,G,B)<8)continue;
      rgba[n]=R;rgba[n+1]=G;rgba[n+2]=B;rgba[n+3]=255;
    }
    const input=await sharp(rgba,{raw:{width:w,height:h,channels:4}}).resize({width,kernel:'lanczos3'}).png().toBuffer();
    tiles.push({input,left:at[0],top:at[1]});
  }
  const divide=[[0,655],[35,655],[67,655],[110,659],[141,675],[154,657],[164,654],[172,649],[183,643],[198,640],[198,576],[198,487],[900,487],[900,900],[0,900]];
  await tile(hero,[0,490,900,892],(x,y)=>inside(x,y,divide),[55,45],1490);
  await tile(hero,[598,57,888,464],null,[63,747],355);
  await tile(hero,[4,469,196,654],(x,y)=>!inside(x,y,divide)&&!(y>640&&x>175),[101,1253],293);
  // Use the complete untouched no-straw lid, transitioning only across brushed steel.
  function lid(cx,ox,oy,kx,ky,green){
    return (x,y,base)=>{
      if(y>=159)return;
      const px=ox+(x-cx)*kx,py=oy+(y-124)*ky;
      const n=(Math.round(py*size.scale)*size.info.width+Math.round(px*size.scale))*3;
      let c=size.data.subarray(n,n+3);
      if(green&&(py<197||px<172||px>325||(py<212&&c[1]>c[2]+9&&c[1]>c[0]))||!green&&(px<399||px>544))c=[255,255,255];
      let t=Math.min(1,Math.max(0,(159-y)/13));t=t*t*(3-2*t);
      return base.map((v,j)=>Math.round(v*(1-t)+c[j]*t));
    };
  }
  await tile(hero,[64,108,307,469],null,[424,852],413,lid(185,247.4,205,.664,.691,true));
  await tile(hero,[343,108,590,469],null,[838,852],420,lid(468,471.6,207.35,.623,.6584,false));
  // The right-hand accessory pair in the dimension master is unobscured by dimension arrows.
  await tile(size,[332,174,393,420],null,[1256,837],154);
  await tile(size,[332,174,393,420],null,[1416,837],154);
  await fs.mkdir(path.dirname(out),{recursive:true});
  await sharp({create:{width:1600,height:1600,channels:3,background:'#fff'}}).composite(tiles).jpeg({quality:97,chromaSubsampling:'4:4:4'}).toFile(out);
}
main().catch(e=>{console.error(e);process.exitCode=1});
