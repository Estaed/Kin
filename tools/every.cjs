// Sequential FFmpeg decode avoids any ambiguity from media seeking.
// Use the released reader and compare the full payload with independent audio.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const {spawn}=require('node:child_process')
for(const module of ['water','record','parity','retina','portrait'])require('../src/'+module+'.js')
const folder=path.resolve(__dirname,'../performance')
const file=path.join(folder,'Kin.mp4')
const take=JSON.parse(fs.readFileSync(path.join(folder,'take.json')))
const bytes=fs.readFileSync(path.join(folder,'Kin.wav'))
const rec=Record.recover(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.length))
const payload=Buffer.from(Record.pack(rec))
const expected=Portrait.encode(rec.drawing,rec.cut)
const decoder=spawn('ffmpeg',['-loglevel','error','-threads','4','-i',file,'-map','0:v:0','-f','rawvideo','-pix_fmt','rgba','pipe:1'],{stdio:['ignore','pipe','inherit']})
const frame=Buffer.alloc(1920*1080*4)
const failures=[],falsePos=[],wrong=[],rawBits=17202
let used=0,n=0
const start=Date.now()
decoder.stdout.on('data',data=>{
  while(data.length){
    const length=Math.min(data.length,frame.length-used)
    data.copy(frame,used,0,length)
    used+=length
    data=data.subarray(length)
    if(used===frame.length){
      const field=Portrait.read(frame)
      wrong.push(expected.reduce((s,x,i)=>s+(x<2&&+(field[i]>0)!==x),0))
      try{
        const recovered=Record.pack(Portrait.decode(field))
        if(!Buffer.from(recovered).equals(payload))falsePos.push(n)
      }catch{failures.push(n)}
      used=0;n++
      if(n%120===0)console.log(n,failures.length,falsePos.length,(Date.now()-start)/1000)
    }
  }
})
const hash=x=>crypto.createHash('sha256').update(x).digest('hex')
decoder.on('close',code=>{
  const summary={frames:n,ffmpeg:code,remaining:used,failures,falsePos,
    matches:n-failures.length-falsePos.length,seconds:(Date.now()-start)/1000,bytes:payload.length,
    sha256:hash(fs.readFileSync(file)),audioPacket:hash(payload),rawBits,wrong}
  const out=path.join(__dirname,'../qa',process.argv[2],'every.json')
  fs.writeFileSync(out,JSON.stringify(summary,null,1))
  if(n!==take.frames||!n||code||used||failures.length||falsePos.length)process.exitCode=1
})
