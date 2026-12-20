function fmtBytes(n){ if(!isFinite(n)) return '—'; var u=['بايت','ك.ب','م.ب','ج.ب'],i=0;
  while(n>=1024&&i<u.length-1){n/=1024;i++;} return (i?n.toFixed(1):Math.round(n))+' '+u[i]; }
function download(blob,name){ window.__lastFile={name:name,size:blob.size,type:blob.type,blob:blob};
  var u=URL.createObjectURL(blob),a=document.createElement('a');
  a.href=u; a.download=name; document.body.appendChild(a); a.click(); a.remove();
  setTimeout(function(){URL.revokeObjectURL(u);},5000); }
function loadImage(file){ return new Promise(function(res,rej){ var img=new Image(),u=URL.createObjectURL(file);
  img.onload=function(){URL.revokeObjectURL(u);res(img);};
  img.onerror=function(){URL.revokeObjectURL(u);rej(new Error('تعذّر قراءة الصورة'));};
  img.src=u; }); }
function out(html){ document.getElementById('out').innerHTML=html; }
function preview(url){ var p=document.getElementById('pv'); if(!p) return;
  p.innerHTML='<img src="'+url+'" alt="معاينة">'; p.classList.add('on'); }
function canvasOf(img,w,h){ var c=document.createElement('canvas'); c.width=Math.max(1,Math.round(w));
  c.height=Math.max(1,Math.round(h)); c.getContext('2d').drawImage(img,0,0,c.width,c.height); return c; }
function toBlob(canvas,type,q){ return new Promise(function(res,rej){
  canvas.toBlob(function(b){ b?res(b):rej(new Error('المتصفح مش قادر يطلع الصيغة دي')); },type,q); }); }
